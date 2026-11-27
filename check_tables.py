
import app

connection = app.get_database_connection()

try:
    cursor = connection.cursor()

    for table in ["invoices"]:
        print(f"\n===== {table.upper()} =====")

        rows = cursor.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()

        for row in rows:
            print(row["name"])

finally:
    connection.close()
