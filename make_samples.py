"""Creates FICTITIOUS invoice PDFs for the demo. No real company or client data."""
from pathlib import Path
from reportlab.lib.pagesizes import A5
from reportlab.pdfgen import canvas

OUT = Path(__file__).parent / "samples"

# number, supplier, date (YYYY-MM-DD), tax amount, total amount
INVOICES = [
    ("1001", "Northwind Paper Ltd", "2021-02-11", 412.50, 4537.50),
    ("1002", "Blue Ink Supplies", "2021-03-04", 96.20, 1058.20),
    ("1003", "Northwind Paper Ltd", "2021-05-19", 388.00, 4268.00),
    ("1004", "Contoso Packaging", "2021-07-02", 150.75, 1658.25),
    ("1005", "FastHaul Freight", "2021-07-09", 41.10, 452.10),
    ("1006", "Blue Ink Supplies", "2022-01-15", 118.40, 1302.40),
    ("1007", "Contoso Packaging", "2022-04-27", 201.30, 2214.30),
    ("1008", "Northwind Paper Ltd", "2022-09-30", 455.90, 5014.90),
    ("1009", "Old Mill Chemicals", "2019-11-12", 88.00, 968.00),
    ("1010", "Blue Ink Supplies", "2023-02-08", 130.00, 1430.00),
]
DUPLICATE = ("1003", "Northwind Paper Ltd", "2021-05-19", 388.00, 4268.00)


def draw(path, number, supplier, date, tax, total):
    c = canvas.Canvas(str(path), pagesize=A5)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, 540, "FICTITIOUS INVOICE - DEMO ONLY")
    c.setFont("Helvetica", 11)
    for i, line in enumerate([
        f"Invoice number: {number}", f"Supplier: {supplier}", f"Issue date: {date}",
        f"Tax amount: {tax:.2f}", f"Total amount: {total:.2f}",
    ]):
        c.drawString(40, 500 - i * 22, line)
    c.save()


def main():
    OUT.mkdir(exist_ok=True)
    for old in OUT.glob("*.pdf"):
        old.unlink()
    for i, inv in enumerate(INVOICES, 1):
        draw(OUT / f"scan_{i:03d}.pdf", *inv)
    draw(OUT / "scan_011.pdf", *DUPLICATE)  # same invoice scanned twice
    c = canvas.Canvas(str(OUT / "scan_012.pdf"), pagesize=A5)  # unreadable scan: no text layer
    c.rect(40, 300, 340, 220, fill=1)
    c.save()
    print("samples:", len(list(OUT.glob("*.pdf"))))


if __name__ == "__main__":
    main()
