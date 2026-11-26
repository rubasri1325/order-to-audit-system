import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

orders = [
    ("Salesman B", "Distributor B", "Murukku", 120)
]

cursor.executemany("""
        INSERT INTO orders
        (salesman_name, customer_name, product_name, quantity)
        VALUES (?, ?, ?, ?)
    """, orders)

connection.commit()
connection.close()

print("Both sales orders added successfully!")