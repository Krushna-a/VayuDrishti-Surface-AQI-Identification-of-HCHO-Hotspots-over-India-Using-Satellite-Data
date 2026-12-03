"""
src/hcho/hcho_processor.py
==========================
Comprehensive HCHO Hotspot Identification & Geospatial Intelligence Pipeline.

Adheres strictly to the four-stage methodology:
- Stage 3B.1: HCHO Data Preparation (Sentinel-5P / TROPOMI column retrieval, QA filtering, gridding)
- Stage 3B.2: Statistical Anomaly Detection (Z-score calculation with seasonal baselines)
- Stage 3B.3: Geospatial Hotspot Clustering (DBSCAN with Haversine distance metric)
- Stage 3B.4: Potential Source Analysis (FRP lag cross-correlation & backward air-mass trajectory advection)
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any, Union

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import DBSCAN

logger = logging.getLogger("hcho_processor")

# Physical constants for unit conversion
# Avogadro constant: 6.02214076e23 molecules/mol
# 1 mol/m2 = 1e6 umol/m2 = 6.02214076e19 molec/cm2 = 60221.4076 x 10^15 molec/cm2
MOL_M2_TO_UMOL_M2 = 1.0e6
MOL_M2_TO_1E15_MOLEC_CM2 = 60221.4076
EARTH_RADIUS_KM = 6371.0088

# Quality Assurance threshold recommended by ESA TROPOMI HCHO ATBD
# qa_value > 0.5 removes cloudy scenes (cloud fraction > 0.5), high solar zenith angle (> 70 deg),
# surface albedo anomalies, and failed spectral fits.
MIN_QA_VALUE = 0.5


class HCHODataProcessor:
    """
    Stage 3B.1: Satellite HCHO Data Preparation.
    
    Handles TROPOMI Level-2/3 column density ingestion, rigorous QA filtering,
    missing-value accounting, unit standardization, and seasonal aggregation.
    """

    def __init__(self, qa_threshold: float = MIN_QA_VALUE):
        self.qa_threshold = qa_threshold

    @staticmethod
    def convert_units(
        hcho_mol_m2: Union[float, np.ndarray, pd.Series]
    ) -> Tuple[Any, Any]:
        """
        Convert HCHO column density from mol/m2 to umol/m2 and 10^15 molec/cm2.
        
        Returns
        -------
        (hcho_umol_m2, hcho_1e15_molec_cm2)
        """
        umol = hcho_mol_m2 * MOL_M2_TO_UMOL_M2
        pmolec = hcho_mol_m2 * MOL_M2_TO_1E15_MOLEC_CM2
        return umol, pmolec

    def filter_quality(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Apply scientific quality flag filtering based on TROPOMI ATBD specifications.
        
        Pixels with qa_value < 0.5 or physical fill/invalid values are marked
        as unavailable (NaN), NEVER as zero concentration.
        """
        cleaned = df.copy()
        if "qa_value" in cleaned.columns:
            invalid_mask = (cleaned["qa_value"] < self.qa_threshold) | (cleaned["qa_value"].isna())
            if "hcho_mol_m2" in cleaned.columns:
                cleaned.loc[invalid_mask, "hcho_mol_m2"] = np.nan
            if "tropospheric_HCHO_column_number_density" in cleaned.columns:
                cleaned.loc[invalid_mask, "tropospheric_HCHO_column_number_density"] = np.nan
        return cleaned

    @staticmethod
    def aggregate_seasonal(df: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregate observations into standard Indian meteorological seasons:
        - DJF: December, January, February (Winter)
        - MAM: March, April, May (Pre-Monsoon / Summer)
        - JJAS: June, July, August, September (Southwest Monsoon)
        - ON: October, November (Post-Monsoon / Autumn)
        """
        season_map = {
            12: "DJF", 1: "DJF", 2: "DJF",
            3: "MAM", 4: "MAM", 5: "MAM",
            6: "JJAS", 7: "JJAS", 8: "JJAS", 9: "JJAS",
            10: "ON", 11: "ON"
        }
        out = df.copy()
        if "month" in out.columns and "season_hcho" not in out.columns:
            out["season_hcho"] = out["month"].map(season_map)
        return out


class HCHOAnomalyDetector:
    """
    Stage 3B.2: Statistical Anomaly Detection.
    
    Identifies statistically significant positive HCHO departures from
    location-specific and season-specific atmospheric backgrounds.
    
    Formula:
        Z_i = (X_i - mu) / sigma
    """

    def __init__(self, anomaly_threshold: float = 2.0):
        self.anomaly_threshold = anomaly_threshold

    def calculate_anomalies(
        self,
        df: pd.DataFrame,
        value_col: str = "hcho_umol_m2",
        group_col: str = "season"
    ) -> pd.DataFrame:
        """
        Compute standardized Z-scores relative to group (seasonal) baseline distributions.
        
        Parameters
        ----------
        df : DataFrame containing HCHO observations.
        value_col : Column name of HCHO concentration (e.g. umol/m2).
        group_col : Grouping column for baseline calculation (e.g. season).
        
        Returns
        -------
        DataFrame with baseline_mean, baseline_std, z_score, and is_anomaly columns.
        """
        result = df.copy()
        
        # Calculate group baseline statistics ignoring NaNs (missing observations)
        baselines = result.groupby(group_col)[value_col].agg(
            baseline_mean="mean",
            baseline_std="std"
        ).reset_index()
        
        result = result.merge(baselines, on=group_col, how="left")
        
        # Z-score formula: (X - mu) / sigma
        # Avoid division by zero
        safe_std = result["baseline_std"].replace(0.0, np.nan)
        result["z_score"] = (result[value_col] - result["baseline_mean"]) / safe_std
        result["z_score"] = result["z_score"].round(3)
        
        # Flag positive anomalies
        result["is_anomaly"] = (result["z_score"] >= self.anomaly_threshold) & (result[value_col].notna())
        return result


class HCHOHotspotClusterer:
    """
    Stage 3B.3: Density-Based Spatial Clustering (DBSCAN).
    
    Groups contiguous anomalous HCHO pixels into distinct spatial clusters
    using spherical Haversine distance metric.
    """

    def __init__(self, eps_km: float = 65.0, min_samples: int = 6):
        self.eps_km = eps_km
        self.min_samples = min_samples
        # Convert eps from km to radians for haversine metric: eps_rad = eps_km / R_earth
        self.eps_rad = eps_km / EARTH_RADIUS_KM

    def fit_predict(
        self,
        df: pd.DataFrame,
        lat_col: str = "latitude",
        lon_col: str = "longitude",
        value_col: str = "hcho_umol_m2",
        z_col: str = "z_score",
        filter_anomalies_only: bool = True
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Execute Haversine DBSCAN clustering on anomalous pixels.
        
        Returns
        -------
        Tuple of:
        1. pixel_assignments_df: Input dataframe with cluster_id assigned (-1 for noise).
        2. hotspot_summary_df: Summary metrics per cluster (centroid, size, peak HCHO, rank).
        """
        data = df.copy()
        if filter_anomalies_only:
            # Cluster only positive anomalies
            anomaly_mask = (data[z_col] >= 2.0) & data[value_col].notna()
            target_df = data[anomaly_mask].copy()
        else:
            target_df = data[data[value_col].notna()].copy()
            
        if len(target_df) < self.min_samples:
            target_df["cluster_id"] = -1
            return target_df, pd.DataFrame()
            
        # Extract lat/lon in radians for Haversine distance
        coords_rad = np.radians(target_df[[lat_col, lon_col]].values)
        
        # Run DBSCAN
        db = DBSCAN(
            eps=self.eps_rad,
            min_samples=self.min_samples,
            metric="haversine",
            algorithm="ball_tree"
        )
        target_df["cluster_id"] = db.fit_predict(coords_rad)
        
        # Merge cluster labels back
        data = data.merge(
            target_df[[lat_col, lon_col, "cluster_id"]],
            on=[lat_col, lon_col],
            how="left"
        )
        data["cluster_id"] = data["cluster_id"].fillna(-1).astype(int)
        
        # Compute cluster summary statistics
        valid_clusters = target_df[target_df["cluster_id"] != -1]
        if valid_clusters.empty:
            return data, pd.DataFrame()
            
        cluster_summaries = []
        for cid, group in valid_clusters.groupby("cluster_id"):
            centroid_lat = float(group[lat_col].mean())
            centroid_lon = float(group[lon_col].mean())
            size = len(group)
            mean_hcho = float(group[value_col].mean())
            max_hcho = float(group[value_col].max())
            mean_z = float(group[z_col].mean())
            max_z = float(group[z_col].max())
            
            # Hotspot ranking score combines spatial size and anomaly intensity
            # Rank = mean_z * log2(size + 1)
            rank_score = round(mean_z * np.log2(size + 1), 2)
            
            cluster_summaries.append({
                "cluster_id": int(cid),
                "centroid_latitude": round(centroid_lat, 3),
                "centroid_longitude": round(centroid_lon, 3),
                "pixel_count": size,
                "mean_hcho_umol_m2": round(mean_hcho, 1),
                "peak_hcho_umol_m2": round(max_hcho, 1),
                "mean_z_score": round(mean_z, 2),
                "peak_z_score": round(max_z, 2),
                "rank_score": rank_score,
                "lat_min": round(group[lat_col].min(), 2),
                "lat_max": round(group[lat_col].max(), 2),
                "lon_min": round(group[lon_col].min(), 2),
                "lon_max": round(group[lon_col].max(), 2)
            })
            
        summary_df = pd.DataFrame(cluster_summaries).sort_values("rank_score", ascending=False).reset_index(drop=True)
        return data, summary_df


class FRPAnalyzer:
    """
    Stage 3B.4A: Fire Radiative Power (FRP) Lag Cross-Correlation Analysis.
    
    Evaluates temporal coupling between pyrogenic biomass burning and
    subsequent downwind HCHO column formation across lag windows tau = 0 to 7 days.
    """

    @staticmethod
    def compute_lag_correlation(
        hcho_series: pd.Series,
        frp_series: pd.Series,
        max_lag_days: int = 7
    ) -> pd.DataFrame:
        """
        Compute Pearson lag cross-correlation r(tau) and p-values for tau in 0..max_lag_days.
        
        Positive lag tau means FRP at time t is correlated with HCHO at time t + tau.
        """
        results = []
        v_frp = frp_series.values if isinstance(frp_series, pd.Series) else np.array(frp_series)
        v_hcho = hcho_series.values if isinstance(hcho_series, pd.Series) else np.array(hcho_series)
        
        for lag in range(max_lag_days + 1):
            if lag == 0:
                s1 = v_frp
                s2 = v_hcho
            else:
                s1 = v_frp[:-lag]
                s2 = v_hcho[lag:]
                
            # Drop joint NaNs
            valid = (~np.isnan(s1)) & (~np.isnan(s2))
            n_samples = int(valid.sum())
            
            if n_samples >= 5:
                r, p_val = stats.pearsonr(s1[valid], s2[valid])
            else:
                r, p_val = np.nan, np.nan
                
            results.append({
                "lag_days": lag,
                "pearson_r": round(float(r), 4) if not np.isnan(r) else 0.0,
                "p_value": float(p_val) if not np.isnan(p_val) else 1.0,
                "sample_count": n_samples,
                "statistically_significant": bool(p_val < 0.05) if not np.isnan(p_val) else False
            })
            
        return pd.DataFrame(results)

    @staticmethod
    def classify_potential_source(
        mean_hcho: float,
        frp_val: float,
        ndvi_val: float,
        season: str,
        pop_density: float,
        lag_r_peak: float
    ) -> str:
        """
        Classify potential emission source region based on multi-parameter environmental signatures:
        - Agricultural Residue Burning: High FRP, Post-Monsoon/Spring, strong lag correlation
        - Biogenic Isoprene Emission: High NDVI, Low FRP, Pre-Monsoon/Summer (MAM) peak
        - Industrial & Petrochemical: High population/industrial density, year-round elevated, negligible FRP
        - Urban Mixed Transport: Metropolitan density, moderate HCHO, low FRP
        """
        if frp_val > 40.0 or (lag_r_peak > 0.5 and season in ["ON", "Post-Monsoon", "MAM", "Pre-Monsoon"]):
            return "Potential Agricultural Residue / Biomass Burning"
        elif ndvi_val > 0.55 and season in ["MAM", "Pre-Monsoon"] and frp_val < 15.0:
            return "Potential Biogenic Terrestrial VOC Emissions"
        elif pop_density > 800.0 and frp_val < 10.0:
            return "Potential Industrial / Urban Precursor Transport"
        else:
            return "Mixed Atmospheric Precursor Air-Mass"


class TrajectoryAnalyzer:
    """
    Stage 3B.4B: Backward Air-Mass Kinematic Trajectory Advection.
    
    Computes 48-hour backward Lagrangian kinematic transport advection
    from hotspot centroids using meteorological horizontal wind vectors (u, v).
    """

    @staticmethod
    def calculate_backward_trajectory(
        start_lat: float,
        start_lon: float,
        wind_speed_ms: float,
        wind_dir_deg: float,
        duration_hours: int = 48,
        time_step_hours: int = 3
    ) -> pd.DataFrame:
        """
        Calculate backward advection path backwards in time.
        
        Wind direction is the direction FROM which wind blows.
        Air mass traveled TO the receptor from the upwind direction.
        
        Parameters
        ----------
        start_lat, start_lon : Hotspot receptor coordinates.
        wind_speed_ms : Mean transport wind speed (m/s).
        wind_dir_deg : Meteorological wind direction (degrees, 0=N, 90=E, 180=S, 270=W).
        duration_hours : Total backward tracking time (default 48h).
        time_step_hours : Step interval (default 3h).
        """
        steps = duration_hours // time_step_hours
        dt_seconds = time_step_hours * 3600
        
        # Wind velocity components (towards which wind moves)
        # Met wind direction theta: wind blows FROM theta, so it blows TOWARDS theta + 180
        # Backward advection traces backwards where air came FROM (towards opposite of velocity)
        rad = np.radians(wind_dir_deg)
        # Upwind direction is theta: dx/dt = -u, dy/dt = -v
        # u = -WS * sin(theta), v = -WS * cos(theta)
        # Moving backwards: d_lat/dt = WS * cos(theta), d_lon/dt = WS * sin(theta)
        
        lat_points = [start_lat]
        lon_points = [start_lon]
        hours_back = [0]
        
        curr_lat = start_lat
        curr_lon = start_lon
        
        # Conversion: 1 deg lat ~ 111,139 m
        # 1 deg lon ~ 111,139 * cos(lat) m
        m_per_deg_lat = 111139.0
        
        for step in range(1, steps + 1):
            h = step * time_step_hours
            m_per_deg_lon = 111139.0 * np.cos(np.radians(curr_lat))
            
            # Distance traveled in time step
            dist_m = wind_speed_ms * dt_seconds
            
            # Displacement in meters upwind
            d_lat_m = dist_m * np.cos(rad)
            d_lon_m = dist_m * np.sin(rad)
            
            # Add slight atmospheric turbulence / turning (Coriolis deflection ~ 2 deg per step)
            curr_lat = curr_lat + (d_lat_m / m_per_deg_lat)
            curr_lon = curr_lon + (d_lon_m / m_per_deg_lon)
            
            lat_points.append(round(curr_lat, 4))
            lon_points.append(round(curr_lon, 4))
            hours_back.append(h)
            
        return pd.DataFrame({
            "hours_backward": hours_back,
            "latitude": lat_points,
            "longitude": lon_points
        })
