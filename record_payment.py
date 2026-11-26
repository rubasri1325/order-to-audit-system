import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

invoice_amount = 7875
payment_received = 4000

outstanding = invoice_amount - payment_received

print("CUSTOMER PAYMENT REPORT")
print("-------------------------")
print("Customer: Retailer A")
print("Invoice Amount: Rs.", invoice_amount)
print("Payment Received: Rs.", payment_received)
print("Outstanding Balance: Rs.", outstanding)

connection.close()