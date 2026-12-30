"""preview FILE.pdf OUT.png [FIRST-LAST [COLUMNS [SCALE]]]: contact sheet of PDF pages, counted from 0, LAST included.

To look at every page before handing a PDF over: seals and frame lines have been found only in the finished pages. Defaults: 0-5,
3 columns, scale .6 (about 500 px a page).
"""
import sys

import cv2
import numpy as np
import pypdfium2

if len(sys.argv) < 3:
    sys.exit(__doc__)
file, out, which, columns, scale = sys.argv[1:] + ['0-5', '3', '.6'][len(sys.argv) - 3:]
first, last = map(int, which.split('-'))
document = pypdfium2.PdfDocument(file)
pages = [np.array(document[i].render(scale=float(scale)).to_pil().convert('L')) for i in range(first, min(last + 1, len(document)))]
pages = [cv2.copyMakeBorder(p, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=120) for p in pages]
columns = min(int(columns), len(pages))
pages += [np.full_like(pages[0], 255)] * (-len(pages) % columns)
cv2.imwrite(out, np.vstack([np.hstack(pages[i:i + columns]) for i in range(0, len(pages), columns)]))
print(f'{out}: pages {first}-{min(last, len(document) - 1)} of {len(document)}')
