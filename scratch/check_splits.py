import duckdb
import pandas as pd

con = duckdb.connect()
df = con.query("""
    SELECT timestamp_ist, PM25, target_pm25_lead1h
    FROM 'data/processed/station_hourly_feature_store.parquet'
    WHERE target_pm25_lead1h IS NOT NULL
    ORDER BY timestamp_ist
""").to_df()

n = len(df)
print(f"Total valid target_pm25_lead1h rows: {n}")
# Let's inspect the dates at index 84137, 84137+45649
idx_train_end = 84137
idx_val_end = 84137 + 45649
print(f"Train end timestamp: {df['timestamp_ist'].iloc[idx_train_end-1]}")
print(f"Val start timestamp: {df['timestamp_ist'].iloc[idx_train_end]}")
print(f"Val end timestamp: {df['timestamp_ist'].iloc[idx_val_end-1]}")
print(f"Test start timestamp: {df['timestamp_ist'].iloc[idx_val_end]}")
print(f"Test end timestamp: {df['timestamp_ist'].iloc[-1]}")
print(f"Remaining test samples: {n - idx_val_end}")
