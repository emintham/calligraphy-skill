"""Finished characters, chars/<stem>.npz in the workspace: a few MB a work, and all that compare, radicals, trace and swap need.

    keys   panel, column, row            ch     the typed character          bad   damaged, kept out of the radical book
    crop   canvas px per square          z      N x 680 x 680, 0 = ink       title, label, note   from job.py
"""
import os
from collections import namedtuple

import numpy as np

WORKSPACE = os.environ['CALLIGRAPHY_WORKSPACE']
Character = namedtuple('Character', 'key ch canvas crop bad')


def path(stem):
    return f'{WORKSPACE}/chars/{stem}.npz'


def read(stem):
    """The work's names, and its characters in the order of the text. 〻 (repeat mark) is included."""
    if not os.path.exists(path(stem)):
        raise SystemExit(f'{path(stem)} is missing: finish that work first (step "save")')
    q = np.load(path(stem))
    names = {k: str(q[k]) if k in q.files else '' for k in ('title', 'label', 'note')}
    fields = [q[k] for k in ('keys', 'ch', 'z', 'crop', 'bad')]     # once: every q[...] unpacks the whole array again
    return names, [Character(tuple(map(int, k)), str(c), z, int(w), bool(b)) for k, c, z, w, b in zip(*fields)]


def labels(stem):
    """[(character, damaged)] only, which is quick. Same order as read()."""
    if not os.path.exists(path(stem)):
        raise SystemExit(f'{path(stem)} is missing. Finished works: {" ".join(finished()) or "none"}')
    q = np.load(path(stem))
    return list(zip(map(str, q['ch']), map(bool, q['bad'])))


def finished():
    folder = f'{WORKSPACE}/chars'
    return sorted(f[:-4] for f in os.listdir(folder) if f.endswith('.npz')) if os.path.isdir(folder) else []
