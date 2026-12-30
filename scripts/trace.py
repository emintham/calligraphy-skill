"""trace STEM COLUMNS ROWS [SCAN_ROWS]: a whole work in light grey on one A4 page, to write over. works/<stem>/<stem>_trace.pdf

For works on a regular grid. COLUMNS and ROWS are those of the original stone. If its scan was cut into shorter strips (a stone of
20 rows mounted as strips of 5), give the strip's length as SCAN_ROWS: then 4 scan columns make one column here.
A prototype: tried on one work only (元懷墓誌, 15 x 20 in strips of 5).
"""
import sys

import cv2
import numpy as np

import page
import store
from page import mm

if len(sys.argv) < 4:
    sys.exit(__doc__)
stem = sys.argv[1]
columns, rows, *strip = map(int, sys.argv[2:])
strip = strip[0] if strip else rows
MARGIN = mm(8)       # most printers cannot print closer to the edge than about 5 mm
GAP = mm(.8)         # least white between neighbouring characters
TONE = 190           # 0 black - 255 white: the page is written on directly, so ink must stand out over it. Raise for lighter

characters = store.read(stem)[1]
width, height = (page.WIDTH - 2 * MARGIN) / columns, (page.HEIGHT - 2 * MARGIN) / rows
boxes = []
for c in characters:
    ys, xs = np.nonzero(c.canvas < 128)
    boxes.append((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
boxes = np.array(boxes)
# One scale for all, so that small characters stay small as on the stone. The 90th percentile sets it: the few widest ones are
# shrunk to fit their square instead of making all the others smaller.
fits = np.minimum((width - GAP) / (boxes[:, 2] - boxes[:, 0]), (height - GAP) / (boxes[:, 3] - boxes[:, 1]))
common_scale = np.percentile(fits, 10)
scales = np.minimum(common_scale, fits)

in_panel = {}
for p, c, _ in (c.key for c in characters):
    in_panel[p] = max(in_panel.get(p, 0), c + 1)
before = {p: sum(n for q, n in in_panel.items() if q < p) for p in in_panel}

sheet, _ = page.new()
used = set()
for c, (x0, y0, x1, y1), k in zip(characters, boxes, scales):
    p, column, row = c.key     # place by key, never by counting: empty squares show up only as a jump in the row number
    i = (before[p] + column) * strip + row
    if row >= strip or i >= columns * rows or i in used:
        sys.exit(f'character {c.key} has no place on a grid of {columns} x {rows} in strips of {strip}')
    used.add(i)
    rim = 8          # white around the ink so that its smooth edge is not cut
    image = 255 - np.pad(255 - c.canvas, rim)[y0:y1 + 2 * rim, x0:x1 + 2 * rim]
    image = cv2.resize(image, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    image = (255 - (255 - image.astype(np.float32)) * (255 - TONE) / 255).astype(np.uint8)
    x, y = page.WIDTH - MARGIN - (i // rows + .5) * width, MARGIN + (i % rows + .5) * height
    page.put(sheet, image, int(x - image.shape[1] / 2), int(y - image.shape[0] / 2))
print(f'{len(characters)} characters, {(fits < common_scale).sum()} shrunk to fit, {columns * rows - len(used)} empty squares')
page.save([lambda: sheet], f'{store.WORKSPACE}/works/{stem}/{stem}_trace.pdf')
