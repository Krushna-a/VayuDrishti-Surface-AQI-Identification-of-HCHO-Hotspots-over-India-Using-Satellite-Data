"""
tests/test_hcho_pipeline.py
===========================
Automated test suite for the HCHO Hotspot Identification and Mapping module.

Verifies:
- Stage 3B.1: Unit conversions, quality assurance filtering, and missing data preservation.
- Stage 3B.2: Z-score anomaly calculation, baseline aggregation, and threshold gating.
- Stage 3B.3: Geospatial DBSCAN clustering with spherical Haversine metric.
- Stage 3B.4: Fire Radiative Power (FRP) lag cross-correlation and trajectory kinematic calculations.
"""

import pytest
import numpy as np
import pandas as pd

from src.hcho.hcho_processor import (
    HCHODataProcessor,
    HCHOAnomalyDetector,
    HCHOHotspotClusterer,
    FRPAnalyzer,
    TrajectoryAnalyzer,
    MOL_M2_TO_UMOL_M2,
    MOL_M2_TO_1E15_MOLEC_CM2,
    EARTH_RADIUS_KM,
    MIN_QA_VALUE
)


def test_unit_conversion():
    """Verify standard SI mol/m2 to umol/m2 and 1e15 molec/cm2 conversion."""
    val_mol = 0.0001  # 1e-4 mol/m2
    umol, pmolec = HCHODataProcessor.convert_units(val_mol)
    assert np.isclose(umol, 100.0)
    assert np.isclose(pmolec, 6.02214076)


def test_quality_filtering():
    """Verify that pixels below qa_value threshold are marked NaN, NEVER zero."""
    processor = HCHODataProcessor(qa_threshold=0.5)
    df = pd.DataFrame({
        "qa_value": [0.8, 0.45, 0.2, 0.9],
        "hcho_mol_m2": [1e-4, 1.5e-4, 2e-4, 0.8e-4]
    })
    cleaned = processor.filter_quality(df)
    
    assert cleaned["hcho_mol_m2"].iloc[0] == 1e-4
    assert np.isnan(cleaned["hcho_mol_m2"].iloc[1])
    assert np.isnan(cleaned["hcho_mol_m2"].iloc[2])
    assert cleaned["hcho_mol_m2"].iloc[3] == 0.8e-4


def test_seasonal_subsetting():
    """Verify month-to-season mapping according to Indian meteorological standards."""
    df = pd.DataFrame({"month": [1, 4, 7, 10, 12]})
    mapped = HCHODataProcessor.aggregate_seasonal(df)
    expected = ["DJF", "MAM", "JJAS", "ON", "DJF"]
    assert list(mapped["season_hcho"]) == expected


def test_z_score_anomaly_detection():
    """Verify standardized Z-score computation: Z = (X - mu) / sigma."""
    detector = HCHOAnomalyDetector(anomaly_threshold=2.0)
    # Synthetic group where 10 values have mean~100, std~3, and an extreme outlier at 150 (Z > 3.0)
    vals = [100.0, 101.0, 99.0, 100.0, 102.0, 98.0, 100.0, 101.0, 99.0, 150.0]
    df = pd.DataFrame({"season": ["Winter"] * len(vals), "hcho_umol_m2": vals})
    
    anom_df = detector.calculate_anomalies(df, value_col="hcho_umol_m2", group_col="season")
    assert "z_score" in anom_df.columns
    assert "is_anomaly" in anom_df.columns
    # 150.0 should be marked as an anomaly
    assert bool(anom_df.loc[anom_df["hcho_umol_m2"] == 150.0, "is_anomaly"].values[0]) is True
    # Baseline points should not be anomalies
    assert bool(anom_df.loc[anom_df["hcho_umol_m2"] == 100.0, "is_anomaly"].values[0]) is False


def test_dbscan_haversine_clustering():
    """Verify DBSCAN geospatial clustering with Haversine spherical distance metric."""
    clusterer = HCHOHotspotClusterer(eps_km=70.0, min_samples=3)
    
    # Create tightly grouped points near Delhi (lat ~ 28.6, lon ~ 77.2)
    lats = [28.60, 28.65, 28.58, 28.62, 19.07]  # 4 near Delhi, 1 in Mumbai (noise)
    lons = [77.20, 77.22, 77.18, 77.25, 72.87]
    z_scores = [2.5, 2.8, 2.3, 2.6, 2.7]
    hcho_vals = [150.0, 160.0, 145.0, 155.0, 140.0]
    
    df = pd.DataFrame({
        "latitude": lats,
        "longitude": lons,
        "z_score": z_scores,
        "hcho_umol_m2": hcho_vals
    })
    
    pixel_df, summary_df = clusterer.fit_predict(df, filter_anomalies_only=False)
    
    # 4 points near Delhi should form a cluster
    assert len(summary_df) == 1
    assert summary_df["pixel_count"].iloc[0] == 4
    assert np.isclose(summary_df["centroid_latitude"].iloc[0], 28.61, atol=0.05)
    # The Mumbai point should be noise (-1)
    mumbai_cid = pixel_df.loc[pixel_df["latitude"] == 19.07, "cluster_id"].values[0]
    assert mumbai_cid == -1


def test_frp_lag_correlation():
    """Verify temporal lag correlation calculation between FRP and HCHO."""
    # Synthetic 30-day series where HCHO is FRP shifted by 1 day
    frp = pd.Series([10.0, 20.0, 50.0, 200.0, 150.0, 30.0, 10.0] + [10.0]*23)
    hcho = pd.Series([50.0, 50.0, 60.0, 100.0, 220.0, 180.0, 60.0] + [50.0]*23)
    
    lag_df = FRPAnalyzer.compute_lag_correlation(hcho, frp, max_lag_days=4)
    assert len(lag_df) == 5  # lags 0, 1, 2, 3, 4
    # Lag 1 should have high positive correlation
    r_lag1 = lag_df.loc[lag_df["lag_days"] == 1, "pearson_r"].values[0]
    assert r_lag1 > 0.70


def test_backward_trajectory_advection():
    """Verify 48-hour backward kinematic wind vector displacement."""
    start_lat = 28.65
    start_lon = 77.22
    # Wind from 315 deg (Northwest) at 4 m/s
    traj = TrajectoryAnalyzer.calculate_backward_trajectory(
        start_lat=start_lat,
        start_lon=start_lon,
        wind_speed_ms=4.0,
        wind_dir_deg=315.0,
        duration_hours=48,
        time_step_hours=6
    )
    assert len(traj) == 9  # 0, 6, 12, ..., 48h
    # Wind from NW (315): air came from NW (higher lat, lower lon)
    end_lat = traj["latitude"].iloc[-1]
    end_lon = traj["longitude"].iloc[-1]
    assert end_lat > start_lat
    assert end_lon < start_lon
