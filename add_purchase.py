
import sqlite3
from datetime import datetime

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

material_name = "Flour"
quantity = 60
unit_price = 45
total_amount = quantity * unit_price

purchase_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

cursor.execute("""
    INSERT INTO purchases
    (material_name, quantity, unit_price, total_amount, purchase_date)
    VALUES (?, ?, ?, ?, ?)
""", (
    material_name,
    quantity,
    unit_price,
    total_amount,
    purchase_date
))

connection.commit()
connection.close()

print("Purchase added successfully!")
print("Purchase Date:", purchase_date)
print("Total amount: ₹", total_amount)
