"""Transcribe the sheets used here from the paper's Source data 1 (sources/elife-109400-data1.xlsx;
needs openpyxl, which the other scripts do not).  Values are written as Python repr() of the stored
doubles, so a cell stored as 0.63970844699999996 appears as 0.639708447.

  figS4 sheet            -> eLife-2026-PMC12962650-10.7554--elife.109400-neural-speech-reconstruction.csv
  fig2,3,S3 'ours' cols  -> source_data_fig2-3-S3_ours.csv   (used by checks.py only)
"""
import csv
from pathlib import Path

import openpyxl
from openpyxl.utils import get_column_letter

HERE = Path(__file__).resolve().parent
NAME = HERE.name
wb = openpyxl.load_workbook(HERE / "sources" / "elife-109400-data1.xlsx", data_only=True)

# ---- figS4: three stacked blocks (melspec r2, WER, PER), 60 rows each, 27 columns (9 participants x 3 conditions)
ws = wb["figS4"]
hdr = []
for c in range(1, 28):
    cond = "25%training data" if c <= 9 else ("50%training data" if c <= 18 else "75%training data")
    hdr.append(f"{ws.cell(3, c).value} ({cond})")
with open(HERE / f"{NAME}.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["metric", "sheet_row"] + hdr)
    for metric, first in (("melspec r2", 4), ("WER", 67), ("PER", 130)):
        assert ws.cell(first - 3, 1).value == metric, (metric, ws.cell(first - 3, 1).value)
        for r in range(first, first + 60):
            w.writerow([metric, r] + [repr(float(ws.cell(r, c).value)) for c in range(1, 28)])

# ---- fig2,3,S3: the 'ours' columns (A-I) of the four stacked blocks
ws = wb["fig2,3,S3"]
with open(HERE / "source_data_fig2-3-S3_ours.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["metric", "sheet_row"] + [ws.cell(3, c).value for c in range(1, 10)])
    for metric, first, last in (("melspec r2", 4, 63), ("MOS", 67, 306), ("WER", 310, 369), ("PER", 373, 432)):
        for r in range(first, last + 1):
            w.writerow([metric, r] + [repr(float(ws.cell(r, c).value)) for c in range(1, 10)])
print("written")
