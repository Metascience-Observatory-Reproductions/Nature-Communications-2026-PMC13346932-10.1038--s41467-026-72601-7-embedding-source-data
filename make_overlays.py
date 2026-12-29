"""Draw the Source Data values of sheet "Fig 3c" on the published Fig. 3c and count the agreement.

Fig. 3 is a raster image in the article PDF (sources/10.1038--s41467-026-72601-7.pdf, page 12,
2000 x 1515 pixels). The script takes that image as embedded, calibrates each of the six
scatter panels on two labelled ticks per axis (constants below, measured on the image's tick
marks), and draws every row of fig3c_source_data.csv on it: rows that replay.py reproduces in
red, the other rows in blue.

It also writes figure_comparison.csv, one row per panel:
- points_on_a_dot: source-data points whose position in the image is not white background;
- colour_agrees_*: points whose pixel colour is the colour of their own hospital, or of the
  last-listed point within one dot radius of it (dots drawn later cover earlier ones);
- coloured_px_far: coloured pixels of the panel farther than FAR_PX from every source-data
  point, i.e. plotted dots with no source-data value.

Writes overlays/figure_3c_overlay.png.
"""

import csv
from pathlib import Path

import fitz   # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use('Agg')
import matplotlib.pyplot as plt   # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / 'sources' / '10.1038--s41467-026-72601-7.pdf'
PAGE = 11            # 0-based: printed page 12 holds Fig. 3
DRAW_TICK_CHECK = False   # True draws a mark at every labelled tick, to check the calibration

# Axis calibration: (tick value, image pixel) for two labelled ticks on each axis, measured on
# the tick marks of the embedded image (x: tick marks under the bottom spine, row 1084 or 1450;
# y: tick marks left of the left spine, column 46, 716 or 1386).
CAL = {
    'Original': ((4, 58.5), (20, 629.0), (5.0, 808.0), (-7.5, 1051.0)),
    'FU':       ((2, 748.0), (16, 1281.0), (-2, 802.5), (-12, 1054.0)),
    'CF':       ((0, 1424.0), (15, 1897.5), (10, 803.0), (-2.5, 1065.0)),
    'SCRUB':    ((-2, 79.75), (14, 624.0), (20, 1177.0), (7.5, 1426.0)),
    'CR':       ((4, 742.5), (18, 1264.0), (10, 1201.5), (-5, 1443.0)),
    'ORTHO':    ((-2.5, 1464.0), (12.5, 1909.0), (10, 1158.0), (-5, 1398.0)),
}
TICKS = {   # every labelled tick, for the calibration check
    'Original': (range(4, 21, 2), np.arange(-7.5, 5.1, 2.5)),
    'FU': (range(2, 17, 2), range(-12, -1, 2)),
    'CF': (np.arange(0, 15.1, 2.5), np.arange(-2.5, 10.1, 2.5)),
    'SCRUB': (range(-2, 15, 2), np.arange(7.5, 20.1, 2.5)),
    'CR': (range(4, 19, 2), range(-5, 11, 5)),
    'ORTHO': (np.arange(-2.5, 12.6, 2.5), range(-5, 11, 5)),
}
BOX = {   # axes frame in image pixels: x0, x1, y0, y1
    'Original': (51, 633, 775, 1080), 'FU': (721, 1303, 775, 1080), 'CF': (1391, 1973, 775, 1080),
    'SCRUB': (51, 633, 1141, 1445), 'CR': (721, 1303, 1141, 1445), 'ORTHO': (1391, 1973, 1141, 1445),
}
CROP = (0, 2000, 728, 1515)   # Fig. 3c with its legend
HOSPITALS = ['OUH', 'PUH', 'UHB', 'BH']   # legend order = Hospital codes 0-3
COLOURS = np.array([(255, 255, 255), (240, 128, 128), (106, 142, 35), (32, 177, 171), (218, 112, 213)], float)
DOT_R = 4.0    # dot radius in pixels (isolated dots are 7-8 px wide)
FAR_PX = 7.0
PAD = 50   # pixels of blank space under each crop


def to_px(panel, x, y):
    (x0, px0), (x1, px1), (y0, py0), (y1, py1) = CAL[panel]
    return px0 + (x - x0) * (px1 - px0) / (x1 - x0), py0 + (y - y0) * (py1 - py0) / (y1 - y0)


def load_image():
    doc = fitz.open(PDF)
    xref = doc[PAGE].get_images()[0][0]
    pix = fitz.Pixmap(doc, xref)
    if pix.n > 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3].copy()


def main():
    img = load_image()
    rows = list(csv.DictReader(open(HERE / 'fig3c_source_data.csv', encoding='utf-8')))
    reproduced = set()
    for r in csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8')):
        # replay.py exits non-zero unless every row it lists is reproduced; |diff| < 1e-12 here
        # only guards against reading a compare.csv from a failed run
        if (r['Hospital_published'] == r['Hospital_generated']
                and abs(float(r['UMAP-1_published']) - float(r['UMAP-1_generated'])) < 1e-12
                and abs(float(r['UMAP-2_published']) - float(r['UMAP-2_generated'])) < 1e-12):
            reproduced.add((r['panel'], int(r['sheet_row'])))

    # nearest colour class of every pixel: -1 white, 0-3 hospital
    f = img.astype(float)
    cls = np.full(img.shape[:2], -1)
    best = np.full(img.shape[:2], np.inf)
    for k, c in enumerate(COLOURS):
        d = ((f - c) ** 2).sum(-1)
        cls[d < best] = k - 1
        best = np.minimum(best, d)
    coloured = (img.min(2) < 200) & ((img.max(2).astype(int) - img.min(2)) > 40)

    stats, pts = [], {}
    for panel in CAL:
        h = np.array([int(r[f'{panel} Hospital']) for r in rows])
        sr = np.array([int(r['sheet_row']) for r in rows])
        X, Y = to_px(panel, np.array([float(r[f'{panel} UMAP-1']) for r in rows]),
                     np.array([float(r[f'{panel} UMAP-2']) for r in rows]))
        gen = np.array([(panel, s) in reproduced for s in sr])
        pts[panel] = (X, Y, gen)
        expect = np.empty(len(h), int)
        for i in range(len(h)):   # rows are drawn in order; the last dot over a point shows
            near = np.nonzero((X[i:] - X[i]) ** 2 + (Y[i:] - Y[i]) ** 2 <= DOT_R ** 2)[0]
            expect[i] = h[i + near.max()]
        xi, yi = np.rint(X).astype(int), np.rint(Y).astype(int)
        seen = np.array([np.bincount(cls[y - 1:y + 2, x - 1:x + 2].ravel() + 1, minlength=5).argmax() - 1
                         for x, y in zip(xi, yi)])
        x0, x1, y0, y1 = BOX[panel]
        ys, xs = np.nonzero(coloured[y0 + 3:y1 - 2, x0 + 3:x1 - 2])
        far = sum(np.min((X - x) ** 2 + (Y - y) ** 2) > FAR_PX ** 2 for x, y in zip(xs + x0 + 3, ys + y0 + 3))
        stats.append({'panel': panel, 'source_rows': len(h), 'reproduced_rows': int(gen.sum()),
                      'points_on_a_dot': int((seen >= 0).sum()),
                      'colour_agrees_reproduced': int((seen == expect)[gen].sum()),
                      'colour_agrees_other': int((seen == expect)[~gen].sum()),
                      'coloured_px': len(xs), 'coloured_px_far': int(far)})

    with open(HERE / 'figure_comparison.csv', 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, list(stats[0]))
        w.writeheader()
        w.writerows(stats)

    n_rows = sum(s['source_rows'] for s in stats)
    n_dot = sum(s['points_on_a_dot'] for s in stats)
    n_far = sum(s['coloured_px_far'] for s in stats)
    n_gen = sum(s['reproduced_rows'] for s in stats)
    n_gen_ok = sum(s['colour_agrees_reproduced'] for s in stats)

    x0, x1, y0, y1 = CROP
    crop = img[y0:y1, x0:x1]
    fig, axes = plt.subplots(2, 1, figsize=(x1 - x0) / 200 * np.array([1, 2 * (y1 - y0 + PAD) / (x1 - x0) + 0.12]), dpi=200)
    for ax in axes:
        ax.imshow(crop, extent=(x0, x1, y1, y0), interpolation='lanczos')
        ax.set_xlim(x0, x1)
        ax.set_ylim(y1 + PAD, y0)   # blank strip under the figure for the marker legend
        ax.axis('off')
    axes[0].set_title('Fig. 3c as published', fontsize=9)
    ax = axes[1]
    for panel, (X, Y, gen) in pts.items():
        ax.scatter(X[~gen], Y[~gen], s=0.6, c='#1f4fff', lw=0, label='source-data row (not generated)' if panel == 'Original' else None)
        ax.scatter(X[gen], Y[gen], s=9, facecolors='none', edgecolors='red', lw=0.5,
                   label='source-data row reproduced by np.random.seed(42); uniform' if panel == 'Original' else None)
        if DRAW_TICK_CHECK:
            bx0, bx1, by0, by1 = BOX[panel]
            for t in TICKS[panel][0]:
                px, _ = to_px(panel, t, 0)
                ax.plot([px, px], [by1 + 2, by1 + 12], c='lime', lw=0.8)
            for t in TICKS[panel][1]:
                _, py = to_px(panel, 0, t)
                ax.plot([bx0 - 12, bx0 - 2], [py, py], c='lime', lw=0.8)
    ax.legend(loc='lower center', ncol=2, fontsize=6.5, frameon=False, markerscale=2)
    ax.set_title(f'Fig. 3c with the Source Data drawn on top: all {n_dot:,} of {n_rows:,} source-data points lie on a plotted dot; '
                 f'{n_far} coloured pixels lie more than {FAR_PX:g} px from a source-data point;\n'
                 f'{n_gen_ok} of {n_gen} generated points show their own hospital colour (red rings)', fontsize=7.5)
    fig.subplots_adjust(left=0.005, right=0.995, top=0.97, bottom=0.005, hspace=0.08)
    (HERE / 'overlays').mkdir(exist_ok=True)
    out = HERE / 'overlays' / 'figure_3c_overlay.png'
    fig.savefig(out, dpi=200)
    from PIL import Image   # 256-colour PNG keeps the file under 1 MB
    Image.open(out).convert('RGB').quantize(256, method=Image.Quantize.MEDIANCUT).save(out, optimize=True)
    print(f'wrote {out.relative_to(HERE)} and figure_comparison.csv')
    for s in stats:
        print(s)


if __name__ == '__main__':
    main()
