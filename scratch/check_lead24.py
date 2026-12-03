import duckdb
con = duckdb.connect()

df = con.query("""
    SELECT 
        station_id,
        timestamp_ist,
        PM25,
        target_pm25_lead1h,
        target_pm25_lead24h,
        PM10
    FROM 'data/processed/station_hourly_feature_store.parquet'
    WHERE station_id = 'site_1406'
    ORDER BY timestamp_ist
    LIMIT 30
""").to_df()
print(df.head(15))
