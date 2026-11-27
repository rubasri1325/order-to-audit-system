
import app

connection = app.get_database_connection()

try:
    cursor = connection.cursor()

    # Check finished product stock
    print("CURRENT FINISHED PRODUCT STOCK:")

    products = cursor.execute("""
        SELECT name, stock
        FROM products
    """).fetchall()

    for row in products:
        print(dict(row))

    # Check raw material stock
    print("\nCURRENT RAW MATERIAL STOCK:")

    materials = cursor.execute("""
        SELECT name, quantity, unit
        FROM raw_materials
    """).fetchall()

    for row in materials:
        print(dict(row))

finally:
    connection.close()
