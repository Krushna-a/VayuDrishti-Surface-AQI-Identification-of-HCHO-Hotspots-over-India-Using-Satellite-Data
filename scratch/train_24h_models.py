import duckdb
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import json, joblib, os

print("--- TRAINING DEDICATED 24-HOUR FORECASTING MODELS ---")

con = duckdb.connect()

# Query feature store
query = """
    SELECT *
    FROM 'data/processed/station_hourly_feature_store.parquet'
    ORDER BY station_id, timestamp_ist
"""
df = con.query(query).to_df()
print(f"Loaded {len(df)} rows from feature store.")

# Create target_pm10_lead24h if not present
if 'target_pm10_lead24h' not in df.columns or df['target_pm10_lead24h'].isna().all():
    df['target_pm10_lead24h'] = df.groupby('station_id')['PM10'].shift(-24)
    print("Created target_pm10_lead24h by shifting PM10 by -24.")

# Also ensure target_pm25_lead24h is present
if 'target_pm25_lead24h' not in df.columns:
    df['target_pm25_lead24h'] = df.groupby('station_id')['PM25'].shift(-24)

# Define feature columns for 24h forecast
# Features known at time t:
# - PM25, PM10 at time t
# - lag_1h, lag_2h, lag_3h, lag_6h, lag_12h, lag_24h (all measured at or before time t)
# - rolling_mean_3h, rolling_mean_6h, rolling_mean_24h (up to time t)
# - Target time cyclical features (t+24): hour, day_of_week, month, is_weekend, sin_hour, cos_hour, sin_month, cos_month
# - Target time meteorological forecast (from NWP/ERA5 at t+24): Temperature, Relative_Humidity, Wind_Speed, Rainfall, PBL_Height, ventilation_index, dew_point_approx
# - Static/Satellite: elevation_m, NDVI, population_density_2025, AOD

# In the feature store, let's see what features exist at row t vs t+24
# For a clean 24h lead model where row i represents observation at time t:
features_base = [
    'hour', 'day_of_week', 'month', 'is_weekend', 'sin_hour', 'cos_hour', 'sin_month', 'cos_month',
    'lag_1h', 'lag_2h', 'lag_3h', 'lag_6h', 'lag_12h', 'lag_24h',
    'rolling_mean_3h', 'rolling_mean_6h', 'rolling_mean_24h',
    'Temperature', 'Relative_Humidity', 'Wind_Speed', 'Rainfall', 'PBL_Height', 'ventilation_index', 'dew_point_approx',
    'AOD', 'aod_scan_count', 'aod_available', 'elevation_m', 'NDVI', 'population_density_2025',
    'meteo_available', 'environmental_feature_lag_days'
]

# Chronological split matching Phase 5/7:
# Sort by timestamp_ist
df = df.sort_values('timestamp_ist').reset_index(drop=True)

# Filter for valid PM2.5 target
valid_pm25 = df.dropna(subset=['target_pm25_lead24h', 'PM25']).copy()
n_total = len(valid_pm25)

# Split 50% train, 25% val, 25% test
n_train = int(n_total * 0.50)
n_val = int(n_total * 0.25)
train_df = valid_pm25.iloc[:n_train]
val_df = valid_pm25.iloc[n_train:n_train+n_val]
test_df = valid_pm25.iloc[n_train+n_val:]

print(f"PM2.5 24h Lead Split: Train={len(train_df)}, Val={len(val_df)}, Test={len(test_df)}")
print(f"  Train: {train_df['timestamp_ist'].min()} to {train_df['timestamp_ist'].max()}")
print(f"  Val:   {val_df['timestamp_ist'].min()} to {val_df['timestamp_ist'].max()}")
print(f"  Test:  {test_df['timestamp_ist'].min()} to {test_df['timestamp_ist'].max()}")

X_train = train_df[features_base]
y_train_pm25 = train_df['target_pm25_lead24h']

X_val = val_df[features_base]
y_val_pm25 = val_df['target_pm25_lead24h']

X_test = test_df[features_base]
y_test_pm25 = test_df['target_pm25_lead24h']

# 1. 24h Persistence baseline: predict y_{t+24} = y_t
y_test_persistence_pm25 = test_df['PM25']
mae_persist_pm25 = mean_absolute_error(y_test_pm25, y_test_persistence_pm25)
rmse_persist_pm25 = np.sqrt(mean_squared_error(y_test_pm25, y_test_persistence_pm25))
r2_persist_pm25 = r2_score(y_test_pm25, y_test_persistence_pm25)
print(f"\nPM2.5 24h Persistence Baseline -> MAE: {mae_persist_pm25:.2f}, RMSE: {rmse_persist_pm25:.2f}, R2: {r2_persist_pm25:.4f}")

# 2. Train HistGradientBoosting for 24h PM2.5
hgb_pm25_24h = HistGradientBoostingRegressor(
    max_iter=300,
    learning_rate=0.05,
    max_depth=10,
    min_samples_leaf=20,
    l2_regularization=1.0,
    random_state=42
)
hgb_pm25_24h.fit(X_train, y_train_pm25)

y_pred_val_pm25 = hgb_pm25_24h.predict(X_val)
y_pred_test_pm25 = hgb_pm25_24h.predict(X_test)
# Enforce physical non-negativity
y_pred_test_pm25 = np.maximum(0.0, y_pred_test_pm25)

mae_hgb_pm25 = mean_absolute_error(y_test_pm25, y_pred_test_pm25)
rmse_hgb_pm25 = np.sqrt(mean_squared_error(y_test_pm25, y_pred_test_pm25))
r2_hgb_pm25 = r2_score(y_test_pm25, y_pred_test_pm25)
corr_hgb_pm25 = np.corrcoef(y_test_pm25, y_pred_test_pm25)[0, 1]

print(f"PM2.5 24h HistGradientBoosting -> MAE: {mae_hgb_pm25:.2f}, RMSE: {rmse_hgb_pm25:.2f}, R2: {r2_hgb_pm25:.4f}, r: {corr_hgb_pm25:.4f}")

# 3. Train HistGradientBoosting for 24h PM10
valid_pm10 = df.dropna(subset=['target_pm10_lead24h', 'PM10']).copy()
train_df_pm10 = valid_pm10.iloc[:int(len(valid_pm10)*0.5)]
test_df_pm10 = valid_pm10.iloc[int(len(valid_pm10)*0.75):]

X_train_pm10 = train_df_pm10[features_base]
y_train_pm10 = train_df_pm10['target_pm10_lead24h']
X_test_pm10 = test_df_pm10[features_base]
y_test_pm10 = test_df_pm10['target_pm10_lead24h']

# Persistence for PM10
y_test_persist_pm10 = test_df_pm10['PM10']
mae_persist_pm10 = mean_absolute_error(y_test_pm10, y_test_persist_pm10)
rmse_persist_pm10 = np.sqrt(mean_squared_error(y_test_pm10, y_test_persist_pm10))
r2_persist_pm10 = r2_score(y_test_pm10, y_test_persist_pm10)
print(f"\nPM10 24h Persistence Baseline -> MAE: {mae_persist_pm10:.2f}, RMSE: {rmse_persist_pm10:.2f}, R2: {r2_persist_pm10:.4f}")

hgb_pm10_24h = HistGradientBoostingRegressor(
    max_iter=300,
    learning_rate=0.05,
    max_depth=10,
    min_samples_leaf=20,
    l2_regularization=1.0,
    random_state=42
)
hgb_pm10_24h.fit(X_train_pm10, y_train_pm10)
y_pred_test_pm10 = np.maximum(0.0, hgb_pm10_24h.predict(X_test_pm10))

mae_hgb_pm10 = mean_absolute_error(y_test_pm10, y_pred_test_pm10)
rmse_hgb_pm10 = np.sqrt(mean_squared_error(y_test_pm10, y_pred_test_pm10))
r2_hgb_pm10 = r2_score(y_test_pm10, y_pred_test_pm10)
corr_hgb_pm10 = np.corrcoef(y_test_pm10, y_pred_test_pm10)[0, 1]
print(f"PM10 24h HistGradientBoosting -> MAE: {mae_hgb_pm10:.2f}, RMSE: {rmse_hgb_pm10:.2f}, R2: {r2_hgb_pm10:.4f}, r: {corr_hgb_pm10:.4f}")

# Check AQI Category accuracy on test set
from src.features.aqi_calculator import calculate_sub_index, get_aqi_category

actual_aqi_cats = []
pred_aqi_cats = []
persist_aqi_cats = []

# Match indices for joint PM2.5 and PM10 test set
common_test = valid_pm25.loc[valid_pm25.index.intersection(valid_pm10.index)].iloc[int(len(valid_pm25)*0.75):].copy()
if len(common_test) > 5000:
    common_test = common_test.sample(5000, random_state=42)

p25_preds = np.maximum(0.0, hgb_pm25_24h.predict(common_test[features_base]))
p10_preds = np.maximum(0.0, hgb_pm10_24h.predict(common_test[features_base]))

correct_pred = 0
correct_persist = 0
total_samples = len(common_test)

for idx, (_, row) in enumerate(common_test.iterrows()):
    act_i25 = calculate_sub_index(row['target_pm25_lead24h'], 'PM2.5')
    act_i10 = calculate_sub_index(row['target_pm10_lead24h'], 'PM10')
    act_aqi = max(act_i25 or 0, act_i10 or 0)
    act_cat = get_aqi_category(act_aqi)
    
    pred_i25 = calculate_sub_index(p25_preds[idx], 'PM2.5')
    pred_i10 = calculate_sub_index(p10_preds[idx], 'PM10')
    pred_aqi = max(pred_i25 or 0, pred_i10 or 0)
    pred_cat = get_aqi_category(pred_aqi)
    
    per_i25 = calculate_sub_index(row['PM25'], 'PM2.5')
    per_i10 = calculate_sub_index(row['PM10'], 'PM10')
    per_aqi = max(per_i25 or 0, per_i10 or 0)
    per_cat = get_aqi_category(per_aqi)
    
    if pred_cat == act_cat:
        correct_pred += 1
    if per_cat == act_cat:
        correct_persist += 1

print(f"\n24-Hour AQI Category Accuracy (Sample of {total_samples}):")
print(f"  HistGradientBoosting 24h Category Accuracy: {correct_pred / total_samples * 100:.2f}%")
print(f"  Persistence 24h Category Accuracy:          {correct_persist / total_samples * 100:.2f}%")
print(f"  Accuracy Improvement over Baseline:         +{(correct_pred - correct_persist) / total_samples * 100:.2f}%")
