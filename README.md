# Invoice-to-calculation demo (fictitious data)

A small, runnable illustration of how I work with document-heavy calculations. **All invoices, suppliers and rates here are invented.** It is not the system used in any client matter.

```
python make_samples.py     # creates 12 fictitious invoice PDFs
python pipeline.py         # writes output/calculation.xlsx
```

Requires Python 3 with `pdfplumber`, `openpyxl` and `reportlab`.

## What to look at
| Behaviour | In the demo |
|---|---|
| Every figure traces to a file | "Source file" column is a link |
| Duplicates are listed, not silently dropped | one invoice scanned twice |
| Human-decided rules are explicit | time-bar cut-off and an excluded supplier |
| Unreadable files are reported, never guessed | one scan with no text layer |
| Control total | files in = accepted + duplicates + excluded + errors, or the run stops |

Expected result: 12 files, 8 accepted, 1 duplicate, 2 excluded, 1 error.

The interest factor is an illustrative simple monthly rate, not a real index. The demo reads PDFs that already have a text layer; scanned images need an OCR step first.

## Case study
[From scanned invoices to a calculation the other side agreed with in full](Case_Invoice_to_Calculation_Ricardo_Carvalho.pdf) (one page; client, case number and amounts omitted).

Ricardo Carvalho · [linkedin.com/in/ricardo-carvalho-ai](https://www.linkedin.com/in/ricardo-carvalho-ai/)
