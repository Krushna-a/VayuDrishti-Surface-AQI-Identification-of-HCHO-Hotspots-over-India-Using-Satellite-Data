import os, glob, json
import duckdb

print("=== DATASET ROW COUNTS ===")
for p in sorted(glob.glob("data/**/*.parquet", recursive=True)):
    p_norm = p.replace("\\", "/")
    try:
        count = duckdb.query(f"SELECT COUNT(*) FROM '{p_norm}'").fetchone()[0]
        size_kb = os.path.getsize(p) / 1024
        print(f"{p_norm}: {count:,} rows ({size_kb:.1f} KB)")
    except Exception as e:
        print(f"{p_norm}: error {e}")

print("\n=== MODEL METRICS & JSON FILES ===")
for j in sorted(glob.glob("models/**/*.json", recursive=True) + glob.glob("experiments/**/*.json", recursive=True)):
    j_norm = j.replace("\\", "/")
    try:
        with open(j, 'r', encoding='utf-8') as f:
            data = json.load(f)
            print(f"{j_norm}:")
            if isinstance(data, dict):
                for k, v in list(data.items())[:10]:
                    print(f"  {k}: {v}")
            elif isinstance(data, list):
                print(f"  List of {len(data)} items; first: {data[0] if data else None}")
    except Exception as e:
        print(f"{j_norm}: error {e}")
