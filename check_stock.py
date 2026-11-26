
import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

stock = cursor.execute("""
    SELECT stock FROM products
    WHERE name = 'Murukku'
""").fetchone()[0]

distributor_order = cursor.execute("""
    SELECT SUM(quantity)
    FROM orders
    WHERE customer_name = 'Distributor B'
    AND status = 'Pending'
""").fetchone()[0] or 0

shortage = max(0, distributor_order - stock)

print("STOCK AVAILABILITY REPORT")
print("-------------------------")
print("Current Finished Stock:", stock)
print("Distributor B Order:", distributor_order)
print("Shortage:", shortage)

connection.close()
