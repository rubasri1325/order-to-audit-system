import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

cursor.execute("DELETE FROM bom")

bom_data = [
    ("Murukku", "Flour", 40, "kg"),
    ("Murukku", "Oil", 10, "litre"),
    ("Murukku", "Spice Mix", 1.2, "kg"),
    ("Murukku", "Pouches", 200, "pieces"),
    ("Murukku", "Cartons", 10, "pieces")
]

cursor.executemany("""
    INSERT INTO bom
    (product_name, material_name, required_quantity, unit)
    VALUES (?, ?, ?, ?)
""", bom_data)

connection.commit()
connection.close()

print("BOM updated successfully!")