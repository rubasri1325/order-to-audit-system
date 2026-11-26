import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

customer = "Retailer A"

order = cursor.execute("""
    SELECT quantity
    FROM orders
    WHERE customer_name = ?
    AND status = 'Approved'
""", (customer,)).fetchone()

if order:
    quantity = order[0]
    price = 50

    taxable_amount = quantity * price
    cgst = taxable_amount * 0.025
    sgst = taxable_amount * 0.025
    total = taxable_amount + cgst + sgst

    print("GST TAX INVOICE")
    print("------------------------")
    print("Customer:", customer)
    print("Product: Murukku")
    print("Quantity:", quantity)
    print("Price per packet: Rs.", price)
    print("Taxable Amount: Rs.", taxable_amount)
    print("CGST (2.5%): Rs.", cgst)
    print("SGST (2.5%): Rs.", sgst)
    print("Total Invoice: Rs.", total)

else:
    print("No approved order found.")

connection.close()