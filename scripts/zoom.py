"""zoom 23.7.3 0.0.2 ...: zoom.png, the photograph of each character beside its numbered pieces, under a ruler. Run after auto.

The place to decide what is a stroke, and to read off boxes for cutout.txt: red lines are 0, 50 and 100, blue ones every 10.
After adding boxes run auto and zoom again; misreading by one line is easy.
"""
import sys

import cv2
import numpy as np

import pieces
from common import MARGIN, UNIT, load, parse_key, photo_square

SCALE = 2.5          # px per unit of the ruler
pieces.read()
cut = load('cut')
size = round(100 * SCALE + 2 * MARGIN / UNIT * SCALE)
out = []
for word in sys.argv[1:]:
    key = parse_key(word)
    if key not in pieces.AUTO:
        raise SystemExit(f'no character {word}')
    image, _ = pieces.numbered(key, size)
    start = MARGIN / UNIT * SCALE
    for v in range(0, 101, 10):
        colour = (0, 0, 255) if v % 50 == 0 else (255, 190, 120)
        at = round(start + v * SCALE)
        for line in (image[:, at], image[at]):
            line[(line > 235).all(1)] = colour     # behind the strokes, so that nothing small is hidden
    photo = cv2.cvtColor(photo_square(cut, key, size), cv2.COLOR_GRAY2BGR)
    pair = np.hstack([255 - photo, image])
    pair[-1] = pair[:, -1] = 0
    out.append(pair)
columns = min(2, len(out))
out += [np.full_like(out[0], 255)] * (-len(out) % columns)
cv2.imwrite('zoom.png', np.vstack([np.hstack(out[i:i + columns]) for i in range(0, len(out), columns)]))
print('build/zoom.png')
