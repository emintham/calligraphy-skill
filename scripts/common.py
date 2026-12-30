"""Settings, paths and small helpers shared by the steps of a job.

run.sh starts each step with the job folder on PYTHONPATH and <job>/build as the working directory, so `import job`,
`import texts` and `import cutfix` pick up the job being worked on.

A character is named by its key (panel, column, row), written 23.7.3 on the check sheets and in the .txt files. Panels are
numbered in the order of SRC, columns from right to left, rows from top to bottom, all from 0.
"""
import glob
import multiprocessing
import os
import pickle
import re

import cv2
import numpy as np

import job

WORKSPACE = os.environ['CALLIGRAPHY_WORKSPACE']
JOB = os.path.dirname(os.path.abspath(job.__file__))

# Every setting and its default. job.py names only what differs, per work, and `pages` changes a setting for single panels.
DEFAULTS = dict(
    # --- names
    title='',        # printed at the head of the PDF pages
    stem='',         # folder name in works/ and file name in chars/
    label='',        # one character, printed under each square of the radical book
    note='',         # the work's line on the index page of the radical book

    # --- what the scan is
    ink=False,       # True = dark ink on paper; False = a rubbing, light strokes on black
    whole=False,     # True = each image is one panel; False = find the black panels on an album page
    strip=False,     # True = each panel is a single column and nothing else, so its width gives the column width
    grid=None,       # (columns, rows): the characters stand in regular squares, because the stone is ruled or the album is mounted that way
    line=5,          # with grid: ruled lines are thinner than this, px. 0 = the squares are regular but there is no ruling to remove
    frame=True,      # with grid: erase everything outside the fitted squares. False where there is no ruling: a column that ends early can
                     # shift the fitted squares by a row, and this would then erase its first character
    pages={},        # {panel: {setting: value}}: other settings for single panels. Only the pages that change are upscaled again

    # --- cleaning (clean.py), in px of the scan after `shrink`
    shrink=1,        # scale the scan first; aim for characters of 60-190 px. On a printed halftone it also averages the printing dots
                     # away: at full size the upscaler turns those into beads along every stroke
    bg=91,           # odd: window for measuring the background, wider than any stroke. Too narrow and the middle of heavy characters
                     # counts as background and fades (敬 播 太 息). 0 = one level for the whole panel: for evenly lit strips whose
                     # strokes run into the edge
    smooth=.8,       # blur before upscaling. Keep it below 1 or strokes fatten
    grain=45,        # smallest piece kept, in square px. Too large and the small separate strokes of 鷹 源 榮 go with the dirt
    strict=(.38, .62, .14),   # levels as fractions of stroke brightness: where a piece ends, how bright its brightest point must be, what
                     # counts as black. The default suits soft scans with faint strokes. A sharp scan with solid white strokes takes
                     # (.5, .8, .25), which drops the grey ground texture in and around the characters
    even=None,       # with grid: brighten the paler characters to the page's level, at most this many times (1.8). For rubbings whose
                     # characters differ in brightness, where page-wide levels cut strokes out of the pale ones
    boost=[],        # [(x0, y0, x1, y1, factor)] in panel px: brighten single faint characters. Doing it page-wide fattens every other stroke
    shade=False,     # True = even out the shadows of a photographed page
    paper=None,      # blur for finding bare paper (losses, margins) beside SMALL characters, 5-7. On large ones it takes thick strokes
                     # for losses and cuts holes in them: use `loss` there
    loss=None,       # bright blobs wider than this are damage, not strokes, px (24-34; more if a heavy last stroke disappears)
    margin=None,     # grey level above which strips along the photo's edge are white page, not writing (150)
    stamp=None,      # (width, height) of a website address in the bottom right corner

    # --- characters (cut.py, chars.py, auto.py)
    canvas=1.,       # brings every work to one character size on the 680 px canvas, where a character should fill 300-440 px:
                     # about 100 / height of a character in px after `shrink`
    edge=1.,         # blur after upscaling
    small=300,       # square px on the canvas: anything smaller is always dirt
    ask=1300,        # square px on the canvas: about the size of a dot. auto.py judges smaller pieces by where they lie
    streaky=False,   # True = trust only pieces inside the body of a character, for torn or streaked sheets

    # --- pages
    cols=12,         # columns per overview page
    crop=440,        # canvas px shown in a practice square
    crops={},        # {(panel, column): crop}: exceptions, such as a date line written smaller
)

WORKS = {}
for _key, _own in job.WORKS.items():
    _unknown = (set(_own) | {k for page in _own.get('pages', {}).values() for k in page}) - set(DEFAULTS)
    if _unknown:
        raise SystemExit(f'job.py, work {_key}: unknown settings {sorted(_unknown)}')
    WORKS[_key] = DEFAULTS | _own

CANVAS = 680         # px, one character with its surroundings; 340 px of the doubled photograph
MARGIN = 90          # px of canvas outside the tiles of auto*.png
UNIT = (CANVAS - 2 * MARGIN) / 100   # canvas px per unit of the .txt files, where a tile is 0-100 wide and high


def source(name):
    return f'{WORKSPACE}/works/{name}'


def by_hand(name):
    return f'{JOB}/{name}'


def read_image(path, mode=cv2.IMREAD_COLOR):
    image = cv2.imread(path, mode)
    if image is None:
        raise SystemExit(f'cannot read {path}')
    return image


def load(name):
    """A result of an earlier step, from build/."""
    if not os.path.exists(name + '.pkl'):
        raise SystemExit(f'build/{name}.pkl is missing: run the step "{name}" first')
    return pickle.load(open(name + '.pkl', 'rb'))


def dump(value, name):
    pickle.dump(value, open(name + '.pkl', 'wb'))


def settings(panel, panels=None):
    work = (panels or load('panels'))[panel][0]
    return WORKS[work] | WORKS[work]['pages'].get(panel, {})


def pool():
    # fork, because the steps keep the panels as module globals and the workers read them without copying
    return multiprocessing.get_context('fork').Pool(max(1, min(7, (os.cpu_count() or 2) - 1)))


def parse_key(text):
    return tuple(map(int, text.split('.')))


def texts(panels):
    """The typed text: one list of columns per panel. A panel in texts.py may be a list, or one string with spaces between columns."""
    import texts as typed
    # split on ordinary spaces and line ends only: str.split() would also split at 　, which stands for an empty square
    out = [[c for c in re.split('[ \n]+', t) if c] if isinstance(t, str) else list(t) for t in typed.T]
    if len(out) != len(panels):
        raise SystemExit(f'texts.py has {len(out)} panels, the scans have {len(panels)} (see the list printed by "panels")')
    return out


def damaged():
    """Keys in bad.txt. They stay in the work, marked *, and stay out of the radical book: nobody should copy their shape."""
    path = by_hand('bad.txt')
    return {parse_key(k) for k in open(path).read().split()} if os.path.exists(path) else set()


def swaps():
    """{key: (canvas, photo square)}: characters taken from another version, made by swap.py.

    Applied at export and save, not in auto, so the check sheets keep showing this job's own result.
    A swapped character no longer counts as damaged.
    """
    files = [f for f in glob.glob(by_hand('swap/*.png')) if not f.endswith('_photo.png')]
    return {parse_key(os.path.basename(f)[:-4]): (read_image(f, 0), read_image(f[:-4] + '_photo.png', 0)) for f in files}


def photo_square(cut, key, size):
    """The photograph around a character, showing the same area as its canvas, strokes bright."""
    x, y = cut['centre'][key]
    s = CANVAS / 2 / size
    shift = np.float32([[s, 0, x - CANVAS / 4], [0, s, y - CANVAS / 4]])
    return cv2.warpAffine(cut['photo'][key[0]], shift, (size, size), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)


def tiles(images, columns, rows, name):
    """Write equal-sized images as sheets name0.png, name1.png ..."""
    per = columns * rows
    for n, first in enumerate(range(0, len(images), per)):
        part = images[first:first + per]
        part += [np.full_like(part[0], 255)] * (-len(part) % columns)
        cv2.imwrite(f'{name}{n:02d}.png', np.vstack([np.hstack(part[i:i + columns]) for i in range(0, len(part), columns)]))
