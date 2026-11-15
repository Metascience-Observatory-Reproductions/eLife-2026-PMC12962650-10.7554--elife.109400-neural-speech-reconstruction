"""Regenerate the mel-spectrogram R^2 values of Participants 2-9, rows 4-23 of sheet `figS4` in
Source data 1 of Li, Guo, Zhang, Chang & Li, "High-fidelity neural speech reconstruction through an
efficient acoustic-linguistic dual-pathway framework", eLife 14 (2026), https://doi.org/10.7554/eLife.109400,
from MATLAB's seeded random stream.

One matrix of standard normal draws, Z = randn(20, 8) after rng(42) (Mersenne Twister, MATLAB's
ziggurat transform for randn; draws fill column by column, so Participant2 is Z(:,1) ... Participant9 is
Z(:,8)), is turned into the three training-data conditions by one affine map each:

    25%training data :  a + b*Z   with a = mean and b = sample SD (n-1) of the Participant1 column, rows 4-23
    50%training data :  0.66168    + 0.050456866411 * Z
    75%training data :  0.720865   + 0.060422453784 * Z

The same Z is used for all three conditions.  Cells are printed to 9 decimals.  24 of the 480 cells
in the 3 x 20 x 8 window hold other values (see EXPECTED_NOT_REPRODUCED); they are written to
not_reproduced.csv and are not claimed.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit outputs of
the Mersenne Twister (NumPy's legacy RandomState supplies those).  checks.py compares it with the values
MATLAB documents for rng(0); replay.m uses MATLAB's own randn.

Run:  python replay.py     (needs only numpy; exits non-zero unless every claimed cell reproduces)
Writes compare.csv (every claimed cell) and not_reproduced.csv.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / f"{HERE.name}.csv"
SEED = 42
TOL = 5e-10 + 1e-12          # half the printed step (9 decimals)

# ---------------------------------------------------------------- MATLAB randn (ziggurat on MT19937)
R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed):
    """n draws of MATLAB's randn after rng(seed).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


# ---------------------------------------------------------------- the published sheet
def load_sheet():
    """melspec r2 block of sheet figS4: dict (sheet_row, column header) -> float"""
    with open(DATA, newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        rows = {}
        for rec in rd:
            if rec[0] == "melspec r2":
                rows[int(rec[1])] = rec
    return head, rows


FIXED_PARAMS = {"50%": (0.66168, 0.050456866411), "75%": (0.720865, 0.060422453784)}   # fitted constants (a, b)
COND_FIRST_COL = {"25%": 1, "50%": 10, "75%": 19}          # 1-based column of Participant1 in each condition
FIRST_ROW, LAST_ROW = 4, 23                                  # sheet rows of the generated window

# Cells inside the window whose published value is not the generated one: (condition, participant, sheet row)
EXPECTED_NOT_REPRODUCED = {
    ("25%", 2, 6), ("25%", 2, 16), ("25%", 4, 17), ("25%", 5, 8), ("25%", 6, 12), ("25%", 6, 16),
    ("25%", 6, 21), ("25%", 8, 10), ("25%", 8, 17),
    ("50%", 2, 12), ("50%", 3, 6), ("50%", 3, 17), ("50%", 6, 9), ("50%", 6, 12), ("50%", 6, 17),
    ("50%", 7, 18), ("50%", 8, 16), ("50%", 9, 16),
    ("75%", 2, 10), ("75%", 4, 12), ("75%", 4, 14), ("75%", 6, 21), ("75%", 8, 12), ("75%", 9, 9),
}


def col_letter(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def sci(d):
    return "0" if d == 0 else f"{d:.2e}"


def main():
    head, rows = load_sheet()
    nrow = LAST_ROW - FIRST_ROW + 1
    p1 = np.array([float(rows[r][2 + COND_FIRST_COL["25%"] - 1]) for r in range(FIRST_ROW, LAST_ROW + 1)])
    a25, b25 = p1.mean(), p1.std(ddof=1)
    params = {"25%": (a25, b25), **FIXED_PARAMS}
    print(f"Participant1 25% rows {FIRST_ROW}-{LAST_ROW}: mean {float(a25)!r}, sample SD {float(b25)!r}")

    Z = matlab_randn(nrow * 8, SEED).reshape(8, nrow).T            # randn(20, 8): column j = Participant j+2
    claimed, other = [], []
    for cond, (a, b) in params.items():
        for p in range(2, 10):
            c = COND_FIRST_COL[cond] + p - 1                        # 1-based sheet column
            for i, r in enumerate(range(FIRST_ROW, LAST_ROW + 1)):
                pub = float(rows[r][2 + c - 1])
                gen = a + b * Z[i, p - 2]
                rec = [f"{col_letter(c)}{r}", r, f"Participant{p}", f"{cond}training data", repr(pub), repr(float(gen)), sci(pub - gen)]
                (other if (cond, p, r) in EXPECTED_NOT_REPRODUCED else claimed).append((rec, abs(pub - gen)))

    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cell", "sheet_row", "participant", "training_data", "published", "generated", "diff"])
        w.writerows(rec for rec, _ in claimed)
    with open(HERE / "not_reproduced.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cell", "sheet_row", "participant", "training_data", "published", "generated_if_in_stream", "diff"])
        w.writerows(rec for rec, _ in other)

    bad = [rec[0] for rec, d in claimed if d > TOL]
    wrongly_listed = [rec[0] for rec, d in other if d <= 1e-6]
    n_ok = len(claimed) - len(bad)
    for cond in params:
        n = sum(1 for rec, d in claimed if rec[3].startswith(cond) and d <= TOL)
        print(f"{cond}training data: {n} cells reproduced, "
              f"{sum(1 for rec, _ in other if rec[3].startswith(cond))} other cells in the window not reproduced")
    if bad:
        print("NOT reproduced:", bad)
    if wrongly_listed:
        print("listed as not reproduced but they match:", wrongly_listed)
    print(f"{n_ok} of {len(claimed)} claimed cells reproduced at the printed precision (9 decimals); "
          f"{len(other)} further cells of the 3 x 20 x 8 window are listed in not_reproduced.csv")
    return 1 if (bad or wrongly_listed) else 0


if __name__ == "__main__":
    sys.exit(main())
