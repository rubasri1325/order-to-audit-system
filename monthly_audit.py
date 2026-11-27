
import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


def generate_monthly_audit(year, month):

    if not 1 <= month <= 12:
        raise ValueError("Month must be between 1 and 12.")

    connection = sqlite3.connect(DATABASE)
    cursor = connection.cursor()

    try:
        start_date = f"{year}-{month:02d}-01"

        if month == 12:
            end_date = f"{year + 1}-01-01"
        else:
            end_date = f"{year}-{month + 1:02d}-01"

        report = {}

        # Monthly Sales
        cursor.execute("""
            SELECT COALESCE(SUM(grand_total), 0)
            FROM invoices
            WHERE invoice_date >= ? AND invoice_date < ?
        """, (start_date, end_date))
        report["sales"] = cursor.fetchone()[0]

        # Monthly Purchases
        cursor.execute("""
            SELECT COALESCE(SUM(total_amount), 0)
            FROM purchases
            WHERE purchase_date >= ? AND purchase_date < ?
        """, (start_date, end_date))
        report["purchases"] = cursor.fetchone()[0]

        # Production Quantity
        cursor.execute("""
            SELECT COALESCE(SUM(actual_quantity), 0)
            FROM production
            WHERE production_date >= ? AND production_date < ?
        """, (start_date, end_date))
        report["production"] = cursor.fetchone()[0]

        # GST Collected
        cursor.execute("""
            SELECT COALESCE(SUM(cgst + sgst + igst), 0)
            FROM invoices
            WHERE invoice_date >= ? AND invoice_date < ?
        """, (start_date, end_date))
        report["gst"] = cursor.fetchone()[0]

        # Payments Received
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM payments
            WHERE payment_date >= ? AND payment_date < ?
        """, (start_date, end_date))
        report["payments"] = cursor.fetchone()[0]

        # Outstanding Balance
        cursor.execute("""
            SELECT COALESCE(SUM(
                i.grand_total - COALESCE(p.paid_amount, 0)
            ), 0)
            FROM invoices i
            LEFT JOIN (
                SELECT invoice_id, SUM(amount) AS paid_amount
                FROM payments
                GROUP BY invoice_id
            ) p ON i.id = p.invoice_id
            WHERE i.invoice_date >= ? AND i.invoice_date < ?
        """, (start_date, end_date))
        report["outstanding"] = cursor.fetchone()[0]

        # Undated Purchases
        cursor.execute("""
            SELECT COUNT(*)
            FROM purchases
            WHERE purchase_date IS NULL
        """)
        report["undated_purchases"] = cursor.fetchone()[0]

        # Undated Production
        cursor.execute("""
            SELECT COUNT(*)
            FROM production
            WHERE production_date IS NULL
        """)
        report["undated_production"] = cursor.fetchone()[0]

        report["year"] = year
        report["month"] = month

        return report

    finally:
        connection.close()


if __name__ == "__main__":

    try:
        year = int(input("Enter year: "))
        month = int(input("Enter month (1-12): "))

        data = generate_monthly_audit(year, month)

        print("\nMONTHLY AUDIT REPORT")
        print("=" * 40)

        for key, value in data.items():
            print(f"{key}: {value}")

    except (ValueError, sqlite3.Error) as error:
        print("Error:", error)
