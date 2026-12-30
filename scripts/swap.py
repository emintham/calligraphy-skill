"""swap STEM KEY KEY ...: replace damaged characters of this job with those of another finished version of the same work.

For places that are torn, inked over or under a seal in this rubbing and whole in the other. Only sensible between rubbings of one
stone, where the shapes belong together. Run after auto; then export and save again. STEM must have chars/<STEM>.npz and its study
PDF, from which the photograph is taken, so that original and cleaned stay a true pair.

Writes swap/<key>.png and swap/<key>_photo.png in the job folder (delete the two files to undo) and build/swap_check.png: photograph,
the other version's character, this job's own. If the other version is damaged there too, leave the character marked in bad.txt.
"""
import difflib
import os
import sys

import cv2
import numpy as np
import pypdfium2

import page
import store
from common import CANVAS, by_hand, load, parse_key, settings
from page import Study, cell

if len(sys.argv) < 3:
    sys.exit(__doc__)
stem, *words = sys.argv[1:]
cut, canvases = load('cut'), load('auto')
work = settings(parse_key(words[0])[0])['stem']
here = [k for k in sorted(canvases) if settings(k[0])['stem'] == work and cut['text'][k[0]][k[1]][k[2]] != '〻']
other = store.read(stem)[1]
there = [(i, c) for i, c in enumerate(other) if c.ch != '〻']      # i counts repeat marks too, as the study PDF does
text = ''.join(cut['text'][p][c][r] for p, c, r in here)
pairs = {}
for i, j, n in difflib.SequenceMatcher(None, text, ''.join(c.ch for _, c in there), False).get_matching_blocks():
    pairs.update({here[i + k]: there[j + k] for k in range(n)})

document = pypdfium2.PdfDocument(f'{store.WORKSPACE}/works/{stem}/{stem}_study_side_by_side.pdf')
os.makedirs(by_hand('swap'), exist_ok=True)
rows = []
for word in words:
    key = parse_key(word)
    if key not in pairs:
        sys.exit(f'{word}: no matching place in {stem}')
    i, c = pairs[key]
    crop = settings(key[0])['crop']
    f = c.crop / crop      # the versions may show different crops of the canvas: keep the printed size
    shift = np.float32([[f, 0, CANVAS / 2 * (1 - f)], [0, f, CANVAS / 2 * (1 - f)]])
    canvas = cv2.warpAffine(c.canvas, shift, (CANVAS, CANVAS), flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                            borderMode=cv2.BORDER_CONSTANT, borderValue=255)
    embedded = next(document[i // Study.PER].get_objects(filter=(pypdfium2.raw.FPDF_PAGEOBJ_IMAGE,)))
    sheet = np.array(embedded.get_bitmap().to_pil().convert('L'))
    x, y = Study.place(i % Study.PER)
    photo = sheet[y + 3:y + Study.SQUARE - 3, x + 3:x + Study.SQUARE - 3]      # inside the frame line
    cv2.imwrite(by_hand(f'swap/{word}.png'), canvas)
    cv2.imwrite(by_hand(f'swap/{word}_photo.png'), photo)
    show = [cv2.resize(photo, (240, 240), interpolation=cv2.INTER_AREA)]
    show += [cell(page.as_float(a), 240, crop)[0] for a in (canvas, canvases[key])]
    row = np.hstack(show)
    cv2.putText(row, word, (3, 236), 0, .45, 90, 1, cv2.LINE_AA)
    rows.append(row)
    print(word, c.ch, '(marked damaged there too)' if c.bad else '')
rows += [np.full_like(rows[0], 255)] * (-len(rows) % 2)
cv2.imwrite('swap_check.png', np.vstack([np.hstack(rows[i:i + 2]) for i in range(0, len(rows), 2)]))
