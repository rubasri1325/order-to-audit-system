
import sqlite3

def create_database():
    connection = sqlite3.connect("database.db")
    cursor = connection.cursor()

    # PRODUCT TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL
        )
    """)

    # CUSTOMER TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            address TEXT
        )
    """)

    # RAW MATERIAL TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS raw_materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT NOT NULL
        )
    """)

    # PURCHASE TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS purchases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            material_name TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit_price REAL NOT NULL,
            total_amount REAL NOT NULL
        )
    """)

    # BILL OF MATERIALS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bom (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            material_name TEXT NOT NULL,
            required_quantity REAL NOT NULL,
            unit TEXT NOT NULL
        )
    """)

    # PRODUCTION TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS production (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_name TEXT NOT NULL,
            planned_quantity INTEGER NOT NULL,
            actual_quantity INTEGER NOT NULL,
            flour_used REAL,
            oil_used REAL,
            spice_used REAL,
            pouches_used INTEGER,
            cartons_used INTEGER
        )
    """)

    # SALES ORDERS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            salesman_name TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            status TEXT DEFAULT 'Pending',
            order_date TEXT,
            unit_price REAL,
            total_amount REAL
        )
    """)

    # CHECK EXISTING ORDER COLUMNS
    existing_columns = [
        column[1]
        for column in cursor.execute(
            "PRAGMA table_info(orders)"
        ).fetchall()
    ]

    if "order_date" not in existing_columns:
        cursor.execute(
            "ALTER TABLE orders ADD COLUMN order_date TEXT"
        )

    if "unit_price" not in existing_columns:
        cursor.execute(
            "ALTER TABLE orders ADD COLUMN unit_price REAL"
        )

    if "total_amount" not in existing_columns:
        cursor.execute(
            "ALTER TABLE orders ADD COLUMN total_amount REAL"
        )

    # GST INVOICES TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL UNIQUE,
            invoice_number TEXT NOT NULL UNIQUE,
            invoice_date TEXT NOT NULL,
            taxable_amount REAL NOT NULL,
            cgst REAL NOT NULL,
            sgst REAL NOT NULL,
            igst REAL NOT NULL,
            grand_total REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id)
        )
    """)

    # PAYMENTS TABLE
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_id INTEGER NOT NULL,
            payment_date TEXT NOT NULL,
            amount REAL NOT NULL,
            payment_method TEXT,
            FOREIGN KEY (invoice_id) REFERENCES invoices(id)
        )
    """)

    # ADD PURCHASE DATE COLUMN
    purchase_columns = [
        column[1]
        for column in cursor.execute(
            "PRAGMA table_info(purchases)"
        ).fetchall()
    ]

    if "purchase_date" not in purchase_columns:
        cursor.execute(
            "ALTER TABLE purchases ADD COLUMN purchase_date TEXT"
        )

    # ADD PRODUCTION DATE COLUMN
    production_columns = [
        column[1]
        for column in cursor.execute(
            "PRAGMA table_info(production)"
        ).fetchall()
    ]

    if "production_date" not in production_columns:
        cursor.execute(
            "ALTER TABLE production ADD COLUMN production_date TEXT"
        )

    connection.commit()
    connection.close()

    print("Database created successfully!")


if __name__ == "__main__":
    create_database()
