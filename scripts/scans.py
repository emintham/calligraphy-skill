"""scans OUT.png FILE[:x0,y0,x1,y1] FILE[:x0,y0,x1,y1] ...

Candidate scans side by side at one height. Give the box of the SAME few characters in each, so that they are compared at equal
character size; judged at a glance or by file size, the better scan is easily turned down. Without a box the whole
image is shown, which is only good for finding the box. Each is labelled with its name and the size of the box in px of the scan.
"""
import os
import sys

import cv2
import numpy as np

HEIGHT = 1000
out, *files = sys.argv[1:] or sys.exit(__doc__)
views = []
for word in files:
    name, _, box = word.rpartition(':') if not os.path.exists(word) else (word, '', '')
    image = cv2.imread(name)
    if image is None:
        sys.exit(f'cannot read {name}')
    if box:
        x0, y0, x1, y1 = map(int, box.split(','))
        image = image[y0:y1, x0:x1]
    h, w = image.shape[:2]
    way = cv2.INTER_AREA if h > HEIGHT else cv2.INTER_CUBIC
    view = cv2.resize(image, (round(w * HEIGHT / h), HEIGHT), interpolation=way)
    view = cv2.copyMakeBorder(view, 26, 0, 0, 10, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    # the image number stands for the file: OpenCV cannot write Chinese names
    print(len(views), name, f'{w} x {h} px')
    cv2.putText(view, f'{len(views)}: {w} x {h}', (3, 19), 0, .6, (0, 0, 255), 1, cv2.LINE_AA)
    views.append(view)
cv2.imwrite(out, np.hstack(views))
