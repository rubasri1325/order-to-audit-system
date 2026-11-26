import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

material_name = "Flour"
quantity = 60
unit_price = 45
total_amount = quantity * unit_price

cursor.execute("""
    INSERT INTO purchases
    (material_name, quantity, unit_price, total_amount)
    VALUES (?, ?, ?, ?)
""", (material_name, quantity, unit_price, total_amount))

connection.commit()
connection.close()

print("Purchase added successfully!")
print("Total amount: ₹", total_amount)