
import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

CSV_PATH = BASE_DIR / "data" / "cleaned" / "delivered_orders.csv"
DB_PATH = BASE_DIR / "data" / "zippto.db"

print("Reading CSV:", CSV_PATH)

if not CSV_PATH.exists():
    raise FileNotFoundError(CSV_PATH)

DB_PATH.parent.mkdir(parents=True, exist_ok=True)

connection = sqlite3.connect(DB_PATH)

try:
    first_chunk = True
    total_rows = 0

    for chunk in pd.read_csv(CSV_PATH, chunksize=50000):
        chunk.to_sql(
            "delivered_orders",
            connection,
            if_exists="replace" if first_chunk else "append",
            index=False
        )

        total_rows += len(chunk)
        first_chunk = False

        print("Imported:", total_rows)

    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_order_id "
        "ON delivered_orders(order_id)"
    )

    connection.execute(
        "CREATE INDEX IF NOT EXISTS idx_city "
        "ON delivered_orders(city)"
    )

    connection.commit()

    print("\nDatabase created successfully!")
    print("Database:", DB_PATH)
    print("Total records:", total_rows)

finally:
    connection.close()
