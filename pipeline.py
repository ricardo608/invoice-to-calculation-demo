"""Invoice-to-calculation demo with fictitious data.

Principles: every row links to its source file; numbers are computed by code;
nothing is guessed (missing -> error list); the run fails if files do not add up.
The human sets the rules below.
"""
import re
from datetime import date
from pathlib import Path

import pdfplumber
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = Path(__file__).parent
SAMPLES = HERE / "samples"
OUTPUT = HERE / "output"

# ---- rules decided by the person responsible (illustrative) ----
CUTOFF = date(2020, 1, 1)                       # older invoices are time-barred
EXCLUDED_SUPPLIERS = {"FastHaul Freight": "transport service, not a production input"}
MONTHLY_RATE = 0.008                            # ILLUSTRATIVE simple monthly rate, not a real index
CALC_MONTH = date(2026, 7, 1)

FIELDS = {
    "number": r"Invoice number:\s*(\S+)",
    "supplier": r"Supplier:\s*(.+)",
    "date": r"Issue date:\s*(\d{4}-\d{2}-\d{2})",
    "tax": r"Tax amount:\s*([\d.]+)",
    "total": r"Total amount:\s*([\d.]+)",
}


def extract(path):
    with pdfplumber.open(path) as pdf:
        text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    if not text.strip():
        raise ValueError("no text layer: needs OCR or manual review")
    row = {}
    for name, pattern in FIELDS.items():
        found = re.search(pattern, text)
        if not found:
            raise ValueError(f"field not found: {name}")
        row[name] = found.group(1).strip()
    row["date"] = date.fromisoformat(row["date"])
    row["tax"], row["total"] = float(row["tax"]), float(row["total"])
    row["source"] = path.name
    return row


def run():
    files = sorted(SAMPLES.glob("*.pdf"))
    accepted, duplicates, excluded, errors, seen = [], [], [], [], {}
    for path in files:
        try:
            row = extract(path)
        except ValueError as err:
            errors.append((path.name, str(err)))
            continue
        key = (row["number"], row["supplier"], row["date"], row["tax"], row["total"])
        if key in seen:
            duplicates.append((path.name, f"same invoice as {seen[key]}"))
            continue
        seen[key] = path.name
        if row["date"] < CUTOFF:
            excluded.append((path.name, "time-barred"))
        elif row["supplier"] in EXCLUDED_SUPPLIERS:
            excluded.append((path.name, EXCLUDED_SUPPLIERS[row["supplier"]]))
        else:
            months = (CALC_MONTH.year - row["date"].year) * 12 + CALC_MONTH.month - row["date"].month
            row["factor"] = 1 + months * MONTHLY_RATE
            accepted.append(row)

    total_files = len(accepted) + len(duplicates) + len(excluded) + len(errors)
    if total_files != len(files):
        raise SystemExit(f"STOP: {len(files)} files in, {total_files} accounted for")
    return files, accepted, duplicates, excluded, errors


def write(files, accepted, duplicates, excluded, errors):
    OUTPUT.mkdir(exist_ok=True)
    wb = Workbook()
    head = PatternFill("solid", fgColor="1F3864")

    def header(ws, cols, widths):
        ws.append(cols)
        for cell, width in zip(ws[1], widths):
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), head
            cell.alignment = Alignment(wrap_text=True)
            ws.column_dimensions[cell.column_letter].width = width

    ws = wb.active
    ws.title = "Calculation"
    header(ws, ["Invoice", "Supplier", "Date", "Tax", "Factor (illustrative)", "Updated tax", "Source file"],
           [10, 24, 12, 12, 20, 14, 18])
    for r in accepted:
        n = ws.max_row + 1
        ws.append([r["number"], r["supplier"], r["date"], r["tax"], round(r["factor"], 4),
                   f"=ROUND(D{n}*E{n},2)", r["source"]])
        link = ws.cell(n, 7)
        link.hyperlink, link.font = f"../samples/{r['source']}", Font(color="0563C1", underline="single")
        ws.cell(n, 3).number_format = "yyyy-mm-dd"
        for col in (4, 6):
            ws.cell(n, col).number_format = "#,##0.00"
    last = ws.max_row
    ws.append(["TOTAL", "", "", f"=SUM(D2:D{last})", "", f"=SUM(F2:F{last})"])
    for cell in ws[ws.max_row]:
        cell.font, cell.number_format = Font(bold=True), "#,##0.00"

    for title, rows in (("Duplicates", duplicates), ("Excluded", excluded), ("Errors", errors)):
        sheet = wb.create_sheet(title)
        header(sheet, ["File", "Reason"], [18, 60])
        for item in rows:
            sheet.append(list(item))

    check = wb.create_sheet("Control")
    header(check, ["Control", "Value"], [34, 14])
    for label, value in [("Files received", len(files)), ("Accepted", len(accepted)),
                         ("Duplicates", len(duplicates)), ("Excluded by rule", len(excluded)),
                         ("Errors (need a human)", len(errors))]:
        check.append([label, value])
    check.append(["Difference (must be zero)", "=B2-B3-B4-B5-B6"])
    wb.save(OUTPUT / "calculation.xlsx")


if __name__ == "__main__":
    result = run()
    write(*result)
    files, accepted, duplicates, excluded, errors = result
    tax = sum(r["tax"] for r in accepted)
    updated = sum(round(r["tax"] * round(r["factor"], 4), 2) for r in accepted)
    print(f"files={len(files)} accepted={len(accepted)} duplicates={len(duplicates)} "
          f"excluded={len(excluded)} errors={len(errors)}")
    print(f"tax={tax:.2f} updated={updated:.2f}")
    for name, reason in duplicates + excluded + errors:
        print(" -", name, "|", reason)
