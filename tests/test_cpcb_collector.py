"""
test_cpcb_collector.py
======================
Unit and pipeline validation tests for CPCB ground-truth collection module.
"""

import os
import pytest
import pandas as pd
import numpy as np
from pathlib import Path
from src.data_collection.cpcb_collector import CPCBCollector, POLLUTANT_LIMITS


@pytest.fixture
def collector(tmp_path):
    data_dir = tmp_path / "cpcb"
    data_dir.mkdir(parents=True, exist_ok=True)
    # copy metadata if exists
    src_meta = Path("data/raw/cpcb/station_metadata.parquet")
    if src_meta.exists():
        import shutil
        shutil.copy(src_meta, data_dir / "station_metadata.parquet")
    return CPCBCollector(data_dir=str(data_dir))


@pytest.fixture
def sample_wide_df():
    """Create a mock raw wide dataframe matching CPCB raw format."""
    return pd.DataFrame({
        "Station ID": ["site_301", "site_301", "site_1406"],
        "Station Name": ["Anand Vihar, Delhi - DPCC", "Anand Vihar, Delhi - DPCC", "Secretariat, Amaravati - APPCB"],
        "City": ["Delhi", "Delhi", "Amaravati"],
        "State": ["Delhi", "Delhi", "Andhra Pradesh"],
        "Timestamp": pd.to_datetime([
            "2024-01-01 05:30:00+05:30",
            "2024-01-01 05:45:00+05:30",
            "2024-01-01 05:30:00+05:30"
        ]),
        "PM2.5 (µg/m³)": [150.0, 160.0, 45.0],
        "PM10 (µg/m³)": [280.0, 290.0, 90.0],
        "NO2 (µg/m³)": [45.0, 48.0, 15.0],
        "SO2 (µg/m³)": [12.0, 10.0, 8.0],
        "CO (mg/m³)": [1.5, 1.8, 0.6],
        "Ozone (µg/m³)": [22.0, 25.0, 30.0],
        "NH3 (µg/m³)": [18.0, 19.0, np.nan],
    })


def test_station_metadata_file():
    """Verify that station_metadata.parquet exists, is complete, and has zero null coordinates."""
    meta_path = Path("data/raw/cpcb/station_metadata.parquet")
    assert meta_path.exists(), "station_metadata.parquet must exist"

    df = pd.read_parquet(meta_path)
    assert len(df) >= 500, f"Expected >= 500 stations, got {len(df)}"

    required_cols = [
        "station_id", "station_name", "city", "state", "latitude", "longitude",
        "provider", "station_type", "operational_status"
    ]
    for col in required_cols:
        assert col in df.columns, f"Missing required column: {col}"

    assert df["latitude"].isnull().sum() == 0, "No latitude values should be null"
    assert df["longitude"].isnull().sum() == 0, "No longitude values should be null"
    assert df["latitude"].between(6.0, 38.0).all(), "Latitudes must be within Indian bounding box"
    assert df["longitude"].between(68.0, 98.0).all(), "Longitudes must be within Indian bounding box"


def test_normalization_schema(collector, sample_wide_df):
    """Test that wide-to-long normalization produces all 9 required fields."""
    df_norm = collector.normalize_observations(sample_wide_df)
    assert not df_norm.empty

    expected_cols = [
        "station_id", "timestamp", "pollutant", "concentration",
        "unit", "provider", "source_record_id", "quality_status",
        "retrieval_timestamp", "year"
    ]
    for col in expected_cols:
        assert col in df_norm.columns, f"Missing normalized column: {col}"

    # Verify NH3 nan is dropped
    nh3_records = df_norm[(df_norm["station_id"] == "site_1406") & (df_norm["pollutant"] == "NH3")]
    assert len(nh3_records) == 0, "Null measurements should be excluded during unpivot"


def test_units_assignment(collector, sample_wide_df):
    """Test proper unit assignment across pollutants."""
    df_norm = collector.normalize_observations(sample_wide_df)

    co_units = df_norm[df_norm["pollutant"] == "CO"]["unit"].unique()
    assert list(co_units) == ["mg/m³"], f"CO unit must be mg/m³, got {co_units}"

    pm25_units = df_norm[df_norm["pollutant"] == "PM2.5"]["unit"].unique()
    assert list(pm25_units) == ["µg/m³"], f"PM2.5 unit must be µg/m³, got {pm25_units}"


def test_provider_extraction(collector, sample_wide_df):
    """Test extraction of administrative providers."""
    df_norm = collector.normalize_observations(sample_wide_df)

    delhi_providers = df_norm[df_norm["station_id"] == "site_301"]["provider"].unique()
    assert "DPCC" in delhi_providers

    amaravati_providers = df_norm[df_norm["station_id"] == "site_1406"]["provider"].unique()
    assert "APPCB" in amaravati_providers


def test_quality_status_flagging(collector):
    """Test negative and extreme spike detection."""
    mock_df = pd.DataFrame({
        "Station ID": ["site_test"],
        "Station Name": ["Test Station - CPCB"],
        "City": ["Test"],
        "State": ["Test"],
        "Timestamp": pd.to_datetime(["2024-01-01 10:00:00+05:30"]),
        "PM2.5 (µg/m³)": [-5.0],      # negative
        "PM10 (µg/m³)": [2500.0],     # out of bounds
        "NO2 (µg/m³)": [700.0],       # spike
        "SO2 (µg/m³)": [20.0],        # valid
    })

    df_norm = collector.normalize_observations(mock_df)
    status_map = dict(zip(df_norm["pollutant"], df_norm["quality_status"]))

    assert status_map["PM2.5"] == "FLAGGED_NEGATIVE"
    assert status_map["PM10"] == "FLAGGED_OUT_OF_BOUNDS"
    assert status_map["NO2"] == "FLAGGED_SPIKE"
    assert status_map["SO2"] == "VALID"


def test_spatial_matching(collector):
    """Verify that spatial crosswalk correctly links stations to the 0.1° grid."""
    crosswalk = collector.spatial_match_to_grid()
    assert not crosswalk.empty
    assert "matched_grid_lat" in crosswalk.columns
    assert "matched_grid_lon" in crosswalk.columns
    assert "distance_to_grid_km" in crosswalk.columns

    # Median distance should be approximately 4-5 km for a 0.1° (~10 km) grid
    median_dist = crosswalk["distance_to_grid_km"].median()
    assert 2.0 <= median_dist <= 8.0, f"Unreasonable median distance: {median_dist:.2f} km"
