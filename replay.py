"""Regenerate the Fig. 5d source data of Pang et al. 2026 (Nat Commun 17:8513) with NumPy.

Source Data file 41467_2026_74985_MOESM4_ESM.xlsx, sheet Fig5d, columns Group1 (A2:A161) and
Group2 (B2:B161). One program, seeded once:

    np.random.seed(2023)
    Group1 = np.round(np.random.normal(105.6, 11.3, 160), 1)   # draws 0-159
    Group2 = np.round(np.random.normal(81.3, 8.1, 160), 1)     # draws 160-319

Compares every cell with fig5d_source_data.csv, writes compare.csv, and exits non-zero on any
mismatch. Needs only NumPy (legacy RandomState, whose stream has not changed between versions).
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

np.random.seed(2023)
gen = {
    'Group1': np.random.normal(105.6, 11.3, 160),   # stream positions 0-159
    'Group2': np.random.normal(81.3, 8.1, 160),     # stream positions 160-319
}

rows = list(csv.DictReader(open(HERE / 'fig5d_source_data.csv', encoding='utf-8')))
assert len(rows) == 160

out = []
ok = {'Group1': 0, 'Group2': 0}
for i, r in enumerate(rows):
    rec = {'sheet_row': r['sheet_row'], 'draw_Group1': i, 'draw_Group2': 160 + i}
    for col in ('Group1', 'Group2'):
        pub = float(r[col])
        g = float(gen[col][i])
        d = pub - g
        rec[f'{col}_published'] = r[col]
        rec[f'{col}_generated'] = repr(g)
        rec[f'{col}_diff'] = '0' if d == 0 else f'{d:.2e}'
        # printed to one decimal: reproduced when round(generated, 1) is the published value
        if float(np.round(g, 1)) == pub and abs(d) <= 0.05 + 1e-9:
            ok[col] += 1
    out.append(rec)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print('Fig. 5d source data, 41467_2026_74985_MOESM4_ESM.xlsx, sheet Fig5d')
print(f"Group1 (weak attention areas,   A2:A161): {ok['Group1']} of 160 equal round(105.6 + 11.3 z, 1), draws 0-159")
print(f"Group2 (strong attention areas, B2:B161): {ok['Group2']} of 160 equal round(81.3 + 8.1 z, 1), draws 160-319")
print('(z: np.random.seed(2023) standard normal draws; compare.csv has every cell)')
n_ok = ok['Group1'] + ok['Group2']
print(f'\n{n_ok} of 320 cells reproduced.')
sys.exit(0 if n_ok == 320 else 1)
