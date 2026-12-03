"""
test_live_and_24h_forecasting.py
================================
Unit tests for the Live CPCB Acquisition Engine and 24-Hour Forecasting System.
"""

import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timezone, timedelta
from src.data_collection.live_cpcb_collector import LiveCPCBCollector
from src.models.predict import AQIPredictor


@pytest.fixture
def collector():
    return LiveCPCBCollector()


@pytest.fixture
def predictor():
    return AQIPredictor()


def test_live_collector_initialization(collector):
    assert collector is not None
    cities = collector.get_available_cities()
    assert len(cities) >= 200
    assert "Delhi" in cities
    assert "Mumbai" in cities


def test_kolkata_timestamp_parsing(collector):
    ts_str = "17-11-2026 08:30:00"
    dt, formatted = collector.parse_kolkata_timestamp(ts_str)
    assert dt is not None
    assert dt.hour == 8
    assert dt.minute == 30
    assert "17 Nov 2026" in formatted


def test_freshness_calculation(collector):
    now_dt = datetime.now(collector.tz_kolkata)
    freshness = collector.calculate_freshness(now_dt)
    assert freshness["badge"] == "success"
    assert "Live" in freshness["label"]

    stale_dt = now_dt - timedelta(hours=36)
    freshness_stale = collector.calculate_freshness(stale_dt)
    assert freshness_stale["badge"] == "danger"
    assert "Stale" in freshness_stale["label"]


def test_live_collector_error_handling(monkeypatch):
    # Test that network failure returns status='unavailable' with exact required error message
    bad_collector = LiveCPCBCollector(api_url="https://invalid-non-existent-domain-12345.gov.in/test")
    res = bad_collector.fetch_station_live("Anand Vihar, Delhi - DPCC")
    assert res["status"] == "unavailable"
    assert "Live CPCB data currently unavailable" in res["error"]


def test_sensor_anomaly_detection(collector, monkeypatch):
    # Test that PM2.5 > PM10 inversion anomaly is flagged
    # Simulate records with PM2.5 = 180 and PM10 = 100
    simulated_records = [
        {"pollutant_id": "PM2.5", "avg_value": "180.0", "min_value": "150.0", "max_value": "210.0", "last_update": "17-11-2026 08:00:00"},
        {"pollutant_id": "PM10", "avg_value": "100.0", "min_value": "80.0", "max_value": "120.0", "last_update": "17-11-2026 08:00:00"}
    ]
    # Call internal parsing logic or monkeypatch
    monkeypatch.setattr(collector, "_query_api", lambda params: (True, {"records": simulated_records}, None))
    res = collector.fetch_station_live("Test Station")
    assert res["status"] == "success"
    assert len(res["sensor_anomalies"]) > 0
    assert "Inversion Anomaly" in res["sensor_anomalies"][0]


def test_predict_pm25_24h_non_negative(predictor):
    dummy_input = {col: 50.0 for col in predictor.feature_names}
    dummy_input["PM25"] = 120.0
    dummy_input["PM10"] = 180.0
    pred = predictor.predict_pm25_24h(dummy_input)
    assert isinstance(pred, np.ndarray)
    assert len(pred) == 1
    assert pred[0] >= 0.0


def test_predict_pm10_24h_non_negative(predictor):
    dummy_input = {col: 50.0 for col in predictor.feature_names}
    dummy_input["PM25"] = 120.0
    dummy_input["PM10"] = 180.0
    pred = predictor.predict_pm10_24h(dummy_input)
    assert isinstance(pred, np.ndarray)
    assert len(pred) == 1
    assert pred[0] >= 0.0


def test_predict_24h_trajectory_structure(predictor):
    dummy_input = {col: 50.0 for col in predictor.feature_names}
    dummy_input["PM2.5"] = 135.0
    dummy_input["PM10"] = 210.0
    dummy_input["hour"] = 8

    res = predictor.predict_24h_trajectory(dummy_input)
    assert "forecast_df" in res
    df = res["forecast_df"]
    assert len(df) == 24
    assert "predicted_aqi" in df.columns
    assert "aqi_category" in df.columns
    assert "aqi_lower" in df.columns
    assert "aqi_upper" in df.columns
    assert res["max_aqi"] >= res["min_aqi"]
    assert len(res["advisory"]) > 0
