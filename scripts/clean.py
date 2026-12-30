"""clean: remove the ground of the paper or stone before upscaling, because the upscaler sharpens stone grain into crisp specks.

Touch the strokes as little as possible: no filling, no local contrast, only a blur of less than a pixel. A heavier treatment
looked crisp but invented shapes, and came out harder to read than the photograph. What each setting is for: common.py.

Writes clean/<panel>.png (dark strokes on white, the upscaler's input) and clean.pkl.
"""
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from scipy import ndimage

import grid
from common import dump, load, read_image, settings, source

PANELS = load('panels')
ones = lambda n: np.ones((n, n), np.uint8)
disc = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))


def bright_strokes(path, ink):
    """Grey with bright strokes on dark, whatever the source.

    Rubbings use the green channel: collectors' red seals go dark there while gold or yellowed strokes stay bright.
    Ink on paper uses inverted red: red seals are as bright as the paper in that channel, so they vanish.
    """
    image = read_image(path)
    return 255 - image[:, :, 2] if ink else image[:, :, 1]


def stroke_level(a):
    """The brightness of a typical stroke: the scale for every threshold."""
    return np.percentile(a[a > np.percentile(a, 88)], 60)


def bare_paper(g, blur):
    """Losses and margins: bright areas far wider than a stroke. The dark specks on them are not writing either."""
    m = (cv2.GaussianBlur(g, (0, 0), blur) > 105).astype(np.uint8)
    return cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, ones(21)), ones(13)) > 0


def subtract_ground(g, s):
    height = g.shape[0]
    bare = bare_paper(g, s['paper']) if s['paper'] else np.zeros(g.shape, bool)
    v = g.copy()
    v[bare] = np.median(g[~bare])
    if s['bg']:
        ground = cv2.GaussianBlur(cv2.medianBlur(v.astype(np.uint8), s['bg']).astype(np.float32), (0, 0), 15)
    else:
        ground = np.full(v.shape, np.median(v), np.float32)
    a = np.clip(v - ground, 0, None)
    if not s['bg']:
        # With one level, light that falls off along a strip makes the characters at its dark end vanish:
        # bring the strokes to the same brightness all the way down.
        reach = int(.12 * height)
        at = np.arange(0, height, 8)
        level = np.array([np.percentile(a[max(y - reach, 0):y + reach], 97) for y in at])
        a *= (level.max() / np.maximum(np.interp(np.arange(height), at, level), 1))[:, None].astype(np.float32)
    if s['shade']:
        # A shadow at the page edge dims ground and strokes alike; without this the strokes there fade out.
        a *= np.clip(np.median(ground) / np.maximum(ground, 1), 1, 2.5)
    return a


def white_page(g, level):
    """Strips of white page along the edges of the photo: bright, touching the edge, long. The padding makes them count as wide."""
    m = (cv2.GaussianBlur(g, (0, 0), 1.5) > level).astype(np.uint8)
    m = cv2.copyMakeBorder(m, 60, 60, 60, 60, cv2.BORDER_CONSTANT, value=1)
    return cv2.dilate(cv2.morphologyEx(m, cv2.MORPH_OPEN, ones(61))[60:-60, 60:-60], ones(15)) > 0


def even_out(squares, blurred, level, most):
    """One factor per square, blended between squares, so that paler characters reach the page's level and no stroke changes shape."""
    height, width = blurred.shape
    xs, ys = squares['xs'], squares['ys']
    factor = np.ones((len(ys) - 1, len(xs) - 1), np.float32)
    for r in range(factor.shape[0]):
        for c in range(factor.shape[1]):
            square = blurred[max(int(ys[r]), 0):int(ys[r + 1]), max(int(xs[c]), 0):int(xs[c + 1])]
            if square.size:
                strokes = square[square > np.percentile(square, 88)]
                factor[r, c] = np.clip(level / max(np.percentile(strokes, 60) if strokes.size else level, 1), 1, most)
    at_y = np.interp(np.arange(height), (np.array(ys[:-1]) + np.array(ys[1:])) / 2, np.arange(factor.shape[0]))
    at_x = np.interp(np.arange(width), (np.array(xs[:-1]) + np.array(xs[1:])) / 2, np.arange(factor.shape[1]))
    return cv2.remap(factor, np.tile(at_x.astype(np.float32), (height, 1)),
                     np.tile(at_y.astype(np.float32)[:, None], (1, width)), cv2.INTER_LINEAR)


def clean(number):
    s = settings(number, PANELS)
    _, file, (x0, y0, x1, y1) = PANELS[number]
    g = bright_strokes(source(file), s['ink'])[y0:y1, x0:x1].astype(np.float32)
    if s['shrink'] != 1:
        g = cv2.resize(g, None, fx=s['shrink'], fy=s['shrink'], interpolation=cv2.INTER_AREA)
    height, width = g.shape
    a = subtract_ground(g, s)

    level = stroke_level(a)
    ink = cv2.GaussianBlur(a, (0, 0), 1) > .3 * level
    if s['grid']:
        a[:3] = a[-3:] = a[:, :3] = a[:, -3:] = 0
    if s['stamp']:
        a[-s['stamp'][1]:, -s['stamp'][0]:] = 0
    if s['margin']:
        a[white_page(g, s['margin'])] = 0
    if s['loss']:
        blobs = (cv2.GaussianBlur(a, (0, 0), 1.5) > .5 * level).astype(np.uint8)
        a[cv2.dilate(cv2.morphologyEx(blobs, cv2.MORPH_OPEN, disc(s['loss'])), ones(9)) > 0] = 0
        ink &= a > 0

    squares = None
    if s['grid']:
        squares = grid.fit(ink, *s['grid'])
        a[cv2.dilate(grid.ruling(ink, squares, s['line']).astype(np.uint8), ones(3)) > 0] = 0
        if s['frame']:     # nothing outside the ruled area is writing
            left, right = (int(v) for v in (squares['xs'][0] - .12 * squares['px'], squares['xs'][-1] + .12 * squares['px']))
            top, bottom = (int(v) for v in (squares['ys'][0] - .12 * squares['py'], squares['ys'][-1] + .12 * squares['py']))
            a[:max(top, 0)] = 0
            a[bottom:] = 0
            a[:, :max(left, 0)] = 0
            a[:, right:] = 0

    fine = cv2.GaussianBlur(a, (0, 0), s['smooth'])     # what is kept
    soft = cv2.GaussianBlur(a, (0, 0), 1.3)             # what decides
    level = stroke_level(soft)
    if s['even'] and squares:
        factor = even_out(squares, soft, level, s['even'])
        fine, soft = fine * factor, soft * factor
    for bx0, by0, bx1, by1, times in s['boost']:
        factor = np.zeros(a.shape, np.float32)
        factor[by0:by1, bx0:bx1] = times - 1
        factor = 1 + cv2.GaussianBlur(factor, (0, 0), 6)
        fine, soft = fine * factor, soft * factor

    outline, brightest, black = s['strict']
    pieces, count = ndimage.label(soft > outline * level, np.ones((3, 3)))
    area = np.bincount(pieces.ravel(), minlength=count + 1)
    peak = np.r_[0, ndimage.maximum(soft, pieces, range(1, count + 1))] / level
    keep = (area >= s['grain']) & (peak > brightest)
    keep[0] = False
    mask = cv2.GaussianBlur(cv2.dilate(keep[pieces].astype(np.uint8), disc(5)).astype(np.float32), (0, 0), .8)
    result = (np.clip((fine / level - black) / (.92 - black), 0, 1) * 255 * mask).astype(np.uint8)
    cv2.imwrite(f'clean/{number:03d}.png', 255 - result)
    return result, g.astype(np.uint8), squares


if __name__ == '__main__':
    os.makedirs('clean', exist_ok=True)
    with ThreadPoolExecutor(8) as threads:
        dump(list(threads.map(clean, range(len(PANELS)))), 'clean')
