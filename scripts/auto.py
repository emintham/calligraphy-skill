"""auto: drop dirt by rule, then apply the decisions made by eye. Read every auto*.png: removed pieces are red.

Size alone does not work as a rule: it deleted real dots of 之 玄 灬 氵. So a piece is judged by where it lies: outside the body of
the character and not close to it, or a cut-off bit of a neighbour at the edge of the box. A wrong removal is easy to miss.

The .txt files in the job folder hold the decisions made by eye. Each line (or part between ;) is `panel.column.row x0 y0 x1 y1` in
the units of a tile, 0-100. Values may go outside 0-100: the canvas reaches 18 units past the tile on every side, and dirt there is
invisible on auto*.png but pushes the character off centre in print, so run edge as well.
    drop.txt    remove every piece centred in this box      (both written by pieces.py)
    add.txt     keep every piece centred in this box
    cutout.txt  erase the box itself, for dirt that touches a stroke
"""
import os

import cv2
import numpy as np
from scipy import ndimage

from common import CANVAS, MARGIN, UNIT, by_hand, dump, load, parse_key, pool, settings, tiles

PANELS = load('panels')
BOX, CENTRE = (load('cut')[k] for k in ('box', 'centre'))
CHARS = load('chars')
cv2.setNumThreads(1)


def boxes(name):
    found = {}
    text = open(by_hand(name)).read() if os.path.exists(by_hand(name)) else ''
    for line in text.replace('\n', ';').split(';'):
        if line.strip():
            key, *numbers = line.split()
            found.setdefault(parse_key(key), []).append([float(v) * UNIT + MARGIN for v in numbers])
    return found


ADD, DROP, CUTOUT = boxes('add.txt'), boxes('drop.txt'), boxes('cutout.txt')
within = lambda x, y, places: any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in places)


def dirt(number, key, pieces, count):
    """Numbers of the pieces to remove."""
    s = settings(number, PANELS)
    dot = s['ask']
    x0, y0, x1, y1 = (np.clip(v, 0, CANVAS) for v in (np.array(BOX[key]) - np.r_[CENTRE[key], CENTRE[key]]) * 2 + CANVAS / 2)
    area = np.bincount(pieces.ravel(), minlength=count + 1)
    area[0] = 0
    where = [None] + ndimage.find_objects(pieces)
    middle = [None] + ndimage.center_of_mass(pieces > 0, pieces, range(1, count + 1))
    main = area.argmax()

    # the body: the largest piece, and every other large one near the middle of the box
    body = [i for i in range(1, count + 1) if i == main or (
        area[i] >= dot * 1.3 and abs(middle[i][1] - CANVAS / 2) < .36 * (x1 - x0) and where[i][0].start > y0 + 2 and where[i][0].stop < y1 - 2)]
    left, top = min(where[i][1].start for i in body), min(where[i][0].start for i in body)
    right, bottom = max(where[i][1].stop for i in body), max(where[i][0].stop for i in body)
    distance = cv2.distanceTransform((~np.isin(pieces, body)).astype(np.uint8), cv2.DIST_L2, 5)

    drop = []
    for i in range(1, count + 1):
        y, x = middle[i]
        rows, columns = where[i]
        if within(x, y, DROP.get(key, [])):
            drop.append(i)
            continue
        if within(x, y, ADD.get(key, [])):
            continue     # before every rule: a decision made by eye wins (the long top strokes of 霜 and 天 look like edge lines)
        if columns.stop - columns.start > 280 and rows.stop - rows.start < 40 and (y < 195 or y > CANVAS - 150):
            drop.append(i)     # edge line of the rubbing
            continue
        if i in body:
            continue
        if s['grid'] and area[i] >= .45 * dot and x0 + .17 * (x1 - x0) < x < x1 - .17 * (x1 - x0) and y0 + .13 * (y1 - y0) < y < y1 - .13 * (y1 - y0):
            continue     # well inside its square a piece is a dot or part of a broken stroke; dirt sits on the borders
        gap = distance[pieces == i].min()
        inside = left - 6 <= x <= right + 6 and top - 6 <= y <= bottom + 6
        cut_off = rows.start <= y0 + 2 or rows.stop >= y1 - 2
        at_side = columns.start <= x0 + 3 or columns.stop >= x1 - 3
        if s['streaky']:     # trust only pieces inside the body, or close above or below it
            near = left - 2 <= x <= right + 2 and top - 34 <= y <= bottom + 30 and gap < 26
            good = (inside or near) and area[i] >= .24 * dot and not (cut_off and gap > 9)
            good = good or (area[i] >= 1.6 * dot and gap < 20 and not at_side)
        else:                # clean pages: a small piece near the character is a real dot
            good = not (area[i] < (.2 if inside else .28) * dot or gap > (60 if inside else 34)
                        or (cut_off and gap > 9 and area[i] < 3 * dot) or (at_side and gap > 16 and area[i] < 2 * dot))
        if not good:
            drop.append(i)
    return drop


def one(item):
    key, canvas = item
    canvas = canvas.copy()
    for x0, y0, x1, y1 in CUTOUT.get(key, []):     # max: a negative index would count from the far side and erase nothing
        canvas[max(int(y0), 0):max(int(y1), 0), max(int(x0), 0):max(int(x1), 0)] = 255
    pieces, count = ndimage.label(canvas < 200, np.ones((3, 3)))
    if count == 0:
        return key, canvas, canvas * 0
    gone = np.isin(pieces, dirt(key[0], key, pieces, count))
    kept = cv2.dilate((~gone & (pieces > 0)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    result = canvas.copy()
    result[cv2.dilate(gone.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0] = 255     # with its soft rim,
    result = np.where(kept, canvas, result)                                            # but not the rim of a stroke beside it
    result[gone] = 255
    return key, result, (gone * 255).astype(np.uint8)


def tile(key, result, gone):
    small = lambda a: cv2.resize(a[MARGIN:-MARGIN, MARGIN:-MARGIN], (100, 100), interpolation=cv2.INTER_AREA)
    image = cv2.cvtColor(small(result), cv2.COLOR_GRAY2BGR)
    red = small(gone)[..., None] / 255.
    image = (image * (1 - red) + np.array([80, 80, 255]) * red).astype(np.uint8)
    image[-1] = image[:, -1] = (235, 200, 160)
    cv2.putText(image, '%d.%d.%d' % key, (2, 98), 0, .27, (0, 130, 0), 1, cv2.LINE_AA)
    return image


if __name__ == '__main__':
    with pool() as workers:
        results = workers.map(one, CHARS.items(), 40)
    dump({key: result for key, result, _ in results}, 'auto')
    print(len(results), 'characters,', sum(gone.any() for *_, gone in results), 'of them with something removed')
    tiles([tile(*r) for r in results], 15, 11, 'auto')
