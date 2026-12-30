"""view: the panels in reading order, for reading the text off them into texts.py. For cutfix.py use the sheets of cut.py."""
import cv2

import sheets
from common import load, read_image, settings, source

panels = load('panels')
pictures = []
for number, (work, file, (x0, y0, x1, y1)) in enumerate(panels):
    image = read_image(source(file))[y0:y1, x0:x1]
    grid = settings(number, panels)['grid']
    # Without a grid the rows are unknown here, so go by the shape: a panel six times as high as wide is a long single column.
    parts = sheets.parts_for(grid[1]) if grid else max(1, round((y1 - y0) / (x1 - x0) / 6))
    height = sheets.HEIGHT * parts
    image = cv2.resize(image, (int(image.shape[1] * height / image.shape[0]), height), interpolation=cv2.INTER_AREA)
    image = cv2.convertScaleAbs(image, alpha=1.25)
    cv2.putText(image, str(number), (4, 30), 0, 1, (0, 0, 255), 3)
    pictures += [(number, part) for part in sheets.slices(image, parts)]
sheets.write(pictures, 'view')
