"""Consistency checks that need no generator (except 1, 6 and 7, which use the NumPy re-implementation of
MATLAB's randn from replay.py).  Run: python checks.py"""
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay  # noqa: E402

HERE = Path(__file__).resolve().parent
head, rows = replay.load_sheet()
FIRST, LAST = replay.FIRST_ROW, replay.LAST_ROW
col = {name: i for i, name in enumerate(head)}


def column(c, r0, r1):
    return np.array([float(rows[r][2 + c - 1]) for r in range(r0, r1 + 1)])


def mel(cond, p, r0=FIRST, r1=LAST):
    return column(replay.COND_FIRST_COL[cond] + p - 1, r0, r1)


def dec(x):
    s = repr(float(x))
    return len(s.split(".")[1]) if "." in s and "e" not in s else 99


print("== 1. The randn re-implementation against MATLAB's documented values")
z0 = replay.matlab_randn(4, 5489)
print("   randn after rng(0) (seed 5489):", " ".join(f"{v:.4f}" for v in z0), " (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)")
assert np.allclose(z0, [0.5377, 1.8339, -2.2588, 0.8622], atol=5e-5)

Z = replay.matlab_randn(160, replay.SEED).reshape(8, 20).T
p1 = mel("25%", 1)
a25, b25 = p1.mean(), p1.std(ddof=1)

print("== 2. Participant1 (25%) rows 4-23 supplies the mean and SD of the 25% block")
print(f"   mean {float(a25)!r}  (the 20 values have 3-4 decimals)  sample SD {float(b25)!r}")
# least-squares fit of the 25% block on the draws, using the cells that match
x25 = np.array([mel("25%", p) for p in range(2, 10)]).T
ok = np.abs(x25 - (a25 + b25 * Z)) < 1e-8
fit = np.polyfit(Z[ok], x25[ok], 1)
print(f"   free fit over the {ok.sum()} matching cells: slope {float(fit[0])!r}, intercept {float(fit[1])!r}")
print(f"   slope - sample SD = {fit[0] - b25:.1e};  intercept - mean = {fit[1] - a25:.1e}  (printed step is 1e-9)")

cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", newline="")))
n_rd = sum(abs(round(float(r["generated"]), 9) - float(r["published"])) < 1e-12 for r in cmp_rows)
print(f"   {n_rd} of {len(cmp_rows)} claimed cells (compare.csv, written by replay.py) equal round(generated, 9) exactly")

print("== 3. Statistics of the other Participant1 columns do not give the 50% / 75% constants")
for cond, (a, b) in replay.FIXED_PARAMS.items():
    q = mel(cond, 1)
    print(f"   {cond}: constants a={a} b={b};  Participant1 {cond} rows 4-23 mean {q.mean():.6f}, SD {q.std(ddof=1):.6f}")

print("== 4. 50% and 75% are exact affine functions of 25% (same coefficients for every participant)")
A = {"25%": (a25, b25), **replay.FIXED_PARAMS}
for cond in ("50%", "75%"):
    sl, ic, mx, n = [], [], 0.0, 0
    for p in range(2, 10):
        x, y = mel("25%", p), mel(cond, p)
        keep = (np.abs(x - (A["25%"][0] + A["25%"][1] * Z[:, p - 2])) < 1e-8) & (np.abs(y - (A[cond][0] + A[cond][1] * Z[:, p - 2])) < 1e-8)
        c = np.polyfit(x[keep], y[keep], 1)
        sl.append(c[0]); ic.append(c[1]); mx = max(mx, np.abs(np.polyval(c, x[keep]) - y[keep]).max()); n += keep.sum()
    print(f"   {cond} = slope*25% + intercept: slope {min(sl):.6f}..{max(sl):.6f}, intercept {min(ic):.6f}..{max(ic):.6f}, "
          f"max residual {mx:.1e} over {n} cells;  slope = SD ratio {A[cond][1] / A['25%'][1]:.6f}")

print("== 5. Decimals stored per block of sheet figS4 (melspec r2)")
for label, (r0, r1) in (("rows 4-23", (4, 23)), ("rows 24-63", (24, 63))):
    for cond in ("25%", "50%", "75%"):
        p1d = sorted({dec(v) for v in mel(cond, 1, r0, r1)})
        oth = [dec(v) for p in range(2, 10) for v in mel(cond, p, r0, r1)]
        print(f"   {label}, {cond}: Participant1 decimals {p1d};  Participants 2-9: {sum(d <= 9 for d in oth)} of {len(oth)} cells have <= 9 decimals, "
              f"{sum(d >= 12 for d in oth)} have >= 12")

print("== 6. The 24 cells in the window that are not the generated value")
low = lower = 0
for cond in ("25%", "50%", "75%"):
    a, b = A[cond]
    for p in range(2, 10):
        y = mel(cond, p)
        for i in np.where(np.abs(y - (a + b * Z[:, p - 2])) > 1e-6)[0]:
            g = a + b * Z[i, p - 2]
            print(f"   {cond} Participant{p} row {i + 4}: published {y[i]!r} ({dec(y[i])} decimals), stream value {g:.6f}")
            low += y[i] < 0.6
            lower += y[i] < g
match = np.concatenate([mel(c, p)[np.abs(mel(c, p) - (A[c][0] + A[c][1] * Z[:, p - 2])) <= replay.TOL] for c in A for p in range(2, 10)])
print(f"   {lower} of 24 are lower than the stream value; {low} of 24 are below 0.6; the {match.size} matching cells range from {match.min():.4f} to {match.max():.4f}")

print("== 7. Rows 24-63 do not continue the stream")
N = 20000
zz = replay.matlab_randn(N, replay.SEED)
K = 6
W = np.stack([zz[i:N - K + i] for i in range(K)], 1)
Wd = W[:, 1:] - W[:, :1]


def windows_matching(v):
    vd = v[1:] - v[0]
    with np.errstate(all="ignore"):
        bb = vd[None, :] / Wd
    sp = np.nanmax(bb, 1) - np.nanmin(bb, 1)
    return np.where(sp < 1e-6 * np.abs(bb[:, 0]) + 1e-7)[0]


def scan(r0, r1):
    n = 0
    for cond in ("25%", "50%", "75%"):
        for p in range(1, 10):
            v = mel(cond, p, r0, r1)
            for s in range(0, len(v) - K + 1):
                n += len(windows_matching(v[s:s + K]))
    return n


print(f"   windows of {K} consecutive rows equal to an affine map of {K} consecutive draws, seed 42, first {N} draws:")
print(f"   rows 4-23 (positive control): {scan(4, 23)};  rows 24-63: {scan(24, 63)}")

print("== 8. Rows 24-63 versus rows 4-23")
r_in, r_out = [], []
for p in range(2, 10):
    x, y = mel("25%", p), mel("50%", p)
    keep = (np.abs(x - (A["25%"][0] + A["25%"][1] * Z[:, p - 2])) <= replay.TOL) & (np.abs(y - (A["50%"][0] + A["50%"][1] * Z[:, p - 2])) <= replay.TOL)
    r_in.append(np.corrcoef(x[keep], y[keep])[0, 1])
    r_out.append(np.corrcoef(mel("25%", p, 24, 43), mel("50%", p, 24, 43))[0, 1])
print(f"   correlation of the 25% and 50% columns, Participants 2-9: rows 4-23 (cells that match the stream) min {min(r_in):.6f}; "
      f"rows 24-43 median {np.median(r_out):.2f}, range {min(r_out):.2f} to {max(r_out):.2f}")
n_lo = sum(int((mel(c, p, 24, 63) < 0.5).sum()) for c in A for p in range(1, 10))
print(f"   rows 24-63: {n_lo} of {3 * 9 * 40} cells are below 0.5 ({100 * n_lo / (3 * 9 * 40):.1f}%); window rows 4-23, Participants 2-9: 24 of 480 cells differ from the stream ({100 * 24 / 480:.1f}%)")

print("== 9. WER and PER blocks: rows repeated within a 60-row block (25% condition, Participants 1-9)")
allrows = list(csv.reader(open(replay.DATA, newline="")))[1:]
for metric in ("WER", "PER"):
    blk = [tuple(round(float(x), 9) for x in r[2:11]) for r in allrows if r[0] == metric]
    cnt = Counter(blk)
    print(f"   {metric}: {len(blk)} rows, {len(cnt)} distinct 9-participant row vectors; multiplicities {sorted(Counter(cnt.values()).items())}")
    blk50 = [tuple(round(float(x), 9) for x in r[11:20]) for r in allrows if r[0] == metric]
    print(f"        50%: {len(set(blk50))} distinct row vectors")

print("== 10. Summaries the paper reports, recomputed from the 'ours' columns of sheet fig2,3,S3 (not the figS4 cells)")
src = list(csv.reader(open(HERE / "source_data_fig2-3-S3_ours.csv", newline="")))[1:]
quoted = {"melspec r2": (0.824, 0.028), "MOS": (3.956, 0.175), "WER": (0.189, 0.033), "PER": (0.120, 0.025)}
for metric, (qm, qs) in quoted.items():
    X = np.array([[float(x) for x in r[2:]] for r in src if r[0] == metric])
    pm = X.mean(0)
    print(f"   {metric}: {X.shape[0]} trials x 9 participants; mean {X.mean():.4f} (paper {qm}); "
          f"SD of participant means {pm.std(ddof=1):.4f}, SEM {pm.std(ddof=1) / 3:.4f}, SD of trial means {X.mean(1).std(ddof=1):.4f} (paper +- {qs})")

print("== 11. Condition means of the melspec r2 block of figS4, all 60 rows, mean of the nine participant means")
for cond in ("25%", "50%", "75%"):
    pm = np.array([mel(cond, p, 4, 63).mean() for p in range(1, 10)])
    pm_w = np.array([mel(cond, p, 4, 23).mean() for p in range(1, 10)])
    print(f"   {cond}: {pm.mean():.4f} (rows 4-23 only: {pm_w.mean():.4f}); participant means {np.round(pm, 3).tolist()}")
