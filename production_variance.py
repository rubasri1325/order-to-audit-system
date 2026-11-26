import sqlite3

connection = sqlite3.connect("database.db")
cursor = connection.cursor()

planned = 200
actual = 188

difference = actual - planned
variance_percentage = (difference / planned) * 100

print("PRODUCTION VARIANCE REPORT")
print("--------------------------")
print("Product: Murukku")
print("planned Quantity:", planned)
print("Actual Quantity:", actual)
print("Difference:", difference)
print("Yield Variance:", variance_percentage, "%")

connection.close()