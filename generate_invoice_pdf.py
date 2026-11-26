
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

file_name = "GST_Invoice_Retailer_A.pdf"

document = SimpleDocTemplate(file_name, pagesize=A4)
styles = getSampleStyleSheet()

content = []

content.append(Paragraph("GST TAX INVOICE", styles["Title"]))
content.append(Spacer(1, 20))

content.append(Paragraph("Customer: Retailer A", styles["Normal"]))
content.append(Paragraph("State: Tamil Nadu", styles["Normal"]))
content.append(Paragraph("Product: Murukku", styles["Normal"]))
content.append(Spacer(1, 20))

data = [
    ["Description", "Amount (Rs.)"],
    ["Quantity (150 x Rs. 50)", "7500.00"],
    ["Taxable Amount", "7500.00"],
    ["CGST (2.5%)", "187.50"],
    ["SGST (2.5%)", "187.50"],
    ["Total Invoice", "7875.00"]
]

table = Table(data, colWidths=[280, 150])

table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.navy),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("GRID", (0, 0), (-1, -1), 1, colors.black),
    ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
    ("PADDING", (0, 0), (-1, -1), 10),
]))

content.append(table)
content.append(Spacer(1, 20))
content.append(Paragraph("Thank you for your business!", styles["Normal"]))

document.build(content)

print("GST Invoice PDF generated successfully!")
print("File:", file_name)
