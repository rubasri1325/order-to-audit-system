import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

cursor.execute("""
    UPDATE orders
    SET status = 'Approved'
    WHERE customer_name = 'Retailer A'
""")

cursor.execute("""
    UPDATE orders
    SET status = 'Pending'
    WHERE customer_name = 'Distributor B'
""")

connection.commit()
connection.close()

print("Order approval process completed!")