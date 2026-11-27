
import sqlite3
from datetime import datetime
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")

connection = sqlite3.connect(DATABASE)
cursor = connection.cursor()

try:
    product_name = "Murukku"
    planned_quantity = 200
    actual_quantity = 188

    materials = [
        ("Flour", 40),
        ("Oil", 10.5),
        ("Spice Mix", 1.2),
        ("pouches", 194),
        ("Cartons", 9)
    ]

    # Check all materials before deducting
    for name, quantity in materials:
        row = cursor.execute(
            """SELECT quantity FROM raw_materials
               WHERE LOWER(name) = LOWER(?)""",
            (name,)
        ).fetchone()

        if row is None or row[0] < quantity:
            raise ValueError(f"Insufficient stock: {name}")

    # Record production
    production_date = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    cursor.execute("""
        INSERT INTO production
        (product_name, planned_quantity, actual_quantity,
         flour_used, oil_used, spice_used, pouches_used,
         cartons_used, production_date)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        product_name, planned_quantity, actual_quantity,
        40, 10.5, 1.2, 194, 9, production_date
    ))

    # Deduct raw materials
    for name, quantity in materials:
        cursor.execute("""
            UPDATE raw_materials
            SET quantity = quantity - ?
            WHERE LOWER(name) = LOWER(?)
        """, (quantity, name))

    connection.commit()
    print("Production recorded and stock updated successfully!")

except Exception as error:
    connection.rollback()
    print("Production failed:", error)

finally:
    connection.close()
