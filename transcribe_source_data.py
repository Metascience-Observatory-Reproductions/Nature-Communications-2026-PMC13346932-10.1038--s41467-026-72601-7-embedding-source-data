"""Transcribe sheet "Fig 3c" of the Source Data workbook into fig3c_source_data.csv.

Reads sources/41467_2026_72601_MOESM4_ESM.xlsx (the paper's Source Data file, not
redistributed here) and copies every cell of the sheet's six panels exactly as the workbook
stores it (the <v> text of the sheet XML), so no digit is changed by a spreadsheet reader.
"""

import csv
import re
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
XLSX = HERE / 'sources' / '41467_2026_72601_MOESM4_ESM.xlsx'
PANELS = ['Original', 'FU', 'CF', 'SCRUB', 'CR', 'ORTHO']   # sheet row 1, "Figure 3c <panel>"
COLS = ['B', 'C', 'D', 'F', 'G', 'H', 'J', 'K', 'L', 'N', 'O', 'P', 'R', 'S', 'T', 'V', 'W', 'X']

with zipfile.ZipFile(XLSX) as z:
    wb = z.read('xl/workbook.xml').decode()
    rels = z.read('xl/_rels/workbook.xml.rels').decode()
    rid = re.search(r'<sheet name="Fig 3c" sheetId="\d+" r:id="(rId\d+)"', wb).group(1)
    target = re.search(r'Id="%s" Type="[^"]+" Target="([^"]+)"' % rid, rels).group(1)
    xml = z.read('xl/' + target).decode()

cells = dict(re.findall(r'<c r="([A-Z]+\d+)"[^>]*><v>([^<]*)</v></c>', xml))
last = max(int(re.match(r'[A-Z]+(\d+)', ref).group(1)) for ref in cells)
header = ['sheet_row'] + [f'{p} {c}' for p in PANELS for c in ('Hospital', 'UMAP-1', 'UMAP-2')]
with open(HERE / 'fig3c_source_data.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(header)
    for row in range(3, last + 1):
        w.writerow([row] + [cells[f'{c}{row}'] for c in COLS])
print(f'wrote fig3c_source_data.csv: sheet rows 3-{last}, {last - 2} rows x {len(COLS)} columns')
