import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

cursor.execute("""
        UPDATE products
        SET stock = stock + 188
        WHERE name = 'Murukku'
""")

connection.commit()
connection.close()

print("Finished goods stock updated successfully!")