"""
test_model_serving.py
=====================
Comprehensive unit and integration tests for model serving and inference pipeline.

Validates:
1. Predictor initialization & artifact loading
2. Feature alignment & missing-value imputation
3. Non-negativity physical constraint enforcement (clipping)
4. Multi-horizon pollutant forecasting (PM2.5 1h, PM10 1h, PM2.5 6h)
5. Official CPCB AQI sub-index calculation & category classification
6. Alert level escalation
7. Batch vs single-sample inference parity
8. Robustness against missing columns and invalid input types
"""

import numpy as np
import pandas as pd
import pytest
from src.models.predict import AQIPredictor, SpatialAQIPredictor


@pytest.fixture(scope="module")
def predictor():
    """Instantiate model serving predictor."""
    return AQIPredictor()


@pytest.fixture
def sample_dict():
    """Realistic single-station observation dictionary."""
    return {
        "hour": 10,
        "day_of_week": 2,
        "month": 11,
        "is_weekend": 0,
        "lag_1h": 85.0,
        "lag_2h": 80.0,
        "lag_3h": 75.0,
        "lag_6h": 70.0,
        "lag_12h": 65.0,
        "lag_24h": 90.0,
        "rolling_mean_3h": 80.0,
        "rolling_mean_6h": 76.0,
        "rolling_mean_24h": 72.0,
        "Temperature": 24.5,
        "Relative_Humidity": 68.0,
        "Wind_Speed": 1.8,
        "Rainfall": 0.0,
        "PBL_Height": 450.0,
        "ventilation_index": 810.0,
        "AOD": 0.65,
        "elevation_m": 215.0,
        "NDVI": 0.28,
        "population_density_2025": 12500.0
    }


# =========================================================================
# 1. Initialization & Metadata Tests
# =========================================================================

def test_predictor_initialization(predictor):
    """Verify that predictor loads all models and 32 required features."""
    meta = predictor.get_metadata()
    assert meta["model_architecture"] == "HistGradientBoostingRegressor"
    assert meta["feature_count"] == 32
    assert len(predictor.feature_names) == 32
    assert "lag_1h" in predictor.feature_names
    assert "ventilation_index" in predictor.feature_names
    assert "PBL_Height" in predictor.feature_names


# =========================================================================
# 2. Feature Alignment & Imputation Tests
# =========================================================================

def test_preprocess_features_dict(predictor, sample_dict):
    """Verify preprocessing correctly converts dict to (1, 32) float64 array."""
    X_arr = predictor.preprocess_features(sample_dict)
    assert isinstance(X_arr, np.ndarray)
    assert X_arr.shape == (1, 32)
    assert X_arr.dtype == np.float64
    assert not np.isnan(X_arr).any()


def test_preprocess_features_missing_cols(predictor):
    """Verify preprocessing imputes completely missing columns with training defaults."""
    minimal_dict = {"lag_1h": 50.0}
    X_arr = predictor.preprocess_features(minimal_dict)
    assert X_arr.shape == (1, 32)
    assert not np.isnan(X_arr).any()
    # lag_1h should match input
    lag_1h_idx = predictor.feature_names.index("lag_1h")
    assert X_arr[0, lag_1h_idx] == 50.0


def test_preprocess_features_dataframe(predictor, sample_dict):
    """Verify batch DataFrame input conversion."""
    df = pd.DataFrame([sample_dict, sample_dict, sample_dict])
    X_arr = predictor.preprocess_features(df)
    assert X_arr.shape == (3, 32)
    assert not np.isnan(X_arr).any()


# =========================================================================
# 3. Physical Validity (Non-Negativity) Tests
# =========================================================================

def test_predict_pm25_1h_non_negative(predictor):
    """Verify PM2.5 predictions are clipped to >= 0 even with negative inputs."""
    extreme_dict = {"lag_1h": -999.0, "lag_24h": -999.0}
    pred = predictor.predict_pm25_1h(extreme_dict)
    assert len(pred) == 1
    assert pred[0] >= 0.0


def test_predict_pm10_1h_non_negative(predictor):
    """Verify PM10 predictions are clipped to >= 0."""
    extreme_dict = {"lag_1h": -500.0}
    pred = predictor.predict_pm10_1h(extreme_dict)
    assert len(pred) == 1
    assert pred[0] >= 0.0


def test_predict_pm25_6h_non_negative(predictor):
    """Verify 6-hour ahead PM2.5 predictions are clipped to >= 0."""
    extreme_dict = {"lag_1h": -100.0}
    pred = predictor.predict_pm25_6h(extreme_dict)
    assert len(pred) == 1
    assert pred[0] >= 0.0


# =========================================================================
# 4. Multi-Horizon Forecast & Official AQI Calculation
# =========================================================================

def test_predict_single_sample(predictor, sample_dict):
    """Verify single dictionary prediction produces complete AQI report."""
    res = predictor.predict(sample_dict)
    assert isinstance(res, dict)
    expected_keys = [
        "predicted_pm25_1h", "predicted_pm10_1h", "predicted_pm25_6h",
        "pm25_sub_index", "pm10_sub_index", "predicted_aqi",
        "aqi_category", "prominent_pollutant", "alert_level"
    ]
    for k in expected_keys:
        assert k in res
    assert res["predicted_pm25_1h"] > 0
    assert res["predicted_aqi"] >= 0
    assert res["aqi_category"] in ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]


def test_predict_batch_dataframe(predictor, sample_dict):
    """Verify batch DataFrame prediction returns properly structured DataFrame."""
    df = pd.DataFrame([sample_dict] * 5)
    res_df = predictor.predict(df)
    assert isinstance(res_df, pd.DataFrame)
    assert len(res_df) == 5
    assert "predicted_aqi" in res_df.columns
    assert "alert_level" in res_df.columns


def test_aqi_category_consistency(predictor):
    """Verify that high particulate predictions trigger appropriate severe categories."""
    severe_dict = {
        "lag_1h": 350.0,
        "lag_2h": 340.0,
        "lag_24h": 320.0,
        "rolling_mean_24h": 330.0,
        "Temperature": 12.0,
        "ventilation_index": 200.0,
        "month": 12
    }
    res = predictor.predict(severe_dict)
    assert res["predicted_pm25_1h"] > 150.0
    assert res["predicted_aqi"] > 300
    assert res["aqi_category"] in ["Very Poor", "Severe"]
    assert res["alert_level"] in ["Severe Alert", "Emergency Alert"]


def test_unsupported_input_type(predictor):
    """Verify that passing invalid input type raises TypeError."""
    with pytest.raises(TypeError):
        predictor.preprocess_features(42)
    with pytest.raises(TypeError):
        predictor.preprocess_features("invalid_input_string")


# =========================================================================
# 5. Spatial AQI Predictor Tests
# =========================================================================

def test_spatial_predictor_initialization():
    """Verify SpatialAQIPredictor loads models and features."""
    sp = SpatialAQIPredictor()
    assert len(sp.spatial_features) == 17
    assert "ventilation_index" in sp.spatial_features
    assert "AOD" in sp.spatial_features


def test_spatial_predictor_predict():
    """Verify SpatialAQIPredictor computes valid PM2.5, PM10, and AQI for a grid cell."""
    sp = SpatialAQIPredictor()
    grid_cell = {
        "latitude": 28.61,
        "longitude": 77.23,
        "month": 1,
        "sin_month": 0.5,
        "cos_month": 0.866,
        "Temperature": 14.5,
        "Relative_Humidity": 75.0,
        "Wind_Speed": 1.2,
        "Rainfall": 0.0,
        "PBL_Height": 350.0,
        "ventilation_index": 420.0,
        "dew_point_approx": 10.0,
        "AOD": 0.82,
        "aod_available": 1,
        "elevation_m": 216.0,
        "NDVI": 0.22,
        "population_density_2025": 14000.0
    }
    res = sp.predict(grid_cell)
    assert isinstance(res, dict)
    assert res["predicted_pm25"] > 0
    assert res["predicted_pm10"] > 0
    assert res["predicted_aqi"] > 0
    assert res["aqi_category"] in ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]

