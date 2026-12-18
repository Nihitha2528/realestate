from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "database" / "real_estate.db"
CSV_PATH = ROOT / "dataset" / "real_estate_cleaned.csv"

def load_database():
    df = pd.read_csv(CSV_PATH)
    with sqlite3.connect(DB_PATH) as conn:
        df.to_sql("properties", conn, if_exists="replace", index=False)
        conn.execute("CREATE INDEX IF NOT EXISTS idx_location ON properties(location)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_price ON properties(price_inr)")
    print(f"Loaded {len(df)} rows into {DB_PATH}")

if __name__ == "__main__":
    load_database()
