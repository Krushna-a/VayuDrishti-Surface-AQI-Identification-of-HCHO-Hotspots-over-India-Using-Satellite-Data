import duckdb
import pandas as pd
import numpy as np

con = duckdb.connect()

# Check target_pm25_lead24h and target_pm10_lead24h availability
query = """
    SELECT 
        station_id,
        timestamp_ist,
        PM25,
        PM10,
        target_pm25_lead24h
    FROM 'data/processed/station_hourly_feature_store.parquet'
    ORDER BY station_id, timestamp_ist
"""
df = con.query(query).to_df()
print(f"Total rows: {len(df)}")
print(f"PM25 non-null: {df['PM25'].notna().sum()}")
print(f"target_pm25_lead24h non-null: {df['target_pm25_lead24h'].notna().sum()}")

# Compute target_pm10_lead24h by shifting PM10 by -24 per station
df['target_pm10_lead24h'] = df.groupby('station_id')['PM10'].shift(-24)
print(f"target_pm10_lead24h non-null: {df['target_pm10_lead24h'].notna().sum()}")

# Check sample alignment
sample = df[df['station_id'] == 'site_1406'].iloc[0:26]
print("\nSample station verification:")
print(sample[['timestamp_ist', 'PM25', 'target_pm25_lead24h', 'PM10', 'target_pm10_lead24h']].head(5))
print("Row 0 target_pm25_lead24h vs Row 24 PM25:")
print(f"Row 0 target_pm25_lead24h: {sample['target_pm25_lead24h'].iloc[0]}")
print(f"Row 24 PM25: {sample['PM25'].iloc[24]}")
print(f"Row 0 target_pm10_lead24h: {sample['target_pm10_lead24h'].iloc[0]}")
print(f"Row 24 PM10: {sample['PM10'].iloc[24]}")
