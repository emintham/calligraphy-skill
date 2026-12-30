"""straighten: level one whole ruled sheet, such as an uncut rubbing of an epitaph, so that all its squares are of one size. Run once, before panels.

Why: the squares fitted by grid.py may follow a line by at most a fifth of a square, and on a sheet that was photographed or mounted slightly
crooked the rows drift by up to half of one from side to side. A tall sheet whose columns bend needs strips.py instead.

In job.py (px of the scan), beside SRC, which then lists the results:
    STRAIGHTEN = [dict(
        image='元珍墓誌/source/kyoto_nan0147x.png',   # in works/
        out='元珍墓誌/source/sheet.png',
        grid=(25, 27),                                # columns, rows: count the empty squares too
        size=116,                                     # px per square in the result: as in the scan, neither enlarged nor reduced
        corners=((2965, 240), (265, 250), (262, 3230), (2965, 3230)))]
corners = the centres of the four corner squares: top right, top left, bottom left, bottom right, also where a square is empty. By eye, right to
about a quarter of a square: from there they are moved until the borders between the squares cross the least writing.

Look at straighten*.png in build/: every character must sit inside its square. Good settings afterwards: whole=True, grid=(columns, rows).
"""
import cv2
import numpy as np
from scipy.optimize import minimize

from common import read_image, source
from job import STRAIGHTEN

EDGE = .15           # of a square, kept around the ruled area
SMALL = 24           # px per square while searching: enough to see which way is better, and quick


def transform(columns, rows, corners, size):
    """From px of the result to px of the scan."""
    at = lambda c, r: ((c + .5 + EDGE) * size, (r + .5 + EDGE) * size)
    flat = np.float32([at(columns - 1, 0), at(0, 0), at(0, rows - 1), at(columns - 1, rows - 1)])
    return cv2.getPerspectiveTransform(flat, np.float32(corners))


def level(image, columns, rows, corners, size, how):
    shape = int((columns + 2 * EDGE) * size), int((rows + 2 * EDGE) * size)
    return cv2.warpPerspective(image, transform(columns, rows, corners, size), shape, flags=how | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


def writing(gray, size):
    """Brighter than the ground, and neither as thin as ruled lines nor as wide as losses."""
    disc = lambda part: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(part * size) | 1,) * 2)
    thick = cv2.morphologyEx(gray, cv2.MORPH_OPEN, disc(.04))
    return cv2.GaussianBlur(np.clip(thick - cv2.morphologyEx(thick, cv2.MORPH_OPEN, disc(.26)), 0, None), (0, 0), .05 * size)


def on_borders(moved, ink, columns, rows, corners):
    a = level(ink, columns, rows, corners + np.float32(moved).reshape(4, 2), SMALL, cv2.INTER_LINEAR)
    lines = lambda count, back: (round(EDGE * SMALL) + SMALL * (np.arange(1, count) - back)).astype(int)
    return a[lines(rows, 0)].mean() + a[:, lines(columns, 0)].mean() - .3 * (a[lines(rows, .5)].mean() + a[:, lines(columns, .5)].mean())


for number, s in enumerate(STRAIGHTEN):
    scan = read_image(source(s['image']))
    (columns, rows), size, corners = s['grid'], s['size'], np.float32(s['corners'])
    ink = writing(scan[:, :, 1].astype(np.float32), size)
    # three starts, because the search stops at the nearest good place
    starts = [np.tile(start, 4) * size for start in ((0., 0.), (0., .15), (.15, 0.))]
    found = min((minimize(on_borders, start, args=(ink, columns, rows, corners), method='Powell', bounds=[(-.4 * size, .4 * size)] * 8,
                          options=dict(xtol=.5, ftol=1e-4)) for start in starts), key=lambda r: r.fun)
    sheet = level(scan, columns, rows, corners + np.float32(found.x).reshape(4, 2), size, cv2.INTER_CUBIC)
    cv2.imwrite(source(s['out']), sheet)
    for c in range(columns + 1):
        cv2.line(sheet, (int((EDGE + c) * size), 0), (int((EDGE + c) * size), sheet.shape[0]), (0, 170, 255), 2)
    for r in range(rows + 1):
        cv2.line(sheet, (0, int((EDGE + r) * size)), (sheet.shape[1], int((EDGE + r) * size)), (0, 170, 255), 2)
    cv2.imwrite(f'straighten{number}.png', cv2.resize(sheet, None, fx=1500 / max(sheet.shape), fy=1500 / max(sheet.shape), interpolation=cv2.INTER_AREA))
    print(s['out'], f'{sheet.shape[1]} x {sheet.shape[0]}, corners moved', found.x.round().astype(int).tolist())
