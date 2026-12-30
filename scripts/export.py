"""export: the printable PDFs and single images of every work of the job, into works/<stem>/.

    <stem>_clean.pdf                  to print: the whole text first, then large practice squares
    <stem>_study_side_by_side.pdf     original beside cleaned, to check a doubtful stroke
    characters/, columns/             the same as images. Both folders are emptied first, because the numbering changes when the
                                      columns change: keep nothing else in them

export PART WORK makes one of them (clean, study or png); without arguments all are made, three at a time.
"""
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
from PIL import Image

import page
from common import CANVAS, WORKS, damaged, load, settings, source, swaps
from page import Study, as_float, cell, font, mm, put

if len(sys.argv) == 1:
    jobs = [(part, work) for work in WORKS for part in ('clean', 'study', 'png')]
    with ThreadPoolExecutor(3) as threads:
        codes = list(threads.map(lambda j: subprocess.run([sys.executable, __file__, *j]).returncode, jobs))
    sys.exit(max(codes))

part, work = sys.argv[1:]
s = WORKS[work]
panels, cut, canvases, taken = load('panels'), load('cut'), load('auto'), swaps()
canvases.update({key: canvas for key, (canvas, _) in taken.items()})
starred = damaged() - set(taken)
folder = source(s['stem'])
os.makedirs(folder, exist_ok=True)

columns = [[((p, c, r), ch) for r, ch in enumerate(text) if ch != '　']
           for p, texts in enumerate(cut['text']) if panels[p][0] == work for c, text in enumerate(texts)]
text = [(number, key, ch) for number, column in enumerate(columns, 1) for key, ch in column]
canvas = lambda key: as_float(canvases[key])
crop = lambda key: s['crops'].get(key[:2], settings(key[0], panels)['crop'])
caption = lambda key, ch: page.show(ch) + (' *' if key in starred else '')
pages = lambda count, per: range(-(-count // per))


def heading(shown, n, total):
    return f'{s["title"]}　第{shown[0][0]}至{shown[-1][0]}行　{n + 1} / {total}'


def overview(n):
    """The text as it stands in the original, column by column from the right."""
    sheet, _ = page.new()
    per = s['cols']
    size = min(mm(184) // per, mm(264) // max(map(len, columns)))
    right = (page.WIDTH + per * size) // 2
    for i, column in enumerate(columns[n * per:(n + 1) * per]):
        for r, (key, _) in enumerate(column):
            put(sheet, cell(canvas(key), size, s['crop'])[0], right - (i + 1) * size, mm(16) + r * size)
    return sheet


def practice(n):
    shown = text[n * page.PRACTICE:(n + 1) * page.PRACTICE]
    return page.practice([(canvases[key], crop(key), caption(key, ch)) for _, key, ch in shown], heading(shown, n, len(pages(len(text), page.PRACTICE))))


def photograph(key, view):
    """The original in exactly the frame of the cleaned character beside it."""
    if key in taken:
        return cv2.resize(taken[key][1], (Study.SQUARE, Study.SQUARE), interpolation=cv2.INTER_CUBIC)
    left, top, width = view
    x, y = cut['centre'][key]
    f = width / 2 / Study.SQUARE
    shift = np.float32([[f, 0, x - CANVAS / 4 + left / 2], [0, f, y - CANVAS / 4 + top / 2]])
    image = cv2.warpAffine(255 - cut['photo'][key[0]], shift, (Study.SQUARE, Study.SQUARE), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=255).astype(np.float32)
    dark, light = np.percentile(image, 3), np.percentile(image, 55)
    return (np.clip((image - dark) / (light - dark + 1), 0, 1) * 255).astype(np.uint8)


def study(n):
    sheet, d = page.new()
    shown = text[n * Study.PER:(n + 1) * Study.PER]
    size = Study.SQUARE
    page.heading(d, page.WIDTH - Study.LEFT, heading(shown, n, len(pages(len(text), Study.PER))))
    for i, (_, key, ch) in enumerate(shown):
        x, y = Study.place(i)
        image, view = cell(canvas(key), size, crop(key))
        put(sheet, photograph(key, view), x, y)
        put(sheet, image, x + size, y)
        page.pair_frame(d, x, y, size)
        d.text((x + size + size // 2, y + size + mm(2)), caption(key, ch), font=font(3.2), fill=90, anchor='mm')
    return sheet


def images(item):
    number, column = item
    squares = [cell(canvas(key), 600, crop(key))[0] for key, _ in column]
    for r, ((_, ch), square) in enumerate(zip(column, squares), 1):
        Image.fromarray(square).save(f'{folder}/characters/{number:02d}-{r:02d}_{ch}.png', dpi=(page.DPI, page.DPI))
    Image.fromarray(np.vstack(squares)).save(f'{folder}/columns/column{number:02d}.png', dpi=(page.DPI, page.DPI))


if part == 'clean':
    unknown = page.missing(''.join(ch for *_, ch in text))
    if unknown:
        print(f'{s["title"]}: the label font cannot draw {unknown}; add them to SHOW in page.py')
    page.save([lambda n=n: overview(n) for n in pages(len(columns), s['cols'])] + [lambda n=n: practice(n) for n in pages(len(text), page.PRACTICE)],
              f'{folder}/{s["stem"]}_clean.pdf')
elif part == 'study':
    page.save([lambda n=n: study(n) for n in pages(len(text), Study.PER)], f'{folder}/{s["stem"]}_study_side_by_side.pdf')
elif part == 'png':
    for name in ('characters', 'columns'):
        shutil.rmtree(f'{folder}/{name}', ignore_errors=True)
        os.makedirs(f'{folder}/{name}')
    with ThreadPoolExecutor(5) as threads:
        list(threads.map(images, enumerate(columns, 1)))
    print(f'{s["title"]}: {len(text)} characters in {len(columns)} columns')
