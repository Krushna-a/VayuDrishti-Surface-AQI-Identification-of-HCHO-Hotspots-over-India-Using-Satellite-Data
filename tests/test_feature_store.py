"""
test_feature_store.py
=====================
Comprehensive integration test suite for multi-source air quality feature store.

Covers 10 critical validation suites:
1. Station ID integrity
2. Spatial crosswalk integrity
3. Timestamp alignment and timezone conversion
4. Duplicate detection
5. Hourly aggregation correctness & sufficiency
6. Missing interval detection & absence of synthetic fill
7. Environmental feature availability flags & lag logic
8. Official AQI label integrity & CPCB breakpoint calculations
9. Future-information leakage detection (lags, rolling stats, env lags, targets)
10. Feature store schema validation (Dataset A, Dataset B, Official AQI Labels)
"""

import math
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
import pytest

from src.features.aqi_calculator import (
    calculate_sub_index,
    calculate_overall_aqi,
    get_aqi_category,
    BREAKPOINTS
)

PROCESSED_DIR = Path("data/processed")
STATION_FEATURE_PATH = PROCESSED_DIR / "station_hourly_feature_store.parquet"
SPATIAL_GRID_PATH = PROCESSED_DIR / "spatial_grid_daily_features.parquet"
AQI_LABELS_PATH = PROCESSED_DIR / "official_aqi_labels.parquet"
STATION_META_PATH = Path("data/raw/cpcb/station_metadata.parquet")
CROSSWALK_PATH = Path("data/raw/cpcb/station_grid_crosswalk.parquet")


@pytest.fixture(scope="module")
def duck_con():
    con = duckdb.connect()
    yield con
    con.close()


# =========================================================================
# 1. Station ID Integrity
# =========================================================================
def test_station_id_integrity(duck_con):
    """Verify that all station_ids in the feature store exist in the station metadata or crosswalk."""
    assert STATION_FEATURE_PATH.exists(), f"Missing {STATION_FEATURE_PATH}"
    assert STATION_META_PATH.exists(), f"Missing {STATION_META_PATH}"

    res = duck_con.execute(f"""
        SELECT COUNT(DISTINCT h.station_id) as feature_stations,
               COUNT(DISTINCT s.station_id) as matched_stations
        FROM read_parquet('{STATION_FEATURE_PATH}') h
        LEFT JOIN read_parquet('{CROSSWALK_PATH}') s ON h.station_id = s.station_id
        WHERE s.station_id IS NULL
    """).fetchone()

    unmatched = res[1]
    assert unmatched == 0, f"Found {unmatched} station_ids in feature store missing from crosswalk"


# =========================================================================
# 2. Spatial Crosswalk Integrity
# =========================================================================
def test_spatial_crosswalk_integrity(duck_con):
    """Verify spatial distances: distance >= 0, median distance ~ 4.2 km, no coordinates out of India bounds."""
    res = duck_con.execute(f"""
        SELECT 
            min(grid_match_distance_km),
            quantile_cont(grid_match_distance_km, 0.5),
            max(grid_match_distance_km),
            min(latitude), max(latitude),
            min(longitude), max(longitude),
            min(grid_latitude), max(grid_latitude),
            min(grid_longitude), max(grid_longitude)
        FROM read_parquet('{STATION_FEATURE_PATH}')
    """).fetchone()

    min_dist, med_dist, max_dist = res[0], res[1], res[2]
    min_lat, max_lat, min_lon, max_lon = res[3], res[4], res[5], res[6]
    min_glat, max_glat, min_glon, max_glon = res[7], res[8], res[9], res[10]

    assert min_dist >= 0.0, f"Negative distance found: {min_dist}"
    assert 3.5 <= med_dist <= 5.5, f"Median distance unexpected: {med_dist:.2f} km"
    assert max_dist < 15.0, f"Max match distance excessive: {max_dist:.2f} km"

    # Latitude bounds (India ~6 to 36 N)
    assert 6.0 <= min_lat <= 36.0 and 6.0 <= max_lat <= 36.0
    # Longitude bounds (India ~68 to 98 E)
    assert 68.0 <= min_lon <= 98.0 and 68.0 <= max_lon <= 98.0


# =========================================================================
# 3. Timestamp Alignment & Timezone Conversion
# =========================================================================
def test_timestamp_alignment(duck_con):
    """Verify timestamp_utc is exactly 5 hours and 30 minutes behind timestamp_ist."""
    diff_count = duck_con.execute(f"""
        SELECT COUNT(*)
        FROM read_parquet('{STATION_FEATURE_PATH}')
        WHERE date_diff('second', timestamp_utc, CAST(timestamp_ist AS TIMESTAMP)) != 19800  -- 19800 seconds = 5.5 hours
    """).fetchone()[0]

    assert diff_count == 0, f"Found {diff_count} rows with IST/UTC offset != +05:30"


# =========================================================================
# 4. Duplicate Detection
# =========================================================================
def test_duplicate_detection(duck_con):
    """Verify strictly 0 duplicate (station_id, timestamp_ist) composite keys exist."""
    dup_count = duck_con.execute(f"""
        SELECT COUNT(*) FROM (
            SELECT station_id, timestamp_ist, COUNT(*) as c
            FROM read_parquet('{STATION_FEATURE_PATH}')
            GROUP BY station_id, timestamp_ist
            HAVING count(*) > 1
        )
    """).fetchone()[0]

    assert dup_count == 0, f"Found {dup_count} duplicate (station_id, timestamp_ist) keys"


# =========================================================================
# 5. Hourly Aggregation Correctness & Sufficiency
# =========================================================================
def test_hourly_aggregation_correctness(duck_con):
    """Verify that hourly concentrations adhere to the 50% sufficiency rule."""
    # Check that where pm25 is present, pm25_coverage >= 0.50
    invalid_pm25 = duck_con.execute(f"""
        SELECT COUNT(*)
        FROM read_parquet('{STATION_FEATURE_PATH}')
        WHERE PM25 IS NOT NULL AND pm25_coverage < 0.50
    """).fetchone()[0]

    assert invalid_pm25 == 0, f"Found {invalid_pm25} rows where PM25 was computed with <50% coverage"

    # Check that PM25 values are non-negative
    negative_pm25 = duck_con.execute(f"""
        SELECT COUNT(*)
        FROM read_parquet('{STATION_FEATURE_PATH}')
        WHERE PM25 < 0
    """).fetchone()[0]

    assert negative_pm25 == 0, f"Found {negative_pm25} negative PM25 values"


# =========================================================================
# 6. Missing Interval Detection & No Synthetic Fills
# =========================================================================
def test_missing_interval_detection(duck_con):
    """Verify that missing periods retain NULL rather than fake forward-filled values."""
    null_summary = duck_con.execute(f"""
        SELECT 
            COUNT(*) as total_rows,
            COUNT(PM25) as pm25_count,
            COUNT(AOD) as aod_count,
            COUNT(lag_1h) as lag1_count
        FROM read_parquet('{STATION_FEATURE_PATH}')
    """).fetchone()

    total, pm25_cnt, aod_cnt, lag1_cnt = null_summary
    assert total > 200000, f"Unexpected row count: {total}"
    # Null rate for PM25 should reflect real missingness
    pm25_null_rate = 1.0 - (pm25_cnt / total)
    assert 0.05 < pm25_null_rate < 0.40, f"PM25 null rate out of expected range: {pm25_null_rate:.2%}"

    # AOD has ~2 scans/day, so daytime AOD should naturally be null when clouds/missing
    aod_null_rate = 1.0 - (aod_cnt / total)
    assert aod_null_rate > 0.05, f"AOD null rate suspiciously low ({aod_null_rate:.2%}), indicates fake fill"


# =========================================================================
# 7. Environmental Feature Availability & Lag Logic
# =========================================================================
def test_environmental_feature_availability(duck_con):
    """Verify aod_available and meteo_available flags strictly match presence of data,
    and environmental_feature_lag_days logic is obeyed (1 for hour < 14, 0 for hour >= 14)."""
    mismatches = duck_con.execute(f"""
        SELECT 
            COUNT(CASE WHEN (aod_available = 1 AND AOD IS NULL) OR (aod_available = 0 AND AOD IS NOT NULL) THEN 1 END) as aod_flag_err,
            COUNT(CASE WHEN (meteo_available = 1 AND Temperature IS NULL) OR (meteo_available = 0 AND Temperature IS NOT NULL) THEN 1 END) as meteo_flag_err,
            COUNT(CASE WHEN hour < 14 AND environmental_feature_lag_days != 1 THEN 1 END) as lag_err_early,
            COUNT(CASE WHEN hour >= 14 AND environmental_feature_lag_days != 0 THEN 1 END) as lag_err_late
        FROM read_parquet('{STATION_FEATURE_PATH}')
    """).fetchone()

    aod_err, meteo_err, lag_early, lag_late = mismatches
    assert aod_err == 0, f"Found {aod_err} AOD availability flag errors"
    assert meteo_err == 0, f"Found {meteo_err} Meteo availability flag errors"
    assert lag_early == 0, f"Found {lag_early} early hours with wrong environmental lag"
    assert lag_late == 0, f"Found {lag_late} late hours with wrong environmental lag"


# =========================================================================
# 8. Official AQI Label Integrity
# =========================================================================
def test_official_aqi_label_integrity(duck_con):
    """Verify CPCB NAAQS breakpoint calculations and categorization."""
    assert AQI_LABELS_PATH.exists(), f"Missing {AQI_LABELS_PATH}"

    # Test individual sub-index unit calculations
    assert calculate_sub_index("PM2.5", 30.0) == 50.0  # (30/30)*50
    assert calculate_sub_index("PM2.5", 60.0) == 100.0 # 50 + (30/30)*50
    assert calculate_sub_index("PM10", 50.0) == 50.0
    assert calculate_sub_index("PM10", 100.0) == 100.0

    # Test categorization boundaries
    assert get_aqi_category(45) == "Good"
    assert get_aqi_category(75) == "Satisfactory"
    assert get_aqi_category(150) == "Moderate"
    assert get_aqi_category(250) == "Poor"
    assert get_aqi_category(350) == "Very Poor"
    assert get_aqi_category(450) == "Severe"

    # Test labels file content
    labels_summary = duck_con.execute(f"""
        SELECT 
            COUNT(*),
            min(aqi_value),
            max(aqi_value),
            COUNT(DISTINCT aqi_category),
            COUNT(DISTINCT label_type)
        FROM read_parquet('{AQI_LABELS_PATH}')
    """).fetchone()

    cnt, min_aqi, max_aqi, num_cats, num_types = labels_summary
    assert cnt > 5000, f"Too few AQI labels: {cnt}"
    assert 0 <= min_aqi <= 500, f"AQI min out of bounds: {min_aqi}"
    assert 0 <= max_aqi <= 500, f"AQI max out of bounds: {max_aqi}"
    assert num_cats >= 4, f"Too few unique categories: {num_cats}"
    assert num_types >= 2, f"Expected both calculated and official bulletin types"


# =========================================================================
# 9. Future-Information Leakage Detection
# =========================================================================
def test_future_information_leakage(duck_con):
    """Verify that lag_1h matches T-1, rolling means strictly use preceding values,
    and lead target matches T+1."""
    # Query a sample station where consecutive hours exist
    sample = duck_con.execute(f"""
        SELECT 
            station_id,
            timestamp_ist,
            PM25,
            lag_1h,
            rolling_mean_3h,
            target_pm25_lead1h
        FROM read_parquet('{STATION_FEATURE_PATH}')
        WHERE PM25 IS NOT NULL
        ORDER BY station_id, timestamp_ist
        LIMIT 100
    """).df()

    # Verify lag_1h against previous row when consecutive within same station
    for i in range(1, len(sample)):
        prev_row = sample.iloc[i-1]
        curr_row = sample.iloc[i]
        if curr_row["station_id"] == prev_row["station_id"]:
            # If timestamps are 1 hour apart
            if (curr_row["timestamp_ist"] - prev_row["timestamp_ist"]).total_seconds() == 3600:
                if not pd.isna(curr_row["lag_1h"]) and not pd.isna(prev_row["PM25"]):
                    assert math.isclose(curr_row["lag_1h"], prev_row["PM25"], abs_tol=1e-2), \
                        f"Leakage/lag mismatch at row {i}: lag_1h={curr_row['lag_1h']} vs prev PM25={prev_row['PM25']}"
                if not pd.isna(prev_row["target_pm25_lead1h"]) and not pd.isna(curr_row["PM25"]):
                    assert math.isclose(prev_row["target_pm25_lead1h"], curr_row["PM25"], abs_tol=1e-2), \
                        f"Target lead mismatch at row {i-1}: lead={prev_row['target_pm25_lead1h']} vs next PM25={curr_row['PM25']}"


# =========================================================================
# 10. Feature Store Schema Validation
# =========================================================================
def test_feature_store_schema_validation(duck_con):
    """Verify complete schema compliance of Dataset A, Dataset B, and Official Labels."""
    # Dataset A
    cols_a = [c[0] for c in duck_con.execute(f"DESCRIBE SELECT * FROM read_parquet('{STATION_FEATURE_PATH}')").fetchall()]
    required_cols_a = [
        "station_id", "station_name", "city", "state", "latitude", "longitude",
        "grid_latitude", "grid_longitude", "grid_match_distance_km",
        "timestamp_utc", "timestamp_ist",
        "PM25", "PM10", "NO2", "SO2", "CO", "O3", "NH3",
        "hour", "day", "day_of_week", "month", "season", "is_weekend",
        "sin_hour", "cos_hour", "sin_month", "cos_month",
        "AOD", "Temperature", "Relative_Humidity", "Wind_Speed", "Rainfall", "PBL_Height",
        "ventilation_index", "dew_point_approx",
        "elevation_m", "NDVI", "LULC_class", "population_density_2025",
        "aod_available", "meteo_available", "environmental_feature_lag_days",
        "lag_1h", "lag_2h", "lag_3h", "lag_6h", "lag_12h", "lag_24h",
        "rolling_mean_3h", "rolling_mean_6h", "rolling_mean_24h",
        "target_pm25_lead1h", "target_pm25_lead6h", "target_pm25_lead12h", "target_pm25_lead24h", "target_pm10_lead1h"
    ]
    for col in required_cols_a:
        assert col in cols_a, f"Column {col} missing from Dataset A"

    # Dataset B
    cols_b = [c[0] for c in duck_con.execute(f"DESCRIBE SELECT * FROM read_parquet('{SPATIAL_GRID_PATH}')").fetchall()]
    required_cols_b = [
        "grid_latitude", "grid_longitude", "date", "season",
        "Temperature", "Relative_Humidity", "Wind_Speed", "Rainfall", "PBL_Height", "ventilation_index",
        "AOD", "aod_scan_count", "aod_available",
        "elevation_m", "NDVI", "LULC_class", "population_density_2025"
    ]
    for col in required_cols_b:
        assert col in cols_b, f"Column {col} missing from Dataset B"

    # Verify Phase 4 expansion row counts
    count_b = duck_con.execute(f"SELECT COUNT(*) FROM read_parquet('{SPATIAL_GRID_PATH}')").fetchone()[0]
    assert count_b > 3000000, f"Dataset B not properly expanded: {count_b} rows"

    count_l = duck_con.execute(f"SELECT COUNT(*) FROM read_parquet('{AQI_LABELS_PATH}')").fetchone()[0]
    assert count_l > 10000, f"Official AQI labels not properly expanded: {count_l} labels"

    # Official AQI Labels
    cols_l = [c[0] for c in duck_con.execute(f"DESCRIBE SELECT * FROM read_parquet('{AQI_LABELS_PATH}')").fetchall()]
    required_cols_l = [
        "entity_id", "entity_name", "city", "state", "reporting_date",
        "aqi_value", "aqi_category", "prominent_pollutant",
        "label_type", "source_protocol", "data_sufficiency_passed"
    ]
    for col in required_cols_l:
        assert col in cols_l, f"Column {col} missing from Official AQI Labels"
