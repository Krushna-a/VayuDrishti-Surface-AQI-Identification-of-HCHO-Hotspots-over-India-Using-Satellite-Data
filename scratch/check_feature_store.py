import duckdb
con = duckdb.connect()

df_info = con.query("SELECT * FROM 'data/processed/station_hourly_feature_store.parquet' LIMIT 5").to_df()
print("Columns in station_hourly_feature_store.parquet:")
print(df_info.columns.tolist())

# Check total rows and date ranges
stats = con.query("""
    SELECT 
        COUNT(*) as total_rows,
        MIN(timestamp) as min_time,
        MAX(timestamp) as max_time,
        COUNT(DISTINCT station_id) as num_stations
    FROM 'data/processed/station_hourly_feature_store.parquet'
""").to_df()
print("\nDataset stats:")
print(stats)
