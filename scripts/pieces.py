"""pieces                      pieces*.png: every character with its separate pieces numbered. Run after auto.
                            black = main piece, coloured = kept, pale red = removed by auto
pieces 23.7.3:4,5 0.0.2:1   switch those pieces: a kept one goes to drop.txt, a removed one to add.txt. Then run auto again.

Quicker than measuring boxes for cutout.txt, which is only needed for dirt that touches a stroke. The numbers are those of the last
pieces*.png, and any auto can change them, so the sheets must be made again before switching more (checked below). The .txt files
store places, not numbers, so what is in them stays valid.
"""
import os
import sys

import cv2
import numpy as np
from scipy import ndimage

from common import CANVAS, MARGIN, UNIT, by_hand, dump, load, parse_key, pool, tiles

COLOURS = [(200, 90, 0), (0, 140, 0), (190, 0, 190), (0, 120, 220), (150, 120, 0)]
AUTO, CHARS = {}, {}


def numbered(key, size):
    """A picture of the character with numbered pieces, and {number: (x, y, kept)}."""
    result, before = AUTO[key], CHARS[key]
    image = np.full((CANVAS, CANVAS, 3), 255, np.uint8)
    image[result < 200] = 0
    found, labels = {}, []
    for kept, ink in ((True, result < 200), (False, (before < 200) & (result >= 200))):
        pieces, count = ndimage.label(ink, np.ones((3, 3)))
        area = np.bincount(pieces.ravel(), minlength=count + 1)
        area[0] = 0
        main = area.argmax() if kept else 0
        middle = ndimage.center_of_mass(ink, pieces, range(1, count + 1))
        for i, (where, (y, x)) in enumerate(zip(ndimage.find_objects(pieces), middle), 1):
            if i == main or area[i] < (30 if kept else 120):     # the thin rim auto leaves around a removed piece is not a piece
                continue
            number = len(found) + 1
            colour = COLOURS[number % 5] if kept else (190, 190, 255)
            image[where][pieces[where] == i] = colour
            found[number] = (x, y, kept)
            labels.append((number, where[1].stop, where[0].start, colour if kept else (60, 60, 255)))
    image = cv2.resize(image, (size, size), interpolation=cv2.INTER_AREA)
    f = size / CANVAS
    for number, x, y, colour in labels:
        cv2.putText(image, str(number), (int(min(x * f, size - 14)), int(max(y * f + 4, 10))), 0, .36, colour, 1, cv2.LINE_AA)
    image[-1] = image[:, -1] = (200, 200, 200)
    cv2.putText(image, '%d.%d.%d' % key, (2, size - 4), 0, .34, (0, 130, 0), 1, cv2.LINE_AA)
    return image, found


def read():
    AUTO.update(load('auto'))
    CHARS.update(load('chars'))


def sheet_tile(key):
    return numbered(key, 180)


def covers(entry, key, x, y):
    """Is the piece centred at x, y meant by this line of a .txt file?"""
    name, x0, y0, x1, y1 = entry.split()
    return parse_key(name) == key and float(x0) <= x <= float(x1) and float(y0) <= y <= float(y1)


def switch(orders):
    if os.path.getmtime('auto.pkl') > os.path.getmtime('pieces.pkl'):
        raise SystemExit('auto has run since the last pieces*.png, so the numbers may have changed: run pieces and look again')
    known = load('pieces')
    lines, points = {'drop': [], 'add': []}, {'drop': [], 'add': []}
    for order in orders:
        key, numbers = order.split(':')
        for number in map(int, numbers.split(',')):
            if number not in known[parse_key(key)]:
                raise SystemExit(f'{key} has no piece {number}; nothing was changed')
            x, y, kept = known[parse_key(key)][number]
            x, y, to = (x - MARGIN) / UNIT, (y - MARGIN) / UNIT, 'drop' if kept else 'add'
            points[to].append((parse_key(key), x, y))
            lines[to].append(f'{key} {x - .6:.1f} {y - .6:.1f} {x + .6:.1f} {y + .6:.1f}')
    for name, opposite in (('drop', 'add'), ('add', 'drop')):
        path = by_hand(name + '.txt')
        before = [entry.strip() for entry in open(path).read().replace('\n', ';').split(';')] if os.path.exists(path) else []
        # an earlier decision the other way round has to go: auto looks at drop.txt first, so a dropped piece could never come back
        after = [entry for entry in before if entry and not any(covers(entry, *point) for point in points[opposite])] + lines[name]
        if after != before:
            open(path, 'w').write(''.join(entry + '\n' for entry in after))
    print(f"{len(lines['drop'])} to drop, {len(lines['add'])} to bring back; now run: auto")


if __name__ == '__main__':
    if len(sys.argv) > 1:
        switch(sys.argv[1:])
    else:
        read()
        with pool() as workers:
            results = workers.map(sheet_tile, list(AUTO), 20)
        dump({key: found for key, (_, found) in zip(AUTO, results)}, 'pieces')
        tiles([image for image, _ in results], 8, 6, 'pieces')
        print(len(results), 'characters,', sum(len(found) for _, found in results), 'separate pieces')
