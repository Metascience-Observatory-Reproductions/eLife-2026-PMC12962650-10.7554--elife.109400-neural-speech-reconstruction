"""Scan every column of every sheet of Source data 1 for 6-row windows that are an affine map of 6 consecutive
draws of MATLAB's randn after rng(42) (first 20,000 draws).  Needs openpyxl and ../sources/elife-109400-data1.xlsx.
Run: python screen/scan_seed42.py  (output saved in scan_seed42_output.txt)"""
import sys
from pathlib import Path

import numpy as np
import openpyxl
from openpyxl.utils import get_column_letter as L

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import replay  # noqa: E402

N, K = 20000, 6
z = replay.matlab_randn(N, 42)
Z = np.stack([z[i:N - K + i] for i in range(K)], 1)
Zd = Z[:, 1:] - Z[:, :1]
wb = openpyxl.load_workbook(HERE.parent / "sources" / "elife-109400-data1.xlsx", data_only=True)
for ws in wb:
    hits = {}
    for c in range(1, ws.max_column + 1):
        col = [ws.cell(r, c).value for r in range(1, ws.max_row + 1)]
        for r0 in range(0, len(col) - K + 1):
            w = col[r0:r0 + K]
            if not all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in w):
                continue
            v = np.array(w, float)
            vd = v[1:] - v[0]
            if np.abs(vd).max() < 1e-12:
                continue
            with np.errstate(all="ignore"):
                bb = vd[None, :] / Zd
            sp = np.nanmax(bb, 1) - np.nanmin(bb, 1)
            for s in np.where(sp < 1e-5 * np.abs(bb[:, 0]) + 1e-8)[0]:
                hits.setdefault(c, []).append((r0 + 1, int(s)))
    n = sum(len(v) for v in hits.values())
    rows = sorted({r for v in hits.values() for r, _ in v})
    print(f"{ws.title}: {n} matching windows" + (f" in columns {sorted(L(c) for c in hits)}, first rows {rows[:1]}..{rows[-1:]}" if n else ""))
