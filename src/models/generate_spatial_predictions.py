"""
generate_spatial_predictions.py
================================
Trains spatial environmental models and generates India-wide 26,001-grid
seasonal AQI prediction surfaces across all four Indian meteorological seasons.

Outputs:
- models/spatial_pm25_hgb.joblib
- models/spatial_pm10_hgb.joblib
- models/spatial_feature_names.json
- data/processed/spatial_aqi_predictions.parquet (104,004 rows)
"""

import os
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import json
import duckdb
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import r2_score, mean_absolute_error, root_mean_squared_error

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "4")

from src.features.aqi_calculator import calculate_sub_index, get_aqi_category

MODELS_DIR = Path("models")
PROCESSED_DIR = Path("data/processed")
STATION_HOURLY_PATH = PROCESSED_DIR / "station_hourly_feature_store.parquet"
SPATIAL_GRID_PATH = PROCESSED_DIR / "spatial_grid_daily_features.parquet"
OUTPUT_PREDICTIONS_PATH = PROCESSED_DIR / "spatial_aqi_predictions.parquet"

SPATIAL_FEATURES = [
    "latitude", "longitude", "month", "sin_month", "cos_month",
    "Temperature", "Relative_Humidity", "Wind_Speed", "Rainfall",
    "PBL_Height", "ventilation_index", "dew_point_approx",
    "AOD", "aod_available", "elevation_m", "NDVI", "population_density_2025"
]


def prepare_training_data():
    """Aggregate station hourly observations to station-daily for spatial modeling."""
    print("Loading station hourly feature store...")
    df_stations = pd.read_parquet(STATION_HOURLY_PATH)
    df_stations["date"] = pd.to_datetime(df_stations["timestamp_utc"]).dt.date

    station_daily = df_stations.groupby(["station_id", "date"]).agg({
        "PM25": "mean",
        "PM10": "mean",
        "latitude": "first",
        "longitude": "first",
        "month": "first",
        "sin_month": "first",
        "cos_month": "first",
        "Temperature": "mean",
        "Relative_Humidity": "mean",
        "Wind_Speed": "mean",
        "Rainfall": "mean",
        "PBL_Height": "mean",
        "ventilation_index": "mean",
        "dew_point_approx": "mean",
        "AOD": "mean",
        "aod_available": "first",
        "elevation_m": "first",
        "NDVI": "first",
        "population_density_2025": "first"
    }).reset_index()

    train = station_daily[station_daily["date"] < pd.to_datetime("2025-01-01").date()]
    val = station_daily[
        (station_daily["date"] >= pd.to_datetime("2025-01-01").date()) &
        (station_daily["date"] < pd.to_datetime("2025-07-01").date())
    ]

    return train, val


def train_and_evaluate():
    """Train spatial PM2.5 and PM10 regressors and persist models."""
    train, val = prepare_training_data()

    # Train PM2.5 model
    train_pm25 = train.dropna(subset=["PM25"])
    val_pm25 = val.dropna(subset=["PM25"])

    print(f"Training PM2.5 Spatial Model ({len(train_pm25)} train, {len(val_pm25)} val samples)...")
    m_pm25 = HistGradientBoostingRegressor(max_iter=250, l2_regularization=1.5, random_state=42)
    m_pm25.fit(train_pm25[SPATIAL_FEATURES].values, train_pm25["PM25"].values)

    val_preds_pm25 = m_pm25.predict(val_pm25[SPATIAL_FEATURES].values)
    r2_pm25 = r2_score(val_pm25["PM25"].values, val_preds_pm25)
    mae_pm25 = mean_absolute_error(val_pm25["PM25"].values, val_preds_pm25)
    rmse_pm25 = root_mean_squared_error(val_pm25["PM25"].values, val_preds_pm25)
    print(f"PM2.5 Spatial Model Validation -> R2: {r2_pm25:.4f}, MAE: {mae_pm25:.2f}, RMSE: {rmse_pm25:.2f}")

    # Train PM10 model
    train_pm10 = train.dropna(subset=["PM10"])
    val_pm10 = val.dropna(subset=["PM10"])

    print(f"Training PM10 Spatial Model ({len(train_pm10)} train, {len(val_pm10)} val samples)...")
    m_pm10 = HistGradientBoostingRegressor(max_iter=250, l2_regularization=1.5, random_state=42)
    m_pm10.fit(train_pm10[SPATIAL_FEATURES].values, train_pm10["PM10"].values)

    val_preds_pm10 = m_pm10.predict(val_pm10[SPATIAL_FEATURES].values)
    r2_pm10 = r2_score(val_pm10["PM10"].values, val_preds_pm10)
    mae_pm10 = mean_absolute_error(val_pm10["PM10"].values, val_preds_pm10)
    rmse_pm10 = root_mean_squared_error(val_pm10["PM10"].values, val_preds_pm10)
    print(f"PM10 Spatial Model Validation -> R2: {r2_pm10:.4f}, MAE: {mae_pm10:.2f}, RMSE: {rmse_pm10:.2f}")

    # Save models
    joblib.dump(m_pm25, MODELS_DIR / "spatial_pm25_hgb.joblib")
    joblib.dump(m_pm10, MODELS_DIR / "spatial_pm10_hgb.joblib")
    with open(MODELS_DIR / "spatial_feature_names.json", "w", encoding="utf-8") as f:
        json.dump(SPATIAL_FEATURES, f, indent=2)

    return m_pm25, m_pm10


def generate_spatial_grid_predictions(m_pm25, m_pm10):
    """Aggregate Dataset B to seasonal grid and compute continuous AQI predictions."""
    print("Aggregating Dataset B to seasonal 26,001 grid cells via DuckDB...")
    con = duckdb.connect()
    query = """
    SELECT 
        season,
        grid_latitude AS latitude,
        grid_longitude AS longitude,
        AVG(Temperature) AS Temperature,
        AVG(Relative_Humidity) AS Relative_Humidity,
        AVG(Wind_Speed) AS Wind_Speed,
        AVG(Rainfall) AS Rainfall,
        AVG(PBL_Height) AS PBL_Height,
        AVG(ventilation_index) AS ventilation_index,
        AVG(AOD) AS AOD,
        MAX(aod_available) AS aod_available,
        AVG(elevation_m) AS elevation_m,
        AVG(NDVI) AS NDVI,
        AVG(population_density_2025) AS population_density_2025
    FROM read_parquet('data/processed/spatial_grid_daily_features.parquet')
    GROUP BY season, grid_latitude, grid_longitude
    ORDER BY season, grid_latitude, grid_longitude
    """
    grid_df = con.execute(query).fetchdf()
    con.close()

    month_map = {"Winter": 1, "Pre-Monsoon": 4, "Monsoon": 7, "Post-Monsoon": 10}
    grid_df["month"] = grid_df["season"].map(month_map)
    grid_df["sin_month"] = np.sin(2 * np.pi * grid_df["month"] / 12)
    grid_df["cos_month"] = np.cos(2 * np.pi * grid_df["month"] / 12)
    grid_df["dew_point_approx"] = grid_df["Temperature"] - ((100 - grid_df["Relative_Humidity"]) / 5)

    print(f"Predicting continuous pollutant concentrations across {len(grid_df):,} grid-season cells...")
    X_spatial = grid_df[SPATIAL_FEATURES].values
    preds_pm25 = np.clip(m_pm25.predict(X_spatial), 0.0, None)
    preds_pm10 = np.clip(m_pm10.predict(X_spatial), 0.0, None)

    grid_df["predicted_pm25"] = np.round(preds_pm25, 2)
    grid_df["predicted_pm10"] = np.round(preds_pm10, 2)

    print("Computing official CPCB AQI sub-indices and categories...")
    pm25_sub = []
    pm10_sub = []
    aqi_vals = []
    cats = []
    prominents = []

    for p25, p10 in zip(preds_pm25, preds_pm10):
        s25 = calculate_sub_index("PM2.5", p25) or 0.0
        s10 = calculate_sub_index("PM10", p10) or 0.0
        pm25_sub.append(round(s25, 1))
        pm10_sub.append(round(s10, 1))
        overall = int(round(max(s25, s10)))
        aqi_vals.append(overall)
        cats.append(get_aqi_category(overall))
        prominents.append("PM2.5" if s25 >= s10 else "PM10")

    grid_df["pm25_sub_index"] = pm25_sub
    grid_df["pm10_sub_index"] = pm10_sub
    grid_df["predicted_aqi"] = aqi_vals
    grid_df["aqi_category"] = cats
    grid_df["prominent_pollutant"] = prominents

    print(f"Saving spatial grid predictions to {OUTPUT_PREDICTIONS_PATH}...")
    grid_df.to_parquet(OUTPUT_PREDICTIONS_PATH, index=False)
    print("Done! Spatial predictions saved successfully.")
    print("\nSeasonal Summary Statistics:")
    print(grid_df.groupby("season")[["predicted_pm25", "predicted_pm10", "predicted_aqi"]].mean())


if __name__ == "__main__":
    m_pm25, m_pm10 = train_and_evaluate()
    generate_spatial_grid_predictions(m_pm25, m_pm10)
