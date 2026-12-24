"""Consistency checks on Source Data sheet "Fig 3c" that need no random-number generator.

Reads fig3c_source_data.csv (and figure_comparison.csv, written by make_overlays.py) and prints
numbered observations.
"""

import csv
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PANELS = ['Original', 'FU', 'CF', 'SCRUB', 'CR', 'ORTHO']
GEN_FIRST = {'Original': 2631, 'FU': 2641, 'SCRUB': 2581, 'CR': 2621, 'ORTHO': 2621}   # replay.py blocks, to row 2680
RECT = {'Original': ((9, 12), (-7, -5.5)), 'FU': ((7.5, 9), (-9, -7.5)), 'SCRUB': ((1, 4), (17.8, 19.8)),
        'CR': ((8, 10), (10, 12)), 'ORTHO': ((1, 4), (6, 9))}
HOSP = ['OUH', 'PUH', 'UHB', 'BH']   # Hospital 0-3, in the figure legend's order

rows = list(csv.DictReader(open(HERE / 'fig3c_source_data.csv', encoding='utf-8')))
sheet_row = np.array([int(r['sheet_row']) for r in rows])


def col(panel, name):
    return [r[f'{panel} {name}'] for r in rows]


def is_float32(text):
    """True if the stored 15-digit value is a float32 number written the same way."""
    v = float(text)
    return abs(float(np.float32(v)) - v) <= 1e-13 * max(1.0, abs(v))


def generated(panel):
    return sheet_row >= GEN_FIRST.get(panel, 10 ** 9)


n = 0


def obs(text):
    global n
    n += 1
    print(f'{n}. {text}')


# 1. precision
parts = []
for p in PANELS:
    f32 = np.array([is_float32(a) and is_float32(b) for a, b in zip(col(p, 'UMAP-1'), col(p, 'UMAP-2'))])
    g = generated(p)
    parts.append(f'{p}: {int(f32[~g].sum())} of {int((~g).sum())} other rows are float32, '
                 f'{int(f32[g].sum())} of {int(g.sum())} generated rows')
obs('Precision. The coordinates of every row the generator does not reproduce are single-precision '
    '(float32) numbers; those of the generated rows are not (double precision). ' + '; '.join(parts) + '.')

# 2. hospital counts
counts = {p: Counter(col(p, 'Hospital')) for p in PANELS}
same = all(counts[p] == counts['CF'] for p in PANELS)
cf = ', '.join(f'{HOSP[int(k)]} {v}' for k, v in sorted(counts['CF'].items()))
obs(f'Hospital counts. Every panel has the same number of rows per hospital as CF, the panel with no generated rows '
    f'({cf}; same in all six panels: {same}).')

# 3. where the generated rows sit
parts = []
for p in GEN_FIRST:
    h = np.array(col(p, 'Hospital'))
    g = generated(p)
    before = Counter(h[~g])
    gen = Counter(h[g])
    parts.append(f'{p}: ' + ', '.join(f'{HOSP[int(k)]} {before[k]} + {gen[k]}' for k in sorted(gen)))
obs('Generated rows take the place of rows of the same hospital. The sheet lists each panel sorted by hospital '
    '(OUH, PUH, UHB, BH) and then the generated rows; for each hospital, other rows + generated rows = the CF count. '
    + '; '.join(parts) + '.')

# 4. identical cells across panels
s = col('SCRUB', 'UMAP-1')[2581 - 3:2640 - 3 + 1]
o = col('ORTHO', 'UMAP-1')[2621 - 3:2680 - 3 + 1]
o_x = np.array([float(v) for v in col('ORTHO', 'UMAP-1')[2621 - 3:2670 - 3 + 1]])
orig_x = np.array([float(v) for v in col('Original', 'UMAP-1')[2631 - 3:2680 - 3 + 1]])
c_x = np.array([float(v) for v in col('CR', 'UMAP-1')[2621 - 3:2680 - 3 + 1]])
o_x60 = np.array([float(v) for v in o])
obs(f'Shared draws across panels. SCRUB UMAP-1 rows 2581-2640 and ORTHO UMAP-1 rows 2621-2680 are the same '
    f'{sum(a == b for a, b in zip(s, o))} of 60 stored values. Original UMAP-1 rows 2631-2680 = ORTHO UMAP-1 rows '
    f'2621-2670 + 8 (largest difference from 8: {np.max(np.abs(orig_x - o_x - 8)):.1e}); '
    f'CR UMAP-1 rows 2621-2680 = 8 + 2/3 x (ORTHO UMAP-1 rows 2621-2680 - 1) '
    f'(largest difference {np.max(np.abs(c_x - (8 + 2 / 3 * (o_x60 - 1)))):.1e}).')

# 5. other points inside the generated rectangles
parts = []
for p, ((x0, x1), (y0, y1)) in RECT.items():
    x = np.array([float(v) for v in col(p, 'UMAP-1')])
    y = np.array([float(v) for v in col(p, 'UMAP-2')])
    h = np.array(col(p, 'Hospital'))
    inside = (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    g = generated(p)
    other = Counter(h[inside & ~g])
    oth = ', '.join(f'{HOSP[int(k)]} {v}' for k, v in sorted(other.items())) or 'none'
    parts.append(f'{p} [{x0}, {x1}) x [{y0}, {y1}): {int((inside & g).sum())} generated, other rows: {oth}')
obs('Rectangles. Points inside each generated block\'s rectangle (UMAP-1 range x UMAP-2 range). ' + '; '.join(parts) + '.')

# 6. FU block labels
h = np.array(col('FU', 'Hospital'))[generated('FU')]
obs('FU block. Its 40 rows are labelled ' + ', '.join(f'{HOSP[int(k)]} {v}' for k, v in sorted(Counter(h).items()))
    + '; no generated row in the FU panel is OUH. In the other four panels every generated row is OUH (Hospital 0).')

# 7. column labels
hdr = open(HERE / 'fig3c_source_data.csv', encoding='utf-8').readline().strip().split(',')
obs(f'Column names. The sheet names the coordinates {sorted({c.split(" ", 1)[1] for c in hdr[1:] if "UMAP" in c})}; '
    'the caption and text call the panels t-SNE representations.')

# 8. figure comparison
fc = HERE / 'figure_comparison.csv'
if fc.exists():
    fr = list(csv.DictReader(open(fc, encoding='utf-8')))
    tot = lambda k: sum(int(r[k]) for r in fr)   # noqa: E731
    parts = [f"{r['panel']}: {r['points_on_a_dot']} of {r['source_rows']} on a dot, colour agrees for "
             f"{r['colour_agrees_reproduced']} of {r['reproduced_rows']} generated and {r['colour_agrees_other']} of "
             f"{int(r['source_rows']) - int(r['reproduced_rows'])} other points, {r['coloured_px_far']} far pixels"
             for r in fr]
    obs(f"Figure 3c plots this sheet (make_overlays.py). {tot('points_on_a_dot')} of {tot('source_rows')} source-data "
        f"points fall on a plotted dot; {tot('coloured_px_far')} of {tot('coloured_px'):,} coloured pixels lie more than "
        f"7 px (about 1.7 pt) from every source-data point; {tot('colour_agrees_reproduced')} of {tot('reproduced_rows')} "
        f"generated points show their own hospital's colour. " + '; '.join(parts) + '.')
else:
    obs('figure_comparison.csv not found: run make_overlays.py first.')
