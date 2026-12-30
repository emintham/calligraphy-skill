"""cut: split each panel into columns and each column into its known number of characters.

Knowing the text in advance is what makes this work. Columns are found by k-means on the ink profile, and the cuts in a column by
dynamic programming: they prefer empty rows, and heights near the usual proportions. It still slips where characters touch, are
faint, or have damage between them, so look at every cut*.png and correct with cutfix.py. Works with a `grid` need no search.

The rulers on cut*.png are in the units of cutfix.py: px of each panel on its own, drawn 1300 high.
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw

import page
import sheets
from common import WORKS, dump, load, pool, settings, texts
from cutfix import COLUMNS, FIX
from sheets import HEIGHT

PANELS = load('panels')
CLEAN = load('clean')
TEXT = texts(PANELS)

# Height of a character relative to the average, for the ones written flat or tall.
FLAT = {'〻': .35, '一': .42, '二': .6, '日': .7, '曰': .6, '之': .8, '以': .75, '心': .65, '四': .75, '三': .75, '士': .85, '山': .75,
        '小': .8, '而': .85, '口': .7, '十': .85, '入': .8, '人': .85, '王': .85, '玉': .85, '五': .85, '于': .85, '七': .85, '大': .95,
        '下': .9, '不': .9}
TALL = '書繇臺靈養意量義慶寧懸憂鬱晝壽實寶嚴響謹歲舉薦管黃喜'
usual_height = lambda ch: FLAT.get(ch, 1.1 if ch in TALL else 1.)


def cut_squares(number, ink, scale):
    """Regular squares: only centre each character inside its own. Returns {(column, row): (centre, box)}."""
    height, width = ink.shape
    s, g = settings(number, PANELS), CLEAN[number][2]
    columns, rows = s['grid']
    px, py = g['px'], g['py']
    out = {}
    for c, text in enumerate(TEXT[number]):
        if len(text) > rows or c >= columns:
            raise SystemExit(f'panel {number}, column {c}: {len(text)} characters do not fit grid={s["grid"]}')
        i = columns - 1 - c     # the grid counts from the left
        borders = list(g['Y'][i])
        for q, y in FIX.get((number, c), {}).get('cut', {}).items():
            borders[q] = y * height / HEIGHT
        for r, ch in enumerate(text):
            if ch == '　':
                continue
            X = g['X'][r]
            x0, x1 = int(max(X[i] - .05 * px, 0)), int(min(X[i + 1] + .05 * px, width))
            y0, y1 = int(max(borders[r], 0)), int(min(borders[r + 1], height))
            ys, xs = np.nonzero(ink[y0:y1, int(X[i]):int(X[i + 1])])
            mx, my = (X[i] + X[i + 1]) / 2, (y0 + y1) / 2
            if len(xs) > 30:
                mx = np.clip((np.percentile(xs, 1) + np.percentile(xs, 99)) / 2 + int(X[i]), mx - .12 * px, mx + .12 * px)
                my = np.clip((np.percentile(ys, 1) + np.percentile(ys, 99)) / 2 + y0, my - .12 * py, my + .12 * py)
            out[c, r] = np.array([mx, my]) * scale, (x0 * scale, (y0 - 1) * scale, x1 * scale, (y1 + 1) * scale)
    return out


def column_centres(number, ink):
    height, width = ink.shape
    count = len(TEXT[number])
    if number in COLUMNS:
        return np.array(COLUMNS[number]) * height / HEIGHT
    profile = np.convolve(ink[int(.04 * height):int(.97 * height), 6:width - 6].sum(0).astype(float), np.ones(9) / 9, 'same')
    x = np.arange(len(profile)) + 6.
    centres = np.linspace(width * (1 - .5 / count), width * .5 / count, count)
    for _ in range(40):
        nearest = abs(x[:, None] - centres).argmin(1)
        centres = np.array([np.average(x[nearest == i], weights=profile[nearest == i] + 1e-6) for i in range(count)])
    return centres


def split_run(profile, start, end, text):
    """Borders of the characters of `text` between two heights of a column."""
    inked = np.nonzero(profile[start:end] > 2)[0]
    if not len(inked):
        raise SystemExit(f'no writing found for {text}: check the text, or give its place in cutfix.py')
    start, end = start + inked[0], start + inked[-1] + 1
    length, count = end - start, len(text)
    weight = np.array([usual_height(ch) for ch in text])
    expected = length * weight / weight.sum()
    crossing = np.r_[np.convolve(profile[start:end], np.ones(3) / 3, 'same'), 0]     # ink a cut at this height would cross
    cost = np.full((count + 1, length + 1), 1e18)
    came_from = np.zeros((count + 1, length + 1), int)
    cost[0, 0] = 0
    for i in range(1, count + 1):
        shortest, tallest = int(.5 * expected[i - 1]), int(1.7 * expected[i - 1])
        for y in range(shortest, length + 1):
            tops = np.arange(max(0, y - tallest), y - shortest + 1)
            q = cost[i - 1, tops] + (0 if i == count else crossing[y]) + 14 * ((y - tops) / expected[i - 1] - 1) ** 2
            j = q.argmin()
            cost[i, y], came_from[i, y] = q[j], tops[j]
    borders = [length]
    for i in range(count, 0, -1):
        borders.append(came_from[i, borders[-1]])
    return [start + y for y in borders[::-1]]


def cut_columns(number, ink, scale):
    height, width = ink.shape
    centres = column_centres(number, ink)
    pitch = abs(np.diff(centres)).mean() if len(centres) > 1 else .9 * width if settings(number, PANELS)['strip'] else 100
    out = {}
    for c, text in enumerate(TEXT[number]):
        x = centres[c]
        left, right = int(max(x - .56 * pitch, 0)), int(min(x + .56 * pitch, width))
        profile = ink[:, int(max(x - .36 * pitch, 0)):int(min(x + .36 * pitch, width))].sum(1).astype(float)
        fix = FIX.get((number, c), {})
        inked = np.nonzero(np.convolve(profile, np.ones(5), 'same') > 6)[0]
        if 'y' in fix:
            top, bottom = (int(y * height / HEIGHT) for y in fix['y'])
        elif len(inked):
            top, bottom = int(inked[0]), int(inked[-1] + 1)
        else:
            raise SystemExit(f'panel {number}, column {c}: no writing found')
        runs = [(text, top, bottom)]
        if '/' in text:
            if 'gap' not in fix:
                raise SystemExit(f"panel {number}, column {c}: the text has a gap (/), so cutfix.py needs FIX[{number}, {c}]['gap']")
            above, below = text.split('/')
            gap0, gap1 = (int(y * height / HEIGHT) for y in fix['gap'])
            runs = [(above, top, gap0), (below, gap1, bottom)]
        first = 0
        for run, y0, y1 in runs:
            borders = split_run(profile, y0, y1, run)
            for i, y in fix.get('cut', {}).items():
                if first <= i <= first + len(run):
                    borders[i - first] = int(y * height / HEIGHT)
            for i in range(len(run)):
                ys, xs = np.nonzero(ink[borders[i]:borders[i + 1], left:right])
                cx = np.clip(np.median(xs) + left if len(xs) else x, x - .15 * pitch, x + .15 * pitch)
                out[c, first + i] = (np.array([cx, (borders[i] + borders[i + 1]) / 2]) * scale,
                                     (left * scale, (borders[i] - 1) * scale, right * scale, (borders[i + 1] + 1) * scale))
            first += len(run)
    return out


def drawing(number, boxes, scale):
    """The panel with its cuts, the typed character at each one, and rulers. As slices for a sheet."""
    dark = 255 - CLEAN[number][0]
    parts = sheets.parts_for(max(map(len, TEXT[number])))
    z = HEIGHT * parts / dark.shape[0]
    image = cv2.resize(dark, (int(dark.shape[1] * z), HEIGHT * parts), interpolation=cv2.INTER_AREA)
    image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    font, small = page.label_font(24), page.label_font(12)
    typed = Image.new('RGB', image.shape[1::-1], 'white')     # colours in OpenCV's order, blue first
    d = ImageDraw.Draw(typed)
    for (c, r), (_, box) in boxes.items():
        x0, y0, x1, y1 = (int(v / scale * z) for v in box)
        d.rectangle((x0, y0, x1, y1), outline=(0, 0, 255) if c % 2 else (0, 140, 0))
        d.text((x0 + 3, y0 + 1), str(r), font=small, fill=(200, 60, 0))
        d.text((x0 + 3, y0 + 12), page.show(TEXT[number][c].replace('/', '')[r]), font=font, fill=(60, 150, 255))
    image = np.minimum(image, np.array(typed))     # behind the strokes: on top, it hides what has to be judged
    out = []
    for i, part in enumerate(sheets.slices(image, parts)):
        framed = cv2.copyMakeBorder(part, 18, 0, 34, 0, cv2.BORDER_CONSTANT, value=(225, 240, 240))
        for v in range(0, HEIGHT, 50):
            y, x = v * parts - i * HEIGHT, v * parts
            if 0 <= y < HEIGHT:
                cv2.line(framed, (26, y + 18), (34, y + 18), (0, 0, 0), 1)
                if v % 100 == 0:
                    cv2.putText(framed, str(v), (0, y + 22), 0, .33, (0, 0, 0), 1, cv2.LINE_AA)
            if x < part.shape[1]:
                cv2.line(framed, (x + 34, 12), (x + 34, 18), (0, 0, 0), 1)
                if v % 100 == 0:
                    cv2.putText(framed, str(v), (x + 37, 12), 0, .33, (0, 0, 0), 1, cv2.LINE_AA)
        cv2.putText(framed, str(number), (40, 18 + HEIGHT - 6), 0, 1, (0, 0, 255), 3)
        out.append((number, framed))
    return out


def one(number):
    ink = CLEAN[number][0] > 90
    s = settings(number, PANELS)
    scale = s['canvas'] * 2     # everything after this step is in px of the doubled photograph
    boxes = (cut_squares if s['grid'] else cut_columns)(number, ink, scale)
    return boxes, drawing(number, boxes, scale)


if __name__ == '__main__':
    with pool() as workers:
        results = workers.map(one, range(len(PANELS)), chunksize=1)
    centre, box = {}, {}
    for number, (boxes, _) in enumerate(results):
        for (c, r), (middle, edges) in boxes.items():
            centre[number, c, r], box[number, c, r] = middle, edges
    plain = [[t.replace('/', '') for t in columns] for columns in TEXT]
    count = {w: sum(len(t.replace('　', '')) for i, columns in enumerate(plain) if PANELS[i][0] == w for t in columns) for w in WORKS}
    assert len(centre) == sum(count.values())
    print('characters:', count)
    photo = {}
    for number, (_, grey, _) in enumerate(CLEAN):
        scale = settings(number, PANELS)['canvas'] * 2
        photo[number] = cv2.resize(grey, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    dump(dict(text=plain, photo=photo, centre=centre, box=box), 'cut')
    sheets.write([item for _, pictures in results for item in pictures], 'cut')
