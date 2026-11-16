"""Print the README's 'Published vs generated' table (HTML) from compare.csv.  Run replay.py first."""
import csv
rows = list(csv.DictReader(open("compare.csv", encoding="utf-8")))
f = lambda s: f"{float(s):.15g}"
show = list(range(0, 4)) + list(range(len(rows) - 3, len(rows)))
print("<table>")
print('<tr><th rowspan="2">sheet row</th><th rowspan="2">time delay (ps)</th>'
      '<th colspan="2">sd elongation</th><th colspan="2">sd torsion</th></tr>')
print("<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>")
for i in show:
    r = rows[i]
    if i == len(rows) - 3:
        print('<tr><td colspan="6">… rows 6–37 in compare.csv …</td></tr>')
    print(f"<tr><td>{r['row']}</td><td>{r['time delay (ps)']}</td>"
          f"<td>{f(r['sd elongation_published'])}</td><td>{f(r['sd elongation_generated'])}</td>"
          f"<td>{f(r['sd torsion_published'])}</td><td>{f(r['sd torsion_generated'])}</td></tr>")
print("</table>")
