"""Print the HTML tables used in README.md, built from compare.csv and not_reproduced.csv
(run python replay.py first).  Usage: python readme_tables.py"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
comp = list(csv.DictReader(open(HERE / "compare.csv", newline="")))
nrep = list(csv.DictReader(open(HERE / "not_reproduced.csv", newline="")))
CONDS = ["25%training data", "50%training data", "75%training data"]


def fmt(x, n=9):
    return f"{float(x):.{n}f}"


# 1. counts per participant and condition
print("<!-- counts -->")
print("<table>\n<tr><th rowspan=\"2\">Participant</th>" + "".join(f"<th colspan=\"2\">{c.replace('training data', '')} training data</th>" for c in CONDS) + "</tr>")
print("<tr>" + "<th>reproduced</th><th>other value</th>" * 3 + "</tr>")
for p in range(2, 10):
    cells = []
    for c in CONDS:
        n_ok = sum(1 for r in comp if r["participant"] == f"Participant{p}" and r["training_data"] == c)
        n_no = sum(1 for r in nrep if r["participant"] == f"Participant{p}" and r["training_data"] == c)
        cells.append(f"<td align=\"right\">{n_ok}</td><td align=\"right\">{n_no}</td>")
    print(f"<tr><td>Participant{p}</td>" + "".join(cells) + "</tr>")
tot = [(sum(1 for r in comp if r["training_data"] == c), sum(1 for r in nrep if r["training_data"] == c)) for c in CONDS]
print("<tr><td><b>total</b></td>" + "".join(f"<td align=\"right\"><b>{a}</b></td><td align=\"right\"><b>{b}</b></td>" for a, b in tot) + "</tr>")
print("</table>\n")

# 2. Participant3, first and last rows
print("<!-- participant 3 -->")
print("<table>\n<tr><th rowspan=\"2\">sheet row</th>" + "".join(f"<th colspan=\"2\">Participant3, {c.replace('training data', '')} training data</th>" for c in CONDS) + "</tr>")
print("<tr>" + "<th>published</th><th>generated</th>" * 3 + "</tr>")
sel = [4, 5, 7, 8, None, 22, 23]   # rows 6 and 17 of the 50% column are among the cells that do not reproduce
for r in sel:
    if r is None:
        print("<tr><td colspan=\"7\" align=\"center\">…</td></tr>")
        continue
    cells = []
    for c in CONDS:
        rec = next(x for x in comp if x["participant"] == "Participant3" and x["training_data"] == c and int(x["sheet_row"]) == r)
        cells.append(f"<td align=\"right\">{fmt(rec['published'])}</td><td align=\"right\">{fmt(rec['generated'])}</td>")
    print(f"<tr><td>{r}</td>" + "".join(cells) + "</tr>")
print("</table>\n")

# 3. the cells that do not reproduce
print("<!-- not reproduced -->")
print("<table>\n<tr><th>condition</th><th>cell</th><th>published</th><th>value the stream gives</th></tr>")
for r in nrep:
    print(f"<tr><td>{r['training_data'].replace('training data', '')}</td><td>{r['participant']}, row {r['sheet_row']} ({r['cell']})</td>"
          f"<td align=\"right\">{r['published']}</td><td align=\"right\">{float(r['generated_if_in_stream']):.6f}</td></tr>")
print("</table>")
