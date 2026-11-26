import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

cursor.execute("""
    INSERT INTO production
    (product_name, planned_quantity, actual_quantity,
     flour_used, oil_used, spice_used, pouches_used, cartons_used)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", ("Murukku", 200, 188,40, 10.5, 1.2, 194, 9))

connection.commit()
connection.close()

print("Murukku production recorded successfully!")