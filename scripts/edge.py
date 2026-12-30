"""edge: edge*.png, characters with pieces lying outside the area shown on auto*.png, which print but cannot be seen there.

Pieces in red are usually dirt or an end of a neighbour: remove them (pieces.py). Now and then one is a real long stroke.
"""
import cv2
import numpy as np
from scipy import ndimage

from common import CANVAS, load, pool, tiles

AUTO = load('auto')
SIZE = 110


def one(key):
    canvas = AUTO[key]
    pieces, count = ndimage.label(canvas < 200, np.ones((3, 3)))
    if count < 2:
        return None
    area = np.bincount(pieces.ravel())
    area[0] = 0
    middle = ndimage.center_of_mass(pieces > 0, pieces, range(1, count + 1))
    outside = [i for i, (y, x) in enumerate(middle, 1) if i != area.argmax() and not (100 <= x <= CANVAS - 100 and 100 <= y <= CANVAS - 100)]
    if not outside:
        return None
    image = cv2.cvtColor(cv2.resize(canvas, (SIZE, SIZE), interpolation=cv2.INTER_AREA), cv2.COLOR_GRAY2BGR)
    image[cv2.resize(np.isin(pieces, outside).astype(np.uint8) * 255, (SIZE, SIZE), interpolation=cv2.INTER_AREA) > 90] = (60, 60, 255)
    image[-1] = image[:, -1] = (230, 190, 150)
    cv2.putText(image, '%d.%d.%d' % key, (2, SIZE - 4), 0, .32, (0, 130, 0), 1, cv2.LINE_AA)
    return image


with pool() as workers:
    found = [image for image in workers.imap(one, list(AUTO), 20) if image is not None]
print(len(found), 'characters with pieces outside the overview')
if found:
    tiles(found, 13, 11, 'edge')
