import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

updates = [
    (40, "Flour"),
    (10.5, "Oil"),
    (1.2, "Spice Mix"),
    (194, "pouches"),
    (9, "Cartons")
]

for quantity, material in updates:
    cursor.execute("""
        UPDATE raw_materials
        SET quantity = quantity - ?
        WHERE LOWER(name) = LOWER(?)
    """, (quantity, material))

connection.commit()
connection.close()

print("Production stock updated successfully!")