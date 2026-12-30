"""A4 pages at 600 dpi, shared by everything that prints. A page is an 8-bit grey PNG wrapped into the PDF by img2pdf, so nothing is
recompressed.
"""
import io
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import img2pdf
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont

DPI = 600
mm = lambda v: int(round(v * DPI / 25.4))
WIDTH, HEIGHT = mm(210), mm(297)


def _find_font():
    places = ['/usr/share/fonts/opentype/noto', '/usr/share/fonts/noto-cjk', '/usr/share/fonts/google-noto-serif-cjk-fonts',
              os.path.expanduser('~/Library/Fonts'), '/Library/Fonts', os.path.expanduser('~/.local/share/fonts')]
    for path in [os.environ.get('CALLIGRAPHY_FONT', '')] + [p + '/NotoSerifCJK-Regular.ttc' for p in places]:
        if os.path.exists(path):
            return path
    raise SystemExit('Noto Serif CJK not found: install it, or set CALLIGRAPHY_FONT to the full path of NotoSerifCJK-Regular.ttc')


REGULAR = _find_font()
BOLD = REGULAR.replace('Regular', 'Bold') if os.path.exists(REGULAR.replace('Regular', 'Bold')) else REGULAR
TRADITIONAL = 3 if REGULAR.endswith('.ttc') else 0      # the collection's fourth font has the Traditional Chinese forms
label_font = lambda px, path=REGULAR: ImageFont.truetype(path, px, index=TRADITIONAL)
font = lambda size, path=REGULAR: label_font(mm(size), path)     # size in mm

# Characters the font cannot draw (it prints an empty box), written as their parts instead. missing() finds them.
SHOW = {'𧵥': '⿰貝危'}
show = lambda ch: SHOW.get(ch, ch)


def as_float(canvas):
    return canvas.astype(np.float32) / 255


def missing(text):
    """Characters that would print as an empty box."""
    f = label_font(40)
    empty = bytes(f.getmask('\U0010fffe'))
    return ''.join(ch for ch in dict.fromkeys(text) if ch not in SHOW and bytes(f.getmask(ch)) == empty)


def cell(canvas, size, crop):
    """A character (canvas as floats, 0 = ink) in a square of `size` px, centred on its ink.

    crop is the width of canvas shown; it grows if a character is wider. Also returns (left, top, crop) as used.
    """
    ys, xs = np.nonzero(canvas < .5)
    cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
    crop = max(crop, 1.06 * max(np.ptp(xs), np.ptp(ys)))
    s = crop / size
    a = cv2.warpAffine(canvas, np.float32([[s, 0, cx - crop / 2], [0, s, cy - crop / 2]]), (size, size),
                       flags=(cv2.INTER_AREA if s > 1 else cv2.INTER_CUBIC) | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_CONSTANT, borderValue=1)
    if s < 1:
        a = np.clip((cv2.GaussianBlur(a, (0, 0), .5 / s) - .5) * 2.2 + .5, 0, 1)
    return (np.clip(a, 0, 1) * 255).astype(np.uint8), (cx - crop / 2, cy - crop / 2, crop)


def practice_square(d, x, y, s):
    """田 lines: a solid frame with a dashed cross."""
    d.rectangle((x, y, x + s, y + s), outline=170, width=3)
    for t in range(0, s, 48):
        d.line((x + t, y + s // 2, x + min(t + 24, s), y + s // 2), fill=210, width=3)
        d.line((x + s // 2, y + t, x + s // 2, y + min(t + 24, s)), fill=210, width=3)


def pair_frame(d, x, y, s):
    """Two squares side by side in one frame."""
    d.rectangle((x, y, x + 2 * s, y + s), outline=170, width=3)
    d.line((x + s, y, x + s, y + s), fill=170, width=3)


def put(page, image, x, y):
    """Darken, not paste, so that lines under a character stay visible."""
    box = (x, y, x + image.shape[1], y + image.shape[0])
    page.paste(ImageChops.darker(page.crop(box), Image.fromarray(image)), box)


def new():
    page = Image.new('L', (WIDTH, HEIGHT), 255)
    return page, ImageDraw.Draw(page)


def save(pages, path):
    """pages: functions that draw one page each, so that only a few are in memory at once."""
    def png(draw):
        out = io.BytesIO()
        draw().save(out, 'PNG', dpi=(DPI, DPI), compress_level=4)
        return out.getvalue()
    with ThreadPoolExecutor(5) as threads:
        images = list(threads.map(png, pages))
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    open(path, 'wb').write(img2pdf.convert(images))
    print(path, len(images), 'pages')


def heading(d, right, text):
    d.text((right, mm(17)), text, font=font(4), fill=90, anchor='rt')


PRACTICE = 20               # squares a page
PRACTICE_SQUARE = mm(43)


def practice(items, head):
    """A page of large squares, read like the original: downwards, columns from the right. items: [(canvas, crop, caption)]."""
    sheet, d = new()
    size = PRACTICE_SQUARE
    left = (WIDTH - 4 * size) // 2
    heading(d, WIDTH - left, head)
    for i, (canvas, crop, caption) in enumerate(items):
        x, y = left + (3 - i // 5) * size, mm(25) + (i % 5) * (size + mm(7))
        practice_square(d, x, y, size)
        d.text((x + size // 2, y + size + mm(3)), caption, font=font(4), fill=90, anchor='mm')
        put(sheet, cell(as_float(canvas), size, crop)[0], x, y)
    return sheet


def grouped(groups, across, square, gap, letters, top, finish, halves=False):
    """Squares under headings, for radicals and pick. groups: [(component, note, section, [(canvas, crop, caption)])].

    square, gap (below it, for the caption), letters (caption size) and top are in mm. finish(d, number, total) adds the page number.
    halves=True puts two groups that need no more than half the width side by side, which can move a short group ahead of longer ones.
    Returns (functions that draw a page each, the page on which each group starts).
    """
    size, row, head, top, bottom = mm(square), mm(square) + mm(gap), mm(11), mm(top), mm(281)
    left = (WIDTH - across * size) // 2
    layout, starts, y, free = [[]], [], top, None      # free: (page, height) of a half that is still empty
    for component, note, section, items in groups:
        short = halves and len(items) <= across // 2
        if short and free:
            number, at = free
            free = None
            starts.append(number + 1)
            layout[number] += [('head', at, across // 2, across // 2, component, note, section), ('row', at + head, across // 2, items)]
            continue
        if y + head + row > bottom:
            layout.append([])
            y = top
        starts.append(len(layout))
        if short:
            free = len(layout) - 1, y
        layout[-1].append(('head', y, 0, across // 2 if short else across, component, note, section))
        y += head
        for i in range(0, len(items), across):
            if y + row > bottom:
                layout.append([])
                layout[-1].append(('head', top, 0, across, component, note + '（續）', section))
                y = top + head
            layout[-1].append(('row', y, 0, items[i:i + across]))
            y += row
        y += mm(2)

    def draw(number):
        sheet, d = new()
        for kind, y, column, *what in layout[number]:
            x0 = left + column * size
            if halves:       # apart, so that two short groups do not read as one row
                x0 += mm(3) if column else -mm(3)
            if kind == 'head':
                columns, component, note, section = what
                d.text((x0, y + mm(9)), component, font=font(7.5, BOLD), fill=0, anchor='ls')
                width = d.textlength(component, font=font(7.5, BOLD))
                d.text((x0 + width + mm(3), y + mm(9)), note, font=font(3.8), fill=70, anchor='ls')
                d.text((x0 + columns * size + mm(6) * (halves and columns == across), y + mm(9)), section, font=font(3.2), fill=120, anchor='rs')
            else:
                for j, (canvas, crop, caption) in enumerate(what[0]):
                    x = x0 + j * size
                    practice_square(d, x, y, size)
                    put(sheet, cell(as_float(canvas), size, crop)[0], x, y)
                    d.text((x + size // 2, y + size + mm(letters * .75)), caption, font=font(letters), fill=90, anchor='mm')
        finish(d, number, len(layout))
        return sheet
    return [lambda i=i: draw(i) for i in range(len(layout))], starts


class Study:
    """Layout of the side-by-side pages: 32 pairs a page, in four columns from the right. swap.py reads photographs back from here."""
    PER, SQUARE, ROW = 32, mm(21.5), mm(30.5)
    LEFT, TOP = (WIDTH - 8 * mm(21.5) - 3 * mm(3)) // 2, mm(25)

    @classmethod
    def place(cls, i):
        return cls.LEFT + (3 - i // 8) * (2 * cls.SQUARE + mm(3)), cls.TOP + (i % 8) * cls.ROW
