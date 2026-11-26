import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

customer = "Retailer A"
quantity = 150

order = cursor.execute("""
    SELECT quantity FROM orders
    WHERE customer_name = ?
    AND status = 'Approved'
""", (customer,)).fetchone()

if order and order[0] == quantity:

    stock = cursor.execute("""
        SELECT stock FROM products
        WHERE name = 'Murukku'
    """).fetchone()[0]

    if stock >= quantity:
        cursor.execute("""
            UPDATE products
            SET stock = stock - ?
            WHERE name = 'Murukku'
        """, (quantity,))

        cursor.execute("""
            UPDATE orders
            SET status = 'Dispatched'
            WHERE customer_name = ?
        """, (customer,))

        connection.commit()
        print("Order dispatched successfully!")
        print("Dispatched quantity:", quantity)
        print("Remaining stock:", stock - quantity)

    else:
        print("Insufficient stock!")

else:
    print("Approved order not found!")

connection.close()