"""beside               beside*.png: every character of the job, the photograph at the left and the result at the right. Run after auto.
beside 2 3.7 0.0.2   only these panels, columns or characters

For what auto*.png and pieces*.png cannot show: strokes that are MISSING. There a character that lost its pale strokes looks clean, and
passes as another one (歲 without its 山 was read over as 六). The typed character stands in the corner; compare all three.
Characters in bad.txt are left out.
"""
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

import pieces
from common import damaged, load, photo_square, tiles
from page import label_font

SIZE = 156     # px of one character; five pairs of these fill the 1,560 px at which an image is still shown unreduced

pieces.read()
cut = load('cut')
bad = damaged()
wanted = [tuple(map(int, word.split('.'))) for word in sys.argv[1:]] or [()]
font = label_font(20)
out = []
for key in pieces.AUTO:
    if key in bad or not any(key[:len(w)] == w for w in wanted):
        continue
    photo = 255 - cv2.cvtColor(photo_square(cut, key, SIZE), cv2.COLOR_GRAY2BGR)
    pair = np.hstack([photo, pieces.numbered(key, SIZE)[0]])
    pair[-1] = pair[:, -1] = 0
    image = Image.fromarray(pair)
    panel, column, row = key
    ImageDraw.Draw(image).text((2, -4), cut['text'][panel][column][row], fill=(0, 0, 230), font=font)
    out.append(np.array(image))
tiles(out, 5, 7, 'beside')
print(len(out), 'characters')
