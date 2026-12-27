
import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "data" / "zippto.db"

if len(sys.argv) < 2:
    raise SystemExit("Provide an SQL filename.")

SQL_PATH = BASE_DIR / sys.argv[1]

connection = sqlite3.connect(DB_PATH)

try:
    sql_text = SQL_PATH.read_text(encoding="utf-8")

    # Remove SQL comments
    lines = [
        line for line in sql_text.splitlines()
        if not line.strip().startswith("--")
    ]

    sql_text = "\n".join(lines)

    statements = [
        query.strip()
        for query in sql_text.split(";")
        if query.strip()
    ]

    for number, query in enumerate(statements, 1):
        print(f"\n{'=' * 50}")
        print(f"QUERY {number}")
        print("=" * 50)

        cursor = connection.execute(query)

        if cursor.description:
            columns = [column[0] for column in cursor.description]
            print(columns)

            for row in cursor.fetchall():
                print(row)

        else:
            print("Executed successfully.")

    print("\nTotal queries executed:", len(statements))

finally:
    connection.close()
