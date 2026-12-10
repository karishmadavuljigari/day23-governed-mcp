
from copy import copy

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

workbook = Workbook()
sheet = workbook.active
sheet.title = "ROI Model"

sheet.append(["Governed MCP Tool - ROI Model"])
sheet.append(["Input / Metric", "Value", "Explanation"])

rows = [
    ["Manual hours per month", 80, "Illustrative current effort"],
    ["Average hourly cost (INR)", 500, "Illustrative loaded employee cost"],
    ["Automation effort reduction", 0.60, "60% reduction in manual effort"],
    ["One-time build cost (INR)", 300000, "Initial design and implementation"],
    ["Annual run cost (INR)", 120000, "Annual hosting and maintenance"],
    ["Current annual cost (INR)", "=B3*B4*12", "Manual hours × hourly cost × 12"],
    ["Annual cost after automation (INR)", "=B8*(1-B5)+B7", "Remaining manual effort + annual run cost"],
    ["Annual net savings (INR)", "=B8-B9", "Current annual cost minus automated annual cost"],
    ["First-year total cost (INR)", "=B6+B7+B8*(1-B5)", "Build + run + remaining manual cost"],
    ["First-year net benefit (INR)", "=B8-B11", "Current annual cost minus first-year total cost"],
    ["First-year ROI", "=IFERROR(B12/(B6+B7),0)", "First-year net benefit / build and run investment"],
    ["Payback period (months)", '=IF(B8*B5>B7,B6/(B8*B5-B7)*12,"Not reached")', "Build cost / annual recurring savings × 12"],
]

for row in rows:
    sheet.append(row)

# Percentage formatting.
sheet["B5"].number_format = "0%"
sheet["B13"].number_format = "0.00%"

# Apply text wrapping without deprecated methods.
for row in sheet.iter_rows():
    for cell in row:
        alignment = copy(cell.alignment)
        alignment.wrap_text = True
        cell.alignment = alignment

# Format title.
for cell in sheet[1]:
    cell.font = Font(bold=True, size=14)

# Format column headings.
for cell in sheet[3]:
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="1F4E78")

# Set column widths.
sheet.column_dimensions["A"].width = 38
sheet.column_dimensions["B"].width = 22
sheet.column_dimensions["C"].width = 48

sheet.freeze_panes = "A4"

workbook.save("day23_roi_model.xlsx")

print("ROI spreadsheet created: day23_roi_model.xlsx")
