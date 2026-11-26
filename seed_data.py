import sqlite3
connection = sqlite3.connect("database.db")
cursor = connection.cursor()

products = [
    ("Murukku", 50, 50),
    ("Mixture", 40, 0),
    ("Chips", 30, 0)
]

for product in products:
    cursor.execute(
        "SELECT id FROM products WHERE name = ?",
        (product[0],)
    )
    
    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
            product
        )
        
customers = [
    ("Retailer A", "Tamil Nadu"),
    ("Distributor B", "Karnataka")
] 

for customer in customers:
    cursor.execute(
        "SELECT id FROM customers WHERE name = ?",
        (customer[0],)
    )       
    
    if cursor.fetchone() is None:
        cursor.execute(
            "INSERT INTO customers (name, address) VALUES (?, ?)",
            customer
        )
        
materials =[
    ("Flour", 100, "kg"),
    ("Oil", 30, "litre"),
    ("Spice Mix", 5, "kg"),
    ("pouches", 500, "pieces"),
    ("Cartons", 30, "pieces")
]        

for material in materials:
    cursor.execute(
        "SELECT id FROM raw_materials WHERE name = ?",
        (material[0],)
    )
    
    if cursor.fetchone() is None:
        cursor.execute(
            """INSERT INTO raw_materials (name, quantity, unit)
               VALUES (?, ?, ?)""",
            material
        )
        
connection.commit()
connection.close()

print("Sample business data added successfully!")