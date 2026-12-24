"""Consistency checks on the Fig. 5d source data that need no random-number generator,
plus the parameter search behind the recipe in replay.py.

Reads fig5d_source_data.csv (sheet Fig5d of 41467_2026_74985_MOESM4_ESM.xlsx) and
figure_comparison.csv (written by make_overlays.py).
"""
import csv
from collections import Counter
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'fig5d_source_data.csv', encoding='utf-8')))
g1 = np.array([float(r['Group1']) for r in rows])   # weak attention areas (blue bar)
g2 = np.array([float(r['Group2']) for r in rows])   # strong attention areas (red bar)

print('1. Summary statistics of the two columns (n, mean, SD with n-1, min, max):')
for name, v, bar in (('Group1', g1, 'Weak area'), ('Group2', g2, 'Strong area')):
    print(f'   {name} ({bar}): n = {len(v)}, mean = {v.mean():.2f}, SD = {v.std(ddof=1):.2f}, '
          f'min = {v.min():.1f}, max = {v.max():.1f}')
print('   The caption: "mean ± standard deviation from n = 160 independent replicates of each attention area".')

print('\n2. The test the caption names ("Two tailed t test", "P value is <0.0001"):')
t, p = stats.ttest_ind(g1, g2)
tw, pw = stats.ttest_ind(g1, g2, equal_var=False)
print(f"   Student's t = {t:.2f}, df = {len(g1) + len(g2) - 2}, two-tailed p = {p:.1e}")
print(f"   Welch's   t = {tw:.2f}, two-tailed p = {pw:.1e}")
print(f'   Both agree with "P < 0.0001" (caption) and "P < 0.001" (Results).')

print('\n3. Precision: every value has exactly one decimal place.')
for name, v in (('Group1', g1), ('Group2', g2)):
    tenths = np.round(v * 10)
    one_dp = int(np.sum(np.abs(v * 10 - tenths) < 1e-6))
    whole = int(np.sum(tenths % 10 == 0))
    last = Counter(int(t) % 10 for t in tenths)
    print(f'   {name}: {one_dp} of {len(v)} values are whole tenths; {whole} are whole numbers; '
          f'last-digit counts 0-9: {[last[d] for d in range(10)]}')
print('   The axis of Fig. 5d is "CD8+ T cells /mm2"; the Methods say "The positive cells were counted using ImageJ (v1.54) software."')

print('\n4. Parameter search: which one-decimal (mean, SD) pairs turn the NumPy draws into the printed values?')
np.random.seed(2023)
z = np.random.standard_normal(320)
for name, v, zz, centre in (('Group1', g1, z[:160], (105.6, 11.3)), ('Group2', g2, z[160:], (81.3, 8.1))):
    hits = []
    for a10 in range(int(centre[0] * 10) - 50, int(centre[0] * 10) + 51):
        for b10 in range(int(centre[1] * 10) - 30, int(centre[1] * 10) + 31):
            a, b = a10 / 10, b10 / 10
            if np.all(np.round(a + b * zz, 1) == v):
                hits.append((a, b))
    print(f'   {name}: grid mean {centre[0] - 5:.1f}-{centre[0] + 5:.1f}, SD {centre[1] - 3:.1f}-{centre[1] + 3:.1f} '
          f'in steps of 0.1 ({101 * 61} pairs): {len(hits)} reproduce all 160 values: {hits}')
print('   (draws 0-159 for Group1 and 160-319 for Group2 after np.random.seed(2023))')
print(f'   Sample means and SDs of the file differ from these parameters by {g1.mean() - 105.6:+.2f} / {g1.std(ddof=1) - 11.3:+.2f} '
      f'(Group1) and {g2.mean() - 81.3:+.2f} / {g2.std(ddof=1) - 8.1:+.2f} (Group2); differences of the size 160 draws give.')

print('\n5. Draw order: Group1 is drawn first, then Group2. The same parameters on the draws in another order fail:')
for label, zz1, zz2 in (('Group2 first (draws 0-159 for Group2)', z[160:], z[:160]),
                        ('interleaved rows (G1 even draws, G2 odd draws)', z[0::2], z[1::2])):
    n1 = int(np.sum(np.round(105.6 + 11.3 * zz1, 1) == g1))
    n2 = int(np.sum(np.round(81.3 + 8.1 * zz2, 1) == g2))
    print(f'   {label}: {n1 + n2} of 320 cells equal')

print('\n6. Figure 5d compared with the source data (figure_comparison.csv, from make_overlays.py):')
fc = list(csv.DictReader(open(HERE / 'figure_comparison.csv', encoding='utf-8')))
for r in fc:
    print(f"   {r['bar']:<11} {r['feature']:<32} published {r['published_from']}-{r['published_to']}, "
          f"file {r['file_value']}: {'within' if r['within'] == 'yes' else 'outside'}")
print(f"   {sum(r['within'] == 'yes' for r in fc)} of {len(fc)} measured positions contain the file's value.")
