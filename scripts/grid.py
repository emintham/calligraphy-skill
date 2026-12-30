"""Works written in regular squares: find the squares, and rub out the ruling. Used by clean.py and cut.py for works with `grid`.

The squares are found from where the writing is NOT (thick strokes only), because the ruling itself is broken or missing in places.
The ruling is then erased only where it is thin AND runs along a border between squares. A stroke is thicker than a ruled line, so
strokes that touch or cross the border survive. Never erase thin lines elsewhere: inside a square they are hairline strokes.

On an album mounted in strips the same method finds the joins of the strips, so an unruled work can have a grid too.
"""
import cv2
import numpy as np


def fit_borders(profile, count, length):
    """The evenly spaced borders of `count` squares that cross the least ink: positions and pitch."""
    p = np.convolve(profile, np.ones(7) / 7, 'same')
    q = np.r_[p, 0]
    best = (1e18,)
    for pitch in np.arange(.86 * length / count, 1.03 * length / count, .5):
        for start in np.arange(-.12 * pitch, max(length - count * pitch + .12 * pitch, -.12 * pitch + 1), 2):
            borders = np.clip(np.round(start + pitch * np.arange(count + 1)), 0, length).astype(int)
            middles = np.clip(np.round(start + pitch * (np.arange(count) + .5)), 0, length).astype(int)
            cost = q[borders].mean() - .25 * q[middles].mean() + .02 * p.mean() * abs(pitch * count / length - 1) * 10
            if cost < best[0]:
                best = (cost, start, pitch)
    return best[1] + best[2] * np.arange(count + 1), best[2]


def follow(profile, borders, pitch):
    """Move each border to the emptiest line close by, so that every column and row follows its own bends."""
    q = np.r_[np.convolve(profile, np.ones(5) / 5, 'same'), 0]
    out = []
    for b in borders:
        j = np.arange(int(b - .2 * pitch), int(b + .2 * pitch) + 1)
        j = j[(j >= 0) & (j < len(q))]
        out.append(float(j[(q[j] / pitch + 1.2 * ((j - b) / pitch) ** 2).argmin()]) if len(j) else float(np.clip(b, 0, len(q) - 1)))
    return out


def fit(ink, columns, rows):
    """Y[column] = its horizontal borders, X[row] = its vertical borders, columns counted from the LEFT here."""
    height, width = ink.shape
    thick = cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).astype(np.float32)
    ys, py = fit_borders(thick.sum(1), rows, height)
    xs, px = fit_borders(thick.sum(0), columns, width)
    cut = lambda v, end: int(np.clip(v, 0, end))
    Y = [follow(thick[:, cut(xs[i] + .08 * px, width):cut(xs[i + 1] - .08 * px, width)].sum(1), ys, py) for i in range(columns)]
    X = [follow(thick[cut(ys[j] + .08 * py, height):cut(ys[j + 1] - .08 * py, height)].sum(0), xs, px) for j in range(rows)]
    return dict(Y=Y, X=X, xs=xs, ys=ys, px=px, py=py)


def ruling(ink, squares, thick):
    """Mask of the ruled lines, `thick` px or thinner."""
    height, width = ink.shape
    out = np.zeros((height, width), np.uint8)
    directions = ((squares['Y'], squares['xs'], squares['py'], squares['px'], False),
                  (squares['X'], squares['ys'], squares['px'], squares['py'], True))
    for borders, lanes, pitch, along, turned in directions:
        a = ink.astype(np.uint8)
        a = a.T if turned else a
        found = np.zeros_like(a)
        h, w = a.shape
        thin = a & (1 - cv2.morphologyEx(a, cv2.MORPH_OPEN, np.ones((thick + 1, 1), np.uint8)))
        line = cv2.morphologyEx(cv2.dilate(thin, np.ones((3, 1), np.uint8)), cv2.MORPH_CLOSE, np.ones((1, 11), np.uint8))
        line = cv2.morphologyEx(line, cv2.MORPH_OPEN, np.ones((1, int(.16 * along)), np.uint8)) & thin
        for i, lane in enumerate(borders):
            x0, x1 = int(np.clip(lanes[i] - 3, 0, w)), int(np.clip(lanes[i + 1] + 3, 0, w))
            for y in lane:
                y0, y1 = int(max(y - .15 * pitch, 0)), int(max(y + .15 * pitch, 0))
                found[y0:y1, x0:x1] |= line[y0:y1, x0:x1]
        out |= found.T if turned else found
    return out > 0
