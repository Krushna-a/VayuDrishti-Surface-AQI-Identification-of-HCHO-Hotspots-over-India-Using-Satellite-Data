"""
cpcb_collector.py
=================
Automated ingestion, normalization, and quality validation pipeline for
authentic Central Pollution Control Board (CPCB) CAAQMS ground-truth air
quality observations across India.

Supports:
- Station inventory management with exact coordinates and provider extraction.
- Incremental downloading and streaming queries using DuckDB HTTP Range requests.
- Wide-to-long normalization adhering strictly to the 9-field standard schema.
- Spatial crosswalk generation linking stations to the 0.1° satellite/reanalysis grid.
- Comprehensive quality audits (range validation, spikes, duplicate detection).
"""

import os
import sys
import json
import logging
import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

import duckdb
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("cpcb_collector")

# Physical concentration sanity limits for validation (µg/m³, except CO in mg/m³)
POLLUTANT_LIMITS = {
    "PM2.5": {"unit": "µg/m³", "min": 0.0, "max": 1000.0, "extreme_spike": 800.0},
    "PM10": {"unit": "µg/m³", "min": 0.0, "max": 2000.0, "extreme_spike": 1500.0},
    "NO2": {"unit": "µg/m³", "min": 0.0, "max": 1000.0, "extreme_spike": 600.0},
    "SO2": {"unit": "µg/m³", "min": 0.0, "max": 1000.0, "extreme_spike": 500.0},
    "CO": {"unit": "mg/m³", "min": 0.0, "max": 50.0, "extreme_spike": 30.0},
    "O3": {"unit": "µg/m³", "min": 0.0, "max": 800.0, "extreme_spike": 400.0},
    "NH3": {"unit": "µg/m³", "min": 0.0, "max": 1000.0, "extreme_spike": 500.0},
}

COLUMN_POLLUTANT_MAP = {
    "PM2.5 (µg/m³)": "PM2.5",
    "PM10 (µg/m³)": "PM10",
    "NO2 (µg/m³)": "NO2",
    "SO2 (µg/m³)": "SO2",
    "CO (mg/m³)": "CO",
    "Ozone (µg/m³)": "O3",
    "NH3 (µg/m³)": "NH3",
}

# Remote repository releases
CPCB_RELEASES = {
    2024: "https://github.com/Vonter/india-cpcb-aqi/releases/download/2024/cpcb-air-quality-2024.parquet",
    2025: "https://github.com/Vonter/india-cpcb-aqi/releases/download/2025/cpcb-air-quality-2025.parquet",
    2026: "https://raw.githubusercontent.com/Vonter/india-cpcb-aqi/main/data/latest-air-quality.parquet",
}


class CPCBCollector:
    """Production-grade ingestion and normalization client for CPCB data."""

    def __init__(self, data_dir: str = "data/raw/cpcb", grid_path: Optional[str] = None):
        self.data_dir = Path(data_dir)
        self.obs_dir = self.data_dir / "observations"
        self.metadata_path = self.data_dir / "station_metadata.parquet"
        self.manifest_path = self.data_dir / "manifest.json"
        self.grid_path = Path(grid_path) if grid_path else Path("data/raw/existing_datasets/Geographical_Features_India_2025_ML.parquet")

        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.obs_dir.mkdir(parents=True, exist_ok=True)

        self.con = duckdb.connect()
        try:
            self.con.execute("INSTALL httpfs; LOAD httpfs;")
        except Exception as e:
            logger.warning("Could not initialize httpfs extension: %s", e)

        self._manifest = self._load_manifest()

    def _load_manifest(self) -> Dict[str, Any]:
        """Load persistent ingestion manifest."""
        if self.manifest_path.exists():
            try:
                with open(self.manifest_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.warning("Failed to read manifest: %s. Creating new.", e)
        return {"created_at": datetime.now(timezone.utc).isoformat(), "downloads": {}}

    def _save_manifest(self) -> None:
        """Persist ingestion manifest."""
        with open(self.manifest_path, "w", encoding="utf-8") as f:
            json.dump(self._manifest, f, indent=2)

    def load_station_metadata(self) -> pd.DataFrame:
        """Load station metadata inventory."""
        if not self.metadata_path.exists():
            raise FileNotFoundError(f"Station metadata file not found at {self.metadata_path}")
        return pd.read_parquet(self.metadata_path)

    def normalize_observations(self, df_raw: pd.DataFrame) -> pd.DataFrame:
        """
        Transform wide CPCB raw records into normalized long format.
        
        Required 9 Fields:
        - station_id
        - timestamp
        - pollutant
        - concentration
        - unit
        - provider
        - source_record_id
        - quality_status
        - retrieval_timestamp
        """
        if df_raw.empty:
            return pd.DataFrame(columns=[
                "station_id", "timestamp", "pollutant", "concentration",
                "unit", "provider", "source_record_id", "quality_status",
                "retrieval_timestamp", "year"
            ])

        now_utc = datetime.now(timezone.utc)
        normalized_records = []

        # Find existing pollutant columns in raw dataframe
        avail_pollutant_cols = [c for c in COLUMN_POLLUTANT_MAP.keys() if c in df_raw.columns]

        for p_col in avail_pollutant_cols:
            pollutant_name = COLUMN_POLLUTANT_MAP[p_col]
            unit = POLLUTANT_LIMITS[pollutant_name]["unit"]
            limits = POLLUTANT_LIMITS[pollutant_name]

            # Subset to non-null records
            subset = df_raw[["Station ID", "Station Name", "Timestamp", p_col]].dropna(subset=[p_col]).copy()
            if subset.empty:
                continue

            subset["pollutant"] = pollutant_name
            subset["unit"] = unit
            subset["concentration"] = subset[p_col].astype(float)

            # Extract provider from station name (e.g. "Alipur, Delhi - DPCC" -> "DPCC")
            subset["provider"] = subset["Station Name"].apply(
                lambda x: x.split("-")[-1].strip() if isinstance(x, str) and "-" in x else "CPCB"
            )

            # Generate deterministic source_record_id
            subset["source_record_id"] = (
                subset["Station ID"].astype(str) + "_" +
                pd.to_datetime(subset["Timestamp"]).dt.strftime("%Y%m%d%H%M") + "_" +
                pollutant_name
            )

            # Assign quality status
            def flag_quality(c):
                if c < 0:
                    return "FLAGGED_NEGATIVE"
                if c > limits["max"]:
                    return "FLAGGED_OUT_OF_BOUNDS"
                if c > limits["extreme_spike"]:
                    return "FLAGGED_SPIKE"
                return "VALID"

            subset["quality_status"] = subset["concentration"].apply(flag_quality)
            subset["retrieval_timestamp"] = now_utc
            subset["year"] = pd.to_datetime(subset["Timestamp"]).dt.year
            subset["timestamp"] = pd.to_datetime(subset["Timestamp"])
            subset["station_id"] = subset["Station ID"]

            normalized_records.append(subset[[
                "station_id", "timestamp", "pollutant", "concentration",
                "unit", "provider", "source_record_id", "quality_status",
                "retrieval_timestamp", "year"
            ]])

        if not normalized_records:
            return pd.DataFrame()

        df_long = pd.concat(normalized_records, ignore_index=True)
        df_long.sort_values(by=["station_id", "timestamp", "pollutant"], inplace=True)
        return df_long

    def fetch_partition(
        self,
        year: int,
        station_ids: Optional[List[str]] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: Optional[int] = None
    ) -> pd.DataFrame:
        """
        Query remote CPCB Parquet release using DuckDB HTTP Range requests.
        """
        if year not in CPCB_RELEASES:
            raise ValueError(f"Year {year} not available. Supported: {list(CPCB_RELEASES.keys())}")

        url = CPCB_RELEASES[year]
        logger.info("Connecting to CPCB dataset release for year %d: %s", year, url)

        where_clauses = []
        if station_ids:
            st_list = ", ".join(f"'{s}'" for s in station_ids)
            where_clauses.append(f"\"Station ID\" IN ({st_list})")
        if start_date:
            where_clauses.append(f"\"Timestamp\" >= '{start_date}'")
        if end_date:
            where_clauses.append(f"\"Timestamp\" <= '{end_date}'")

        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
        limit_sql = f"LIMIT {limit}" if limit else ""

        query = f"""
            SELECT *
            FROM read_parquet('{url}')
            {where_sql}
            ORDER BY \"Station ID\", \"Timestamp\"
            {limit_sql}
        """

        logger.info("Executing DuckDB remote stream query...")
        df_raw = self.con.execute(query).df()
        logger.info("Retrieved %d raw observations for year %d", len(df_raw), year)
        return df_raw

    def ingest_and_save(
        self,
        years: List[int],
        station_ids: Optional[List[str]] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit_per_year: Optional[int] = None,
        force: bool = False
    ) -> Tuple[int, Path]:
        """
        Execute incremental ingestion and save partitioned Parquet files.
        """
        total_normalized = 0

        for yr in years:
            partition_dir = self.obs_dir / f"year={yr}"
            partition_file = partition_dir / f"cpcb_normalized_{yr}.parquet"

            if partition_file.exists() and not force:
                logger.info("Partition for year %d already exists at %s. Skipping (use force=True to overwrite).", yr, partition_file)
                continue

            logger.info("Ingesting year %d...", yr)
            df_raw = self.fetch_partition(
                year=yr,
                station_ids=station_ids,
                start_date=start_date,
                end_date=end_date,
                limit=limit_per_year
            )

            if df_raw.empty:
                logger.warning("No records returned for year %d", yr)
                continue

            df_norm = self.normalize_observations(df_raw)
            partition_dir.mkdir(parents=True, exist_ok=True)
            df_norm.to_parquet(partition_file, index=False)

            total_normalized += len(df_norm)
            logger.info("Saved %d normalized records to %s", len(df_norm), partition_file)

            # Update manifest
            self._manifest["downloads"][str(yr)] = {
                "file": str(partition_file),
                "record_count": len(df_norm),
                "raw_count": len(df_raw),
                "updated_at": datetime.now(timezone.utc).isoformat(),
                "stations_included": df_norm["station_id"].nunique()
            }
            self._save_manifest()

        return total_normalized, self.obs_dir

    def spatial_match_to_grid(self) -> pd.DataFrame:
        """
        Compute nearest-neighbor Haversine distance matching each CPCB station
        to the 26,001 grid cells in the environmental dataset.
        """
        stations_df = self.load_station_metadata()
        if not self.grid_path.exists():
            raise FileNotFoundError(f"Environmental grid file not found at {self.grid_path}")

        grid_df = pd.read_parquet(self.grid_path, columns=["latitude", "longitude"])
        grid_df.drop_duplicates(subset=["latitude", "longitude"], inplace=True)

        R = 6371.0  # Earth radius in km

        def to_cartesian(lat_deg, lon_deg):
            lat_rad = np.radians(lat_deg)
            lon_rad = np.radians(lon_deg)
            x = R * np.cos(lat_rad) * np.cos(lon_rad)
            y = R * np.cos(lat_rad) * np.sin(lon_rad)
            z = R * np.sin(lat_rad)
            return np.column_stack((x, y, z))

        cart_grid = to_cartesian(grid_df["latitude"].values, grid_df["longitude"].values)
        cart_stations = to_cartesian(stations_df["latitude"].values, stations_df["longitude"].values)

        tree = cKDTree(cart_grid)
        dists, indices = tree.query(cart_stations, k=1)

        matched_df = stations_df.copy()
        matched_df["matched_grid_lat"] = grid_df.iloc[indices]["latitude"].values
        matched_df["matched_grid_lon"] = grid_df.iloc[indices]["longitude"].values
        matched_df["distance_to_grid_km"] = np.round(dists, 4)

        crosswalk_path = self.data_dir / "station_grid_crosswalk.parquet"
        matched_df.to_parquet(crosswalk_path, index=False)
        logger.info("Saved spatial crosswalk table to %s (%d stations)", crosswalk_path, len(matched_df))
        return matched_df

    def validate_dataset(self, df_norm: pd.DataFrame) -> Dict[str, Any]:
        """
        Execute comprehensive data quality checks on normalized observations.
        """
        report: Dict[str, Any] = {
            "total_records": len(df_norm),
            "distinct_stations": int(df_norm["station_id"].nunique()) if not df_norm.empty else 0,
            "min_timestamp": str(df_norm["timestamp"].min()) if not df_norm.empty else None,
            "max_timestamp": str(df_norm["timestamp"].max()) if not df_norm.empty else None,
            "pollutant_summary": {},
            "quality_status_breakdown": {},
            "duplicate_count": 0,
        }

        if df_norm.empty:
            return report

        # Duplicates check on (station_id, timestamp, pollutant)
        dupes = df_norm.duplicated(subset=["station_id", "timestamp", "pollutant"]).sum()
        report["duplicate_count"] = int(dupes)

        # Quality status counts
        report["quality_status_breakdown"] = df_norm["quality_status"].value_counts().to_dict()

        # Pollutant breakdown
        for p, group in df_norm.groupby("pollutant"):
            report["pollutant_summary"][str(p)] = {
                "count": len(group),
                "min": float(group["concentration"].min()),
                "mean": float(group["concentration"].mean()),
                "max": float(group["concentration"].max()),
                "valid_pct": float((group["quality_status"] == "VALID").mean() * 100.0)
            }

        return report


def main():
    parser = argparse.ArgumentParser(description="CPCB Ground-Truth Air Quality Data Collector")
    parser.add_argument("--mode", choices=["metadata", "pilot", "download", "spatial_match", "all"], default="all")
    parser.add_argument("--years", nargs="+", type=int, default=[2024, 2025, 2026])
    parser.add_argument("--data-dir", default="data/raw/cpcb")
    parser.add_argument("--limit-per-year", type=int, default=None)
    parser.add_argument("--force", action="store_true", help="Force overwrite existing partitions")
    args = parser.parse_args()

    collector = CPCBCollector(data_dir=args.data_dir)

    if args.mode in ["metadata", "all"]:
        logger.info("Verifying station metadata...")
        meta = collector.load_station_metadata()
        logger.info("Loaded %d stations with %d unique cities across %d states", len(meta), meta["city"].nunique(), meta["state"].nunique())

    if args.mode in ["spatial_match", "all"]:
        logger.info("Generating spatial crosswalk matching stations to 0.1° grid...")
        crosswalk = collector.spatial_match_to_grid()
        logger.info("Median distance to nearest grid cell: %.2f km", crosswalk["distance_to_grid_km"].median())

    if args.mode in ["pilot"]:
        logger.info("Running pilot download across 5 representative zonal stations...")
        pilot_ids = ["site_301", "site_1406", "site_168", "site_272", "site_294"]
        collector.ingest_and_save(
            years=[2024],
            station_ids=pilot_ids,
            start_date="2024-01-01",
            end_date="2024-01-08",
            force=True
        )

    if args.mode in ["download", "all"]:
        logger.info("Executing ingestion pipeline for years: %s", args.years)
        total, out_dir = collector.ingest_and_save(
            years=args.years,
            limit_per_year=args.limit_per_year,
            force=args.force
        )
        logger.info("Completed ingestion: %d records in %s", total, out_dir)


if __name__ == "__main__":
    main()
