
import app

connection = app.get_database_connection()

try:
    cursor = connection.cursor()

    print("CUSTOMER PAYMENT REPORT")
    print("=" * 40)

    rows = cursor.execute("""
        SELECT
            o.id,
            o.customer_name,
            i.total_amount,
            COALESCE(SUM(p.amount), 0) AS payment_received
        FROM sales_orders o
        JOIN invoices i ON i.order_id = o.id
        LEFT JOIN payments p ON p.order_id = o.id
        GROUP BY o.id, o.customer_name, i.total_amount
        ORDER BY o.id
    """).fetchall()

    if not rows:
        print("No invoice records found.")

    for row in rows:
        invoice_amount = row["total_amount"]
        payment_received = row["payment_received"]
        outstanding = invoice_amount - payment_received

        print(f"\nOrder ID: {row['id']}")
        print(f"Customer: {row['customer_name']}")
        print(f"Invoice Amount: Rs. {invoice_amount:.2f}")
        print(f"Payment Received: Rs. {payment_received:.2f}")
        print(f"Outstanding Balance: Rs. {outstanding:.2f}")

finally:
    connection.close()
