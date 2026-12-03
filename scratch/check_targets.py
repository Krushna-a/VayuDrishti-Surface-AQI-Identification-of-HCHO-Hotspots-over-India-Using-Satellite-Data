import duckdb, glob, os
con = duckdb.connect()

stats = con.query("""
    SELECT 
        COUNT(*) as total_rows,
        COUNT(target_pm25_lead1h) as count_pm25_1h,
        COUNT(target_pm25_lead6h) as count_pm25_6h,
        COUNT(target_pm25_lead24h) as count_pm25_24h,
        COUNT(target_pm10_lead1h) as count_pm10_1h,
        MIN(timestamp_ist) as min_time,
        MAX(timestamp_ist) as max_time
    FROM 'data/processed/station_hourly_feature_store.parquet'
""").to_df()
print("Target counts:")
print(stats)

print("\nExisting models in models/:")
for m in glob.glob("models/**/*", recursive=True):
    if os.path.isfile(m):
        print(f"  {m} ({os.path.getsize(m)/1024:.1f} KB)")
