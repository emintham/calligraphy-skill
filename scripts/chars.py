"""chars: one 680 px canvas per character, cut from the upscaled panels. The only change to the strokes is a very light smoothing
of the edge along them (flow.py). Pieces that belong to a neighbour are left out: those with less than an eighth of their area
inside the character's own box; pieces that straddle the border are cut at it.
"""
import cv2
import numpy as np
from scipy import ndimage

import flow
from common import CANVAS, dump, load, pool, read_image, settings

PANELS = load('panels')
CUT = load('cut')
cv2.setNumThreads(1)


def one(number):
    s = settings(number, PANELS)
    height, width = CUT['photo'][number].shape
    big = read_image(f'upscaled/{number:03d}.png', 0)
    big = cv2.resize(big, (width * 2, height * 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    big = cv2.GaussianBlur(big, (0, 0), s['edge'])
    out = []
    for key in [k for k in CUT['centre'] if k[0] == number]:
        x, y = CUT['centre'][key]
        shift = np.float32([[1, 0, x * 2 - CANVAS / 2], [0, 1, y * 2 - CANVAS / 2]])
        c = cv2.warpAffine(big, shift, (CANVAS, CANVAS), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=255)
        x0, y0, x1, y1 = (int(np.clip(round(v), 0, CANVAS)) for v in (np.array(CUT['box'][key]) - np.r_[x, y, x, y]) * 2 + CANVAS / 2)
        v = flow.smooth(c, 4, 4) / 255
        ink = v < .5
        own = np.zeros_like(ink)
        own[y0:y1, x0:x1] = 1
        pieces, count = ndimage.label(ink)
        area = np.bincount(pieces.ravel(), minlength=count + 1)
        inside = np.bincount(pieces.ravel(), own.ravel(), count + 1) / np.maximum(area, 1)
        large = area >= s['small']
        large[0] = False
        keep = (large & (inside > .75))[pieces] | ((large & (inside > .12) & (inside <= .75))[pieces] & own)
        pieces, count = ndimage.label(keep)     # again: cutting at the border may have left small ends
        area = np.bincount(pieces.ravel(), minlength=count + 1)
        keep &= (area >= s['small'])[pieces]
        rim = cv2.dilate(keep.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
        out.append((key, (np.where(rim, np.clip((v - .2) / .5, 0, 1), 1) * 255).astype(np.uint8)))
    return out


if __name__ == '__main__':
    with pool() as workers:
        done = dict(item for part in workers.imap(one, range(len(PANELS)), 1) for item in part)
    dump(done, 'chars')
    print(len(done), 'characters')
