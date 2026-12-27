
import sqlite3
from pathlib import Path

DB_PATH = Path("data/zippto.db")

connection = sqlite3.connect(DB_PATH)

# Check total records
count = connection.execute(
    "SELECT COUNT(*) FROM delivered_orders"
).fetchone()[0]

print("Total records:", count)

# Check table columns
columns = connection.execute(
    "PRAGMA table_info(delivered_orders)"
).fetchall()

print("\nAvailable columns:")

for column in columns:
    print(column[1])

# Check city distribution
print("\nCity distribution:")

cities = connection.execute("""
    SELECT city, COUNT(*)
    FROM delivered_orders
    GROUP BY city
    ORDER BY COUNT(*) DESC
""").fetchall()

for city in cities:
    print(city)

connection.close()
