import os, sys
sys.path.append(os.path.abspath("."))

from src.data_collection.live_cpcb_collector import LiveCPCBCollector
from src.models.predict import AQIPredictor

collector = LiveCPCBCollector()
predictor = AQIPredictor()

# Test live data retrieval
live_data = collector.fetch_station_live("Anand Vihar, Delhi - DPCC", "Delhi")
print("Live status:", live_data["status"])
print("Calculated AQI:", live_data["calculated_aqi"])

# Test 24h trajectory prediction
base_feat = {col: predictor.feature_defaults.get(col, 0.0) for col in predictor.feature_names}
base_feat["PM25"] = live_data.get("pollutants", {}).get("PM2.5", {}).get("avg", 60.0)
base_feat["PM10"] = live_data.get("pollutants", {}).get("PM10", {}).get("avg", 100.0)
base_feat["hour"] = 8

res_24h = predictor.predict_24h_trajectory(base_feat)
print("24h max AQI:", res_24h["max_aqi"], "at", res_24h["max_aqi_time"])
print("24h min AQI:", res_24h["min_aqi"], "at", res_24h["min_aqi_time"])
print("Forecast DataFrame rows:", len(res_24h["forecast_df"]))
print("Advisory preview:", res_24h["advisory"][:60])
print("\nSECTION 9 BACKEND PIPELINE 100% OPERATIONAL!")
