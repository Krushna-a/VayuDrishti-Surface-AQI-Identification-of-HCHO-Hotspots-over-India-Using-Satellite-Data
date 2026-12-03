import duckdb
con = duckdb.connect()
for city in ['Delhi', 'Mumbai', 'Bengaluru', 'Lucknow']:
    res = con.query(f"SELECT station_id, station_name, city, state, latitude, longitude FROM 'data/raw/cpcb/station_metadata.parquet' WHERE city = '{city}' LIMIT 5").to_df()
    print(f"\n--- {city} stations in metadata ---")
    print(res)
