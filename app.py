
import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

def get_database_connection():
    connection = sqlite3.connect("database.db")
    connection.row_factory = sqlite3.Row
    return connection

@app.route("/", methods=["GET", "POST"])
def home():
    connection = get_database_connection()

    if request.method == "POST":
        form_type = request.form["form_type"]

        # Add product
        if form_type == "product":
            name = request.form["name"]
            price = float(request.form["price"])
            stock = int(request.form["stock"])

            connection.execute(
                "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)",
                (name, price, stock)
            )

        # Add customer
        elif form_type == "customer":
            name = request.form["customer_name"]
            address = request.form["address"]

            connection.execute(
                "INSERT INTO customers (name, address) VALUES (?, ?)",
                (name, address)
            )

        # Add raw material
        elif form_type == "material":
            name = request.form["material_name"]
            quantity = float(request.form["quantity"])
            unit = request.form["unit"]

            connection.execute(
                """INSERT INTO raw_materials (name, quantity, unit)
                   VALUES (?, ?, ?)""",
                (name, quantity, unit)
            )

        connection.commit()
        connection.close()
        return redirect("/")

    products = connection.execute(
        "SELECT * FROM products"
    ).fetchall()

    customers = connection.execute(
        "SELECT * FROM customers"
    ).fetchall()

    materials = connection.execute(
        "SELECT * FROM raw_materials"
    ).fetchall()

    connection.close()

    return render_template(
        "index.html",
        products=products,
        customers=customers,
        materials=materials
    )

if __name__ == "__main__":
    app.run(debug=True)
