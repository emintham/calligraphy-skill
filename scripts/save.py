"""save: store the finished characters of every work of the job in chars/ (what is in the files: store.py)."""
import os

import numpy as np

import store
from common import WORKS, damaged, load, settings, swaps

panels, cut, canvases, taken = load('panels'), load('cut'), load('auto'), swaps()
canvases.update({key: canvas for key, (canvas, _) in taken.items()})
starred = damaged() - set(taken)
unknown = damaged() - set(canvases)
if unknown:
    print('bad.txt names characters that do not exist:', *('%d.%d.%d' % k for k in sorted(unknown)))
os.makedirs(f'{store.WORKSPACE}/chars', exist_ok=True)
for work, s in WORKS.items():
    keys = [(p, c, r) for p, texts in enumerate(cut['text']) if panels[p][0] == work
            for c, text in enumerate(texts) for r, ch in enumerate(text) if ch != '　']
    np.savez_compressed(
        store.path(s['stem']),
        keys=np.array(keys),
        ch=np.array([cut['text'][p][c][r] for p, c, r in keys]),
        bad=np.array([k in starred for k in keys]),
        crop=np.array([s['crops'].get(k[:2], settings(k[0], panels)['crop']) for k in keys]),
        z=np.stack([canvases[k] for k in keys]),
        title=s['title'], label=s['label'], note=s['note'])
    print(store.path(s['stem']), len(keys), 'characters,', sum(k in starred for k in keys), 'damaged')
