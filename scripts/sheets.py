"""Check sheets of whole panels, for view.py and cut.py: panels side by side in reading order, right to left.

A sheet is at most about 1,500 px wide and 1,300 high. Larger ones are scaled down when an image model opens them, and then
specks vanish and rulers are misread.
"""
import cv2
import numpy as np

HEIGHT = 1300        # coordinates in cutfix.py are px of a panel drawn this high, whatever its real size
WIDTH = 1500


def parts_for(rows):
    """A panel with many characters to a column is drawn larger and cut into this many parts, or they are too small to judge."""
    return max(1, -(-rows // 18))


def slices(image, parts):
    """Split a panel drawn parts * HEIGHT high, top part first."""
    return [image[i * HEIGHT:(i + 1) * HEIGHT] for i in range(parts)]


def write(images, name):
    """images: [(panel number, picture HEIGHT high)] in reading order."""
    rows, used = [[]], 0
    for number, image in images:
        if rows[-1] and used + image.shape[1] > WIDTH:
            rows.append([])
            used = 0
        rows[-1].append((number, image))
        used += image.shape[1] + 10
    for n, row in enumerate(rows):
        framed = [cv2.copyMakeBorder(image, 0, 0, 0, 10, cv2.BORDER_CONSTANT, value=(0, 0, 0)) for _, image in row]
        cv2.imwrite(f'{name}{n:02d}.png', np.hstack(framed[::-1]))
        print(f'{name}{n:02d}.png  panels, right to left:', *dict.fromkeys(number for number, _ in row))
