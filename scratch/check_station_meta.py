import duckdb
con = duckdb.connect()
df = con.query("SELECT * FROM 'data/raw/cpcb/station_metadata.parquet'").to_df()
print('Columns:', df.columns.tolist())
print('Shape:', df.shape)
print(df.head(5))
print('Unique states:', df['state'].unique() if 'state' in df.columns else None)
print('Number of unique cities:', df['city'].nunique() if 'city' in df.columns else None)
if 'city' in df.columns:
    print('Sample cities:', sorted(df['city'].dropna().unique())[:20])
