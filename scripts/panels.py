"""panels: list the pieces of writing on the scans, in reading order (right leaf first).

SRC in job.py is a list of (work, file) or (work, file, (x0, y0, x1, y1)), the box in px of the image. A box by hand wins;
otherwise the whole image is one panel (`whole`), or the black panels of an album page are found here.
"""
import cv2
import numpy as np

from common import WORKS, dump, read_image, source
from job import SRC


def black_panels(image):
    dark = (cv2.GaussianBlur(image.max(2), (0, 0), 6) < 95).astype(np.uint8)
    dark = cv2.morphologyEx(dark, cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8))
    count, _, stats, _ = cv2.connectedComponentsWithStats(dark)
    found = [tuple(int(v) for v in stats[i, :4]) for i in range(1, count) if stats[i, 2] > 250 and stats[i, 3] > 700]
    return [(x, y, x + w, y + h) for x, y, w, h in sorted(found, key=lambda r: -r[0])]


panels = []
for work, file, *box in SRC:
    image = read_image(source(file))
    height, width = image.shape[:2]
    if box:
        boxes = [box[0]]
    elif WORKS[work]['whole']:
        boxes = [(0, 0, width, height)]
    else:
        boxes = black_panels(image)
        if not boxes:
            print(f'NO PANEL FOUND on {file}: give its box in SRC')
    panels += [(work, file, b) for b in boxes]

for number, panel in enumerate(panels):
    print(number, *panel)
dump(panels, 'panels')
