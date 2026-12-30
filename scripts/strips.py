"""strips: cut one large sheet, an uncut rubbing of a whole stele, into an upright strip per column. Run once, before panels.

Why strips: the rows of such a sheet are not level (100 px higher at one side), so squares fitted across several columns cut through
characters, while each column alone is regular. The columns lean and bend, so give each one's centre at several heights, by eye.

In job.py (px of the sheet), beside SRC, which then lists the strips:
    STRIPS = dict(
        image='禮器碑/source/sheet.png',       # in works/
        out='禮器碑/source/col{:02d}.png',     # numbered from 1, right to left
        top=35, bottom=8505, width=262,
        heights=(150, 4300, 8370),              # where the centres below were read off
        centres=[(3742, 3782, 3782), ...],      # one entry per column, right to left
        backdrop=True)
backdrop=True paints whatever lies outside the sheet (neutral white, touching the image's edge; the paper itself is cream) in the dark
of the rubbing. Left white, it counts as ground when the background is measured, and the strokes nearest to it fade out.
Good settings for the strips: whole=True, grid=(1, rows), line=0, frame=False.
"""
import cv2
import numpy as np

from common import read_image, source
from job import STRIPS as S


def paint_backdrop(image):
    blue, green, red = (v.astype(int) for v in cv2.split(cv2.GaussianBlur(image, (0, 0), 2)))
    white = ((red - blue < 9) & (green > 205)).astype(np.uint8)
    white = cv2.morphologyEx(white, cv2.MORPH_OPEN, np.ones((13, 13), np.uint8))
    count, pieces, stats, _ = cv2.connectedComponentsWithStats(white)
    height, width = white.shape
    outside = [i for i in range(1, count) if stats[i, 0] == 0 or stats[i, 1] == 0 or stats[i, 0] + stats[i, 2] == width or stats[i, 1] + stats[i, 3] == height]
    mask = cv2.dilate(np.isin(pieces, outside).astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
    middle = image[height // 4:height * 3 // 4, width // 4:width * 3 // 4]
    image[mask] = np.median(middle.reshape(-1, 3), 0)


sheet = read_image(source(S['image']))
if S.get('backdrop'):
    paint_backdrop(sheet)
y = np.arange(S['top'], S['bottom'], dtype=np.float32)
for number, centre in enumerate(S['centres'], 1):
    x = np.interp(y, S['heights'], centre)[:, None] - S['width'] / 2 + np.arange(S['width'])[None]
    strip = cv2.remap(sheet, x.astype(np.float32), np.repeat(y[:, None], S['width'], 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(source(S['out'].format(number)), strip)
print(len(S['centres']), 'strips:', S['out'])
