
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

try:
    rows = cursor.execute("""
        SELECT product_name, planned_quantity, actual_quantity
        FROM production
        ORDER BY id DESC
    """).fetchall()

    print("PRODUCTION VARIANCE REPORT")
    print("=" * 40)

    if not rows:
        print("No production records found.")

    for product, planned, actual in rows:
        difference = actual - planned

        if planned == 0:
            variance_percentage = 0
            print(f"\nProduct: {product}")
            print("Variance percentage: Not applicable")
        else:
            variance_percentage = (difference / planned) * 100
            print(f"\nProduct: {product}")
            print(f"Planned Quantity: {planned}")
            print(f"Actual Quantity: {actual}")
            print(f"Difference: {difference}")
            print(f"Yield Variance: {variance_percentage:.2f}%")

finally:
    connection.close()
