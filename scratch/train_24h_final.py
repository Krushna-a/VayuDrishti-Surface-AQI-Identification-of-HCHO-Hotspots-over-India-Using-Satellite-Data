import os, sys
sys.path.append(os.path.abspath("."))
os.environ["LOKY_MAX_CPU_COUNT"] = "4"

import duckdb
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from src.features.aqi_calculator import calculate_sub_index, get_aqi_category
import joblib, json

con = duckdb.connect()

df = con.query("""
    SELECT *
    FROM 'data/processed/station_hourly_feature_store.parquet'
    ORDER BY station_id, timestamp_ist
""").to_df()

if 'target_pm10_lead24h' not in df.columns or df['target_pm10_lead24h'].isna().all():
    df['target_pm10_lead24h'] = df.groupby('station_id')['PM10'].shift(-24)

if 'target_pm25_lead24h' not in df.columns:
    df['target_pm25_lead24h'] = df.groupby('station_id')['PM25'].shift(-24)

features_cand = [
    'PM25', 'PM10',
    'hour', 'day_of_week', 'month', 'is_weekend', 'sin_hour', 'cos_hour', 'sin_month', 'cos_month',
    'lag_1h', 'lag_2h', 'lag_3h', 'lag_6h', 'lag_12h', 'lag_24h',
    'rolling_mean_3h', 'rolling_mean_6h', 'rolling_mean_24h',
    'Temperature', 'Relative_Humidity', 'Wind_Speed', 'Rainfall', 'PBL_Height', 'ventilation_index', 'dew_point_approx',
    'AOD', 'aod_scan_count', 'aod_available', 'elevation_m', 'NDVI', 'population_density_2025'
]

for col in features_cand:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')

df_sorted = df.sort_values('timestamp_ist').reset_index(drop=True)
valid_data = df_sorted.dropna(subset=['target_pm25_lead24h', 'target_pm10_lead24h', 'PM25', 'PM10']).copy()

n = len(valid_data)
train_df = valid_data.iloc[:int(n*0.50)]
val_df = valid_data.iloc[int(n*0.50):int(n*0.75)]
test_df = valid_data.iloc[int(n*0.75):]

print(f"Data samples: Train={len(train_df)}, Val={len(val_df)}, Test={len(test_df)}")

# Train PM2.5 24h model
hgb_pm25 = HistGradientBoostingRegressor(
    max_iter=350,
    learning_rate=0.04,
    max_depth=10,
    min_samples_leaf=20,
    l2_regularization=1.5,
    random_state=42
)
hgb_pm25.fit(train_df[features_cand], train_df['target_pm25_lead24h'])

test_pred_pm25 = np.maximum(0.0, hgb_pm25.predict(test_df[features_cand]))
test_actual_pm25 = test_df['target_pm25_lead24h'].values
test_persist_pm25 = test_df['PM25'].values

mae_hgb_25 = mean_absolute_error(test_actual_pm25, test_pred_pm25)
rmse_hgb_25 = np.sqrt(mean_squared_error(test_actual_pm25, test_pred_pm25))
r2_hgb_25 = r2_score(test_actual_pm25, test_pred_pm25)

mae_per_25 = mean_absolute_error(test_actual_pm25, test_persist_pm25)
rmse_per_25 = np.sqrt(mean_squared_error(test_actual_pm25, test_persist_pm25))
r2_per_25 = r2_score(test_actual_pm25, test_persist_pm25)

print("\n--- PM2.5 24-HOUR FORECAST TEST RESULTS ---")
print(f"Persistence Baseline:       MAE={mae_per_25:.2f}, RMSE={rmse_per_25:.2f}, R2={r2_per_25:.4f}")
print(f"HistGradientBoosting 24h:   MAE={mae_hgb_25:.2f}, RMSE={rmse_hgb_25:.2f}, R2={r2_hgb_25:.4f}")

# Train PM10 24h model
hgb_pm10 = HistGradientBoostingRegressor(
    max_iter=350,
    learning_rate=0.04,
    max_depth=10,
    min_samples_leaf=20,
    l2_regularization=1.5,
    random_state=42
)
hgb_pm10.fit(train_df[features_cand], train_df['target_pm10_lead24h'])

test_pred_pm10 = np.maximum(0.0, hgb_pm10.predict(test_df[features_cand]))
test_actual_pm10 = test_df['target_pm10_lead24h'].values
test_persist_pm10 = test_df['PM10'].values

mae_hgb_10 = mean_absolute_error(test_actual_pm10, test_pred_pm10)
rmse_hgb_10 = np.sqrt(mean_squared_error(test_actual_pm10, test_pred_pm10))
r2_hgb_10 = r2_score(test_actual_pm10, test_pred_pm10)

mae_per_10 = mean_absolute_error(test_actual_pm10, test_persist_pm10)
rmse_per_10 = np.sqrt(mean_squared_error(test_actual_pm10, test_persist_pm10))
r2_per_10 = r2_score(test_actual_pm10, test_persist_pm10)

print("\n--- PM10 24-HOUR FORECAST TEST RESULTS ---")
print(f"Persistence Baseline:       MAE={mae_per_10:.2f}, RMSE={rmse_per_10:.2f}, R2={r2_per_10:.4f}")
print(f"HistGradientBoosting 24h:   MAE={mae_hgb_10:.2f}, RMSE={rmse_hgb_10:.2f}, R2={r2_hgb_10:.4f}")

# AQI Category Accuracy
correct_model = 0
correct_base = 0
n_eval = len(test_df)

for i in range(n_eval):
    act_p25 = float(test_actual_pm25[i])
    act_p10 = float(test_actual_pm10[i])
    act_i25 = calculate_sub_index('PM2.5', act_p25) or 0
    act_i10 = calculate_sub_index('PM10', act_p10) or 0
    act_cat = get_aqi_category(max(act_i25, act_i10))
    
    pred_p25 = float(test_pred_pm25[i])
    pred_p10 = float(test_pred_pm10[i])
    pred_i25 = calculate_sub_index('PM2.5', pred_p25) or 0
    pred_i10 = calculate_sub_index('PM10', pred_p10) or 0
    pred_cat = get_aqi_category(max(pred_i25, pred_i10))
    
    per_p25 = float(test_persist_pm25[i])
    per_p10 = float(test_persist_pm10[i])
    per_i25 = calculate_sub_index('PM2.5', per_p25) or 0
    per_i10 = calculate_sub_index('PM10', per_p10) or 0
    per_cat = get_aqi_category(max(per_i25, per_i10))
    
    if pred_cat == act_cat:
        correct_model += 1
    if per_cat == act_cat:
        correct_base += 1

print("\n--- 24-HOUR AQI CATEGORY ACCURACY ---")
print(f"Total Test Samples: {n_eval}")
print(f"Model 24h AQI Category Accuracy:       {correct_model / n_eval * 100:.2f}% ({correct_model}/{n_eval})")
print(f"Persistence 24h AQI Category Accuracy: {correct_base / n_eval * 100:.2f}% ({correct_base}/{n_eval})")

# Save dedicated 24h model files
os.makedirs("models", exist_ok=True)
joblib.dump(hgb_pm25, "models/pm25_lead24h_hgb.joblib")
joblib.dump(hgb_pm10, "models/pm10_lead24h_hgb.joblib")
with open("models/feature_names_24h.json", "w") as f:
    json.dump(features_cand, f, indent=2)

metrics_24h = {
    "pm25_24h": {
        "model": "HistGradientBoostingRegressor",
        "mae": round(mae_hgb_25, 2),
        "rmse": round(rmse_hgb_25, 2),
        "r2": round(r2_hgb_25, 4),
        "persistence_mae": round(mae_per_25, 2),
        "persistence_rmse": round(rmse_per_25, 2),
        "persistence_r2": round(r2_per_25, 4)
    },
    "pm10_24h": {
        "model": "HistGradientBoostingRegressor",
        "mae": round(mae_hgb_10, 2),
        "rmse": round(rmse_hgb_10, 2),
        "r2": round(r2_hgb_10, 4),
        "persistence_mae": round(mae_per_10, 2),
        "persistence_rmse": round(rmse_per_10, 2),
        "persistence_r2": round(r2_per_10, 4)
    },
    "category_accuracy": {
        "model_accuracy": round(correct_model / n_eval * 100, 2),
        "persistence_accuracy": round(correct_base / n_eval * 100, 2),
        "total_test_samples": n_eval
    },
    "features": features_cand,
    "training_samples": len(train_df),
    "validation_samples": len(val_df),
    "test_samples": len(test_df)
}

with open("models/evaluation_24h_summary.json", "w") as f:
    json.dump(metrics_24h, f, indent=2)

print("\nSuccessfully saved models/pm25_lead24h_hgb.joblib, models/pm10_lead24h_hgb.joblib, and evaluation_24h_summary.json")
