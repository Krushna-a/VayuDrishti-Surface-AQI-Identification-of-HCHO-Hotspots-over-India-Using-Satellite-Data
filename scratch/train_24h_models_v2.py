import os, sys
sys.path.append(os.path.abspath("."))
os.environ["LOKY_MAX_CPU_COUNT"] = "4"

import duckdb
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from src.features.aqi_calculator import calculate_sub_index, get_aqi_category

con = duckdb.connect()

query = """
    SELECT *
    FROM 'data/processed/station_hourly_feature_store.parquet'
    ORDER BY station_id, timestamp_ist
"""
df = con.query(query).to_df()
print(f"Loaded {len(df)} rows.")

if 'target_pm10_lead24h' not in df.columns or df['target_pm10_lead24h'].isna().all():
    df['target_pm10_lead24h'] = df.groupby('station_id')['PM10'].shift(-24)

if 'target_pm25_lead24h' not in df.columns:
    df['target_pm25_lead24h'] = df.groupby('station_id')['PM25'].shift(-24)

# Feature set for 24h lead prediction:
# Target is y_{t+24}.
# Known at time t:
# - current_pm25: PM25 at time t
# - current_pm10: PM10 at time t
# - lag_1h, lag_2h, lag_3h, lag_6h, lag_12h, lag_24h (all at time t)
# - rolling_mean_3h, rolling_mean_6h, rolling_mean_24h
# - Target hour cyclical encodings: (hour + 24) % 24 = hour! (Same hour of day tomorrow!)
# - Target day of week: (day_of_week + 1) % 7
# - Tomorrow is_weekend
# - Meteorological conditions (temperature, humidity, wind speed, boundary layer height, ventilation index)
# - Delta: current PM25 - lag_24h (24h rate of change)

df['current_pm25'] = df['PM25']
df['current_pm10'] = df['PM10']
df['pm25_24h_diff'] = df['PM25'] - df['lag_24h']
df['pm10_24h_diff'] = df['PM10'] - df['lag_24h']
df['target_hour'] = df['hour'] # same hour tomorrow
df['target_dow'] = (df['day_of_week'] + 1) % 7
df['target_is_weekend'] = df['target_dow'].isin([5, 6]).astype(int)

features_24h = [
    'current_pm25', 'current_pm10', 'pm25_24h_diff',
    'hour', 'target_dow', 'month', 'target_is_weekend', 'sin_hour', 'cos_hour', 'sin_month', 'cos_month',
    'lag_1h', 'lag_2h', 'lag_3h', 'lag_6h', 'lag_12h', 'lag_24h',
    'rolling_mean_3h', 'rolling_mean_6h', 'rolling_mean_24h',
    'Temperature', 'Relative_Humidity', 'Wind_Speed', 'Rainfall', 'PBL_Height', 'ventilation_index', 'dew_point_approx',
    'AOD', 'aod_scan_count', 'aod_available', 'elevation_m', 'NDVI', 'population_density_2025'
]

df_sorted = df.sort_values('timestamp_ist').reset_index(drop=True)
valid_pm25 = df_sorted.dropna(subset=['target_pm25_lead24h', 'PM25']).copy()

n = len(valid_pm25)
train_df = valid_pm25.iloc[:int(n*0.50)]
val_df = valid_pm25.iloc[int(n*0.50):int(n*0.75)]
test_df = valid_pm25.iloc[int(n*0.75):]

print(f"Splits: Train={len(train_df)}, Val={len(val_df)}, Test={len(test_df)}")

X_train = train_df[features_24h]
y_train = train_df['target_pm25_lead24h']
X_test = test_df[features_24h]
y_test = test_df['target_pm25_lead24h']

# Persistence baseline (assuming same value as today)
persist_preds = test_df['PM25']
mae_per = mean_absolute_error(y_test, persist_preds)
rmse_per = np.sqrt(mean_squared_error(y_test, persist_preds))
r2_per = r2_score(y_test, persist_preds)
print(f"24h PM2.5 Persistence Baseline -> MAE: {mae_per:.2f}, RMSE: {rmse_per:.2f}, R2: {r2_per:.4f}")

# Train HGB Regressor with tuned regularization
hgb = HistGradientBoostingRegressor(
    max_iter=300,
    learning_rate=0.04,
    max_depth=8,
    min_samples_leaf=25,
    l2_regularization=2.0,
    random_state=42
)
hgb.fit(X_train, y_train)

preds = np.maximum(0.0, hgb.predict(X_test))
mae_hgb = mean_absolute_error(y_test, preds)
rmse_hgb = np.sqrt(mean_squared_error(y_test, preds))
r2_hgb = r2_score(y_test, preds)
corr_hgb = np.corrcoef(y_test, preds)[0, 1]
print(f"24h PM2.5 HistGradientBoosting -> MAE: {mae_hgb:.2f}, RMSE: {rmse_hgb:.2f}, R2: {r2_hgb:.4f}, r: {corr_hgb:.4f}")

# Train PM10 24h
valid_pm10 = df_sorted.dropna(subset=['target_pm10_lead24h', 'PM10']).copy()
n_10 = len(valid_pm10)
train_10 = valid_pm10.iloc[:int(n_10*0.50)]
test_10 = valid_pm10.iloc[int(n_10*0.75):]

hgb_10 = HistGradientBoostingRegressor(
    max_iter=300,
    learning_rate=0.04,
    max_depth=8,
    min_samples_leaf=25,
    l2_regularization=2.0,
    random_state=42
)
hgb_10.fit(train_10[features_24h], train_10['target_pm10_lead24h'])
preds_10 = np.maximum(0.0, hgb_10.predict(test_10[features_24h]))

mae_10_per = mean_absolute_error(test_10['target_pm10_lead24h'], test_10['PM10'])
rmse_10_per = np.sqrt(mean_squared_error(test_10['target_pm10_lead24h'], test_10['PM10']))
r2_10_per = r2_score(test_10['target_pm10_lead24h'], test_10['PM10'])

mae_10_hgb = mean_absolute_error(test_10['target_pm10_lead24h'], preds_10)
rmse_10_hgb = np.sqrt(mean_squared_error(test_10['target_pm10_lead24h'], preds_10))
r2_10_hgb = r2_score(test_10['target_pm10_lead24h'], preds_10)
corr_10_hgb = np.corrcoef(test_10['target_pm10_lead24h'], preds_10)[0, 1]

print(f"\n24h PM10 Persistence Baseline -> MAE: {mae_10_per:.2f}, RMSE: {rmse_10_per:.2f}, R2: {r2_10_per:.4f}")
print(f"24h PM10 HistGradientBoosting -> MAE: {mae_10_hgb:.2f}, RMSE: {rmse_10_hgb:.2f}, R2: {r2_10_hgb:.4f}, r: {corr_10_hgb:.4f}")

# Category accuracy
common_test = valid_pm25.loc[valid_pm25.index.intersection(valid_pm10.index)].iloc[int(len(valid_pm25)*0.75):].copy()
if len(common_test) > 5000:
    common_test = common_test.sample(5000, random_state=42)

p25_arr = np.maximum(0.0, hgb.predict(common_test[features_24h]))
p10_arr = np.maximum(0.0, hgb_10.predict(common_test[features_24h]))

correct_pred = 0
correct_persist = 0
total_samples = len(common_test)

for idx, (_, row) in enumerate(common_test.iterrows()):
    act_i25 = calculate_sub_index(row['target_pm25_lead24h'], 'PM2.5')
    act_i10 = calculate_sub_index(row['target_pm10_lead24h'], 'PM10')
    act_aqi = max(act_i25 or 0, act_i10 or 0)
    act_cat = get_aqi_category(act_aqi)
    
    pred_i25 = calculate_sub_index(p25_arr[idx], 'PM2.5')
    pred_i10 = calculate_sub_index(p10_arr[idx], 'PM10')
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
