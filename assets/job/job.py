# One batch of works: the scans and every setting that depends on them. All settings, their defaults and what they are for: common.py.
# A finished example: examples/lingfeijing.

# (work, file in works/) or (work, file, (x0, y0, x1, y1)), in reading order. Panels are numbered in this order, and texts.py, cutfix.py
# and the .txt files all use those numbers, so an image added or removed later shifts every number after it: append new ones at the end.
SRC = [('a', f'題名/source/{i:02d}.jpg') for i in range(1, 11)]

WORKS = {
    'a': dict(
        title='題名', stem='題名', label='題', note='題名（作者，某年）',
        ink=False,           # True for ink on paper
        whole=False,         # True if each image is nothing but writing
        # grid=(5, 9),       # columns, rows, if the characters stand in regular squares; then also loss=26
        # strict=(.5, .8, .25),   # for a sharp scan with solid white strokes
        shrink=1,            # so that a character is 60-190 px high
        canvas=1.,           # then: 100 / height of a character in px
    ),
}
