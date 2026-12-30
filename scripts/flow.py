"""Smooth along the strokes, never across them. Keep it light: smooth(image, 4, 4) only calms the edge. Stronger settings, or a
second pass, round off the brush tips and bring back the bubbly look that made the first sheets unusable.
"""
import ctypes
import os

import cv2
import numpy as np

_library = ctypes.CDLL(os.environ['CALLIGRAPHY_TOOLS'] + '/flow.so')     # compiled by setup.sh, for this processor only
_floats = np.ctypeslib.ndpointer(np.float32, flags='C')
_library.flow.argtypes = [_floats] * 4 + [np.ctypeslib.ndpointer(np.uint8, flags='C'), ctypes.c_int, ctypes.c_int, ctypes.c_float, _floats]
_library.flow.restype = None


def smooth(image, width, length):
    """image: float32, dark strokes on white. width: how wide an area sets the direction; length: how far to average along it."""
    a = np.ascontiguousarray(image, np.float32)
    blurred = cv2.GaussianBlur(a, (0, 0), 2.5)
    gx, gy = cv2.Sobel(blurred, cv2.CV_32F, 1, 0), cv2.Sobel(blurred, cv2.CV_32F, 0, 1)
    A, B, C = (cv2.GaussianBlur(z, (0, 0), width) for z in (gx * gx, gx * gy, gy * gy))
    angle = .5 * np.arctan2(2 * B, A - C) + np.pi / 2
    tx, ty = np.cos(angle).astype(np.float32), np.sin(angle).astype(np.float32)
    coherence = (np.sqrt((A - C) ** 2 + 4 * B * B) / (A + C + 1e-3)).astype(np.float32)
    near = cv2.dilate((a < a.max() - 1).astype(np.uint8), np.ones((25, 25), np.uint8))
    out = np.empty_like(a)
    _library.flow(a, tx, ty, coherence, near, *a.shape, length, out)
    return out
