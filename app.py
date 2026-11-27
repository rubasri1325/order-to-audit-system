
import sqlite3
import os
from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime

app = Flask(__name__)

# DATABASE PATH
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


def get_database_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# ADMIN ORDER APPROVAL
@app.route("/update_order_status", methods=["POST"])
def update_order_status():

    order_id = request.form.get("order_id", type=int)
    action = request.form.get("action")

    if order_id is None or action not in ["Approved", "Rejected"]:
        return "Invalid order or action.", 400

    connection = get_database_connection()

    try:
        connection.execute(
            """
            UPDATE orders
            SET status = ?
            WHERE id = ? AND status = 'Pending'
            """,
            (action, order_id)
        )

        connection.commit()

    except sqlite3.Error as error:
        connection.rollback()
        return f"Database error: {error}", 500

    finally:
        connection.close()

    return redirect(url_for("home"))


# GST INVOICE GENERATION
@app.route("/generate_invoice/<int:order_id>", methods=["POST"])
def generate_invoice(order_id):

    connection = get_database_connection()

    try:
        order = connection.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()

        if order is None:
            return "Order not found.", 404

        if order["status"] != "Approved":
            return "Only approved orders can generate invoices.", 400

        existing_invoice = connection.execute(
            "SELECT id FROM invoices WHERE order_id = ?",
            (order_id,)
        ).fetchone()

        if existing_invoice:
            return redirect(url_for("view_invoice", order_id=order_id))

        customer = connection.execute(
            "SELECT address FROM customers WHERE name = ?",
            (order["customer_name"],)
        ).fetchone()

        manufacturer_state = "Tamil Nadu"
        customer_state = customer["address"] if customer else ""

        taxable_amount = round(
            float(order["total_amount"] or 0), 2
        )

        # EXAMPLE GST RATE: 5%
        if customer_state.strip().lower() == manufacturer_state.lower():
            cgst = round(taxable_amount * 0.025, 2)
            sgst = round(taxable_amount * 0.025, 2)
            igst = 0.0
        else:
            cgst = 0.0
            sgst = 0.0
            igst = round(taxable_amount * 0.05, 2)

        grand_total = round(
            taxable_amount + cgst + sgst + igst, 2
        )

        invoice_number = f"INV-{order_id:04d}"
        invoice_date = datetime.now().strftime("%Y-%m-%d")

        connection.execute(
            """
            INSERT INTO invoices
            (
                order_id, invoice_number, invoice_date,
                taxable_amount, cgst, sgst, igst, grand_total
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order_id, invoice_number, invoice_date,
                taxable_amount, cgst, sgst, igst, grand_total
            )
        )

        connection.commit()

    except sqlite3.Error as error:
        connection.rollback()
        return f"Database error: {error}", 500

    finally:
        connection.close()

    return redirect(url_for("view_invoice", order_id=order_id))


# DISPATCH APPROVED SALES ORDER
@app.route("/dispatch_order/<int:order_id>", methods=["POST"])
def dispatch_order(order_id):

    connection = get_database_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        order = connection.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()

        if order is None:
            connection.rollback()
            return "Order not found.", 404

        if order["status"] != "Approved":
            connection.rollback()
            return "Only approved orders can be dispatched.", 400

        quantity = order["quantity"]
        product_name = order["product_name"]

        stock_update = connection.execute(
            """
            UPDATE products
            SET stock = stock - ?
            WHERE name = ? AND stock >= ?
            """,
            (quantity, product_name, quantity)
        )

        if stock_update.rowcount != 1:
            connection.rollback()
            return "Insufficient stock or product not found.", 400

        order_update = connection.execute(
            """
            UPDATE orders
            SET status = 'Dispatched'
            WHERE id = ? AND status = 'Approved'
            """,
            (order_id,)
        )

        if order_update.rowcount != 1:
            connection.rollback()
            return "Order could not be dispatched.", 400

        connection.commit()

    except sqlite3.Error as error:
        connection.rollback()
        return f"Database error: {error}", 500

    finally:
        connection.close()

    return redirect(url_for("home"))


# RECORD CUSTOMER PAYMENT
@app.route("/record_payment/<int:order_id>", methods=["POST"])
def record_payment(order_id):

    connection = get_database_connection()

    try:
        invoice = connection.execute(
            "SELECT * FROM invoices WHERE order_id = ?",
            (order_id,)
        ).fetchone()

        if invoice is None:
            return "Invoice not found.", 404

        amount = request.form.get("amount", type=float)
        payment_method = request.form.get(
            "payment_method", ""
        ).strip()

        if amount is None or amount <= 0:
            return "Enter a valid payment amount.", 400

        if not payment_method:
            return "Select a payment method.", 400

        previous_payments = connection.execute(
            """
            SELECT COALESCE(SUM(amount), 0) AS paid
            FROM payments
            WHERE invoice_id = ?
            """,
            (invoice["id"],)
        ).fetchone()

        paid_amount = previous_payments["paid"]
        outstanding = invoice["grand_total"] - paid_amount

        if outstanding <= 0 or amount > outstanding:
            return "Payment cannot exceed outstanding balance.", 400

        connection.execute(
            """
            INSERT INTO payments
            (invoice_id, payment_date, amount, payment_method)
            VALUES (?, ?, ?, ?)
            """,
            (
                invoice["id"],
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                amount,
                payment_method
            )
        )

        connection.commit()

    except sqlite3.Error as error:
        connection.rollback()
        return f"Database error: {error}", 500

    finally:
        connection.close()

    return redirect(url_for("payments"))


# VIEW GST INVOICE
@app.route("/invoice/<int:order_id>")
def view_invoice(order_id):

    connection = get_database_connection()

    try:
        invoice = connection.execute(
            "SELECT * FROM invoices WHERE order_id = ?",
            (order_id,)
        ).fetchone()

        order = connection.execute(
            "SELECT * FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()

    finally:
        connection.close()

    if invoice is None or order is None:
        return "Invoice or order not found.", 404

    return render_template(
        "invoice.html",
        invoice=invoice,
        order=order
    )


# HOME DASHBOARD
@app.route("/", methods=["GET", "POST"])
def home():

    connection = get_database_connection()

    try:
        if request.method == "POST":

            form_type = request.form.get("form_type")

            # ADD PRODUCT
            if form_type == "product":

                name = request.form["name"]
                price = float(request.form["price"])
                stock = int(request.form["stock"])

                connection.execute(
                    """
                    INSERT INTO products (name, price, stock)
                    VALUES (?, ?, ?)
                    """,
                    (name, price, stock)
                )

            # ADD CUSTOMER
            elif form_type == "customer":

                name = request.form["customer_name"]
                state = request.form["state"]

                connection.execute(
                    """
                    INSERT INTO customers (name, address)
                    VALUES (?, ?)
                    """,
                    (name, state)
                )

            # ADD RAW MATERIAL
            elif form_type == "material":

                name = request.form["material_name"]
                quantity = float(request.form["quantity"])
                unit = request.form["unit"]

                connection.execute(
                    """
                    INSERT INTO raw_materials (name, quantity, unit)
                    VALUES (?, ?, ?)
                    """,
                    (name, quantity, unit)
                )

            # CREATE SALES ORDER
            elif form_type == "order":

                salesman = request.form["salesman_name"]
                customer_id = int(request.form["customer_id"])
                product_id = int(request.form["product_id"])
                quantity = int(request.form["order_quantity"])

                customer = connection.execute(
                    "SELECT name FROM customers WHERE id = ?",
                    (customer_id,)
                ).fetchone()

                product = connection.execute(
                    "SELECT name, price FROM products WHERE id = ?",
                    (product_id,)
                ).fetchone()

                if customer is None or product is None or quantity <= 0:
                    return "Invalid customer, product or quantity.", 400

                unit_price = product["price"]
                total_amount = unit_price * quantity

                connection.execute(
                    """
                    INSERT INTO orders
                    (
                        salesman_name, customer_name, product_name,
                        quantity, status, order_date, unit_price, total_amount
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        salesman,
                        customer["name"],
                        product["name"],
                        quantity,
                        "Pending",
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        unit_price,
                        total_amount
                    )
                )

            connection.commit()
            return redirect(url_for("home"))

        # FETCH DASHBOARD DATA
        products = connection.execute(
            "SELECT * FROM products ORDER BY id"
        ).fetchall()

        customers = connection.execute(
            "SELECT * FROM customers ORDER BY id"
        ).fetchall()

        materials = connection.execute(
            "SELECT * FROM raw_materials ORDER BY id"
        ).fetchall()

        orders = connection.execute(
            "SELECT * FROM orders ORDER BY id DESC"
        ).fetchall()

    except (sqlite3.Error, ValueError, KeyError) as error:
        connection.rollback()
        return f"Error: {error}", 400

    finally:
        connection.close()

    return render_template(
        "index.html",
        products=products,
        customers=customers,
        materials=materials,
        orders=orders
    )


# PAYMENT MANAGEMENT
@app.route("/payments")
def payments():

    connection = get_database_connection()

    try:
        invoices = connection.execute("""
            SELECT
                invoices.*,
                orders.customer_name,
                orders.id AS order_id,
                COALESCE(SUM(payments.amount), 0) AS paid_amount
            FROM invoices
            JOIN orders
                ON invoices.order_id = orders.id
            LEFT JOIN payments
                ON invoices.id = payments.invoice_id
            GROUP BY invoices.id
            ORDER BY invoices.id DESC
        """).fetchall()

    finally:
        connection.close()

    invoice_list = []

    for invoice in invoices:
        invoice_data = dict(invoice)

        invoice_data["outstanding"] = (
            invoice_data["grand_total"] -
            invoice_data["paid_amount"]
        )

        invoice_list.append(invoice_data)

    return render_template(
        "payments.html",
        invoices=invoice_list
    )


# VIEW PAYMENT HISTORY
@app.route("/payment_history")
def payment_history():

    connection = get_database_connection()

    try:
        payment_records = connection.execute("""
            SELECT
                payments.payment_date,
                payments.amount,
                payments.payment_method,
                invoices.invoice_number,
                orders.customer_name
            FROM payments
            JOIN invoices
                ON payments.invoice_id = invoices.id
            JOIN orders
                ON invoices.order_id = orders.id
            ORDER BY payments.id DESC
        """).fetchall()

    finally:
        connection.close()

    return render_template(
        "payment_history.html",
        payments=payment_records
    )


# MONTHLY AUDIT REPORT
@app.route("/monthly_audit", methods=["GET", "POST"])
def monthly_audit_page():

    from monthly_audit import generate_monthly_audit

    report = None

    if request.method == "POST":

        year = request.form.get("year", type=int)
        month = request.form.get("month", type=int)

        if year is None or month is None or not (1 <= month <= 12):
            return "Please enter a valid year and month.", 400

        report = generate_monthly_audit(year, month)

    return render_template(
        "monthly_audit.html",
        report=report
    )


# PURCHASE MANAGEMENT
@app.route("/purchases", methods=["GET", "POST"])
def purchase_management():

    connection = get_database_connection()

    try:
        cursor = connection.cursor()

        if request.method == "POST":

            material_name = request.form.get(
                "material_name", ""
            ).strip()

            quantity = request.form.get("quantity", type=float)
            unit_price = request.form.get("unit_price", type=float)

            if not material_name or quantity is None or unit_price is None:
                return "Please enter all purchase details.", 400

            if quantity <= 0 or unit_price < 0:
                return "Enter a positive quantity and valid price.", 400

            material = cursor.execute(
                "SELECT id FROM raw_materials WHERE name = ?",
                (material_name,)
            ).fetchone()

            if material is None:
                return "Selected raw material was not found.", 400

            total_amount = round(quantity * unit_price, 2)

            purchase_date = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            cursor.execute("""
                INSERT INTO purchases
                (material_name, quantity, unit_price,
                 total_amount, purchase_date)
                VALUES (?, ?, ?, ?, ?)
            """, (
                material_name,
                quantity,
                unit_price,
                total_amount,
                purchase_date
            ))

            cursor.execute("""
                UPDATE raw_materials
                SET quantity = quantity + ?
                WHERE name = ?
            """, (quantity, material_name))

            connection.commit()

            return redirect(url_for("purchase_management"))

        materials = cursor.execute(
            "SELECT * FROM raw_materials ORDER BY id"
        ).fetchall()

        purchases = cursor.execute("""
            SELECT * FROM purchases
            ORDER BY id DESC
        """).fetchall()

        return render_template(
            "purchases.html",
            materials=materials,
            purchases=purchases
        )

    except sqlite3.Error as error:
        connection.rollback()
        return f"Database error: {error}", 500

    finally:
        connection.close()


if __name__ == "__main__":
    app.run(debug=True)
