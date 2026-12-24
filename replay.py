"""Regenerate the generated rows of Source Data sheet "Fig 3c" with NumPy and compare every cell.

Each block reseeds NumPy's legacy generator with 42 (np.random.seed(42)) and draws its
hospital labels (FU only) and its two coordinates with np.random.uniform. The workbook stores
each number as the shortest decimal of the double (Python's repr) cut, not rounded, to 15
significant digits, so a cell counts as reproduced only if the generated double, written that
way, is exactly the stored text. Hospital labels are compared as text.

Writes compare.csv; exits non-zero on any mismatch.
"""

import csv
import sys
from decimal import Decimal, ROUND_DOWN
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# panel, first and last sheet row, hospital label (None: drawn), UMAP-1 range, UMAP-2 range
BLOCKS = [
    ('Original', 2631, 2680, 0, (9, 12), (-7, -5.5)),
    ('FU', 2641, 2680, None, (7.5, 9), (-9, -7.5)),
    ('SCRUB', 2581, 2680, 0, (1, 4), (17.8, 19.8)),
    ('CR', 2621, 2680, 0, (8, 10), (10, 12)),
    ('ORTHO', 2621, 2680, 0, (1, 4), (6, 9)),
]


def generate(n, label, xr, yr):
    np.random.seed(42)
    if label is None:
        hospital = np.random.randint(1, 4, n)   # FU: hospitals 1, 2, 3
    else:
        hospital = np.full(n, label)             # hospital 0
    x = np.random.uniform(xr[0], xr[1], n)
    y = np.random.uniform(yr[0], yr[1], n)
    return hospital, x, y


def cut15(v):
    """repr(v) cut (towards zero) to 15 significant digits, as the workbook stores it."""
    d = Decimal(repr(v))
    return d.quantize(Decimal(1).scaleb(d.adjusted() - 14), rounding=ROUND_DOWN)


def diff(pub, gen):
    d = float(pub) - gen
    return '0' if d == 0 else f'{d:.2e}'


rows = {int(r['sheet_row']): r for r in csv.DictReader(open(HERE / 'fig3c_source_data.csv', encoding='utf-8'))}
out = []
n_coord = ok_coord = n_lab = ok_lab = 0
for panel, first, last, label, xr, yr in BLOCKS:
    n = last - first + 1
    hospital, x, y = generate(n, label, xr, yr)
    block_ok = 0
    for i in range(n):
        r = rows[first + i]
        rec = {'panel': panel, 'sheet_row': first + i,
               'Hospital_published': r[f'{panel} Hospital'], 'Hospital_generated': str(hospital[i]),
               'Hospital_diff': ''}
        good = True
        if label is None:   # drawn labels are counted; a fixed label is not a draw
            n_lab += 1
            ok_lab += rec['Hospital_published'] == rec['Hospital_generated']
        good &= rec['Hospital_published'] == rec['Hospital_generated']
        for col, g in (('UMAP-1', float(x[i])), ('UMAP-2', float(y[i]))):
            pub = r[f'{panel} {col}']
            same = Decimal(pub) == cut15(g)
            n_coord += 1
            ok_coord += same
            good &= same
            rec[f'{col}_published'] = pub
            rec[f'{col}_generated'] = repr(g)
            rec[f'{col}_diff'] = diff(pub, g)
        block_ok += good
        out.append(rec)
    what = 'Hospital = randint(1, 4)' if label is None else f'Hospital = {label}'
    print(f'{panel:8s} sheet rows {first}-{last}: {block_ok} of {n} rows reproduced '
          f'(UMAP-1 = uniform{xr}, UMAP-2 = uniform{yr}, {what})')

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

total, good = n_coord + n_lab, ok_coord + ok_lab
print(f'\n{good} of {total} generated cells reproduced exactly '
      f'({ok_coord} of {n_coord} UMAP coordinates, {ok_lab} of {n_lab} FU hospital labels).')
sys.exit(0 if good == total and all(r['Hospital_published'] == r['Hospital_generated'] for r in out) else 1)
