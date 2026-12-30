"""compress IN.pdf [OUT.pdf] [--under MB] [--dpi DPI] [--levels N]: shrink a generated PDF for sharing.

Defaults to writing <stem>_share.pdf beside IN.pdf (leaving the original untouched for printing and swap.py) under 25 MB.

Page PDFs from page.py are 600 dpi 8-bit grey lossless PNGs; study sheets run 30-95 MB because rubbing grain compresses poorly at
256 grey levels. Plain lossless recompression saves only ~3-5%, and JPEG at the same size rings along cleaned stroke edges. Rounding
to 32 grey levels with PNG RLE keeps full 600 dpi and sharp edges (max pixel difference <= 4/255, ~49 dB PSNR) while cutting study
PDFs nearly in half; if that is still over --under, compress steps down along LADDER (fewer levels, then lower dpi with INTER_AREA).
"""
import argparse
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import img2pdf
import numpy as np
import pypdfium2

LADDER = [
    (600, 32),      # full 600 dpi, <= 4/255 diff (~49 dB PSNR), ~47% smaller on study PDFs
    (600, 16),      # full 600 dpi, <= 8/255 diff (~43 dB PSNR), ~62% smaller
    (450, 32),
    (400, 32),
    (300, 32),
    (300, 16),
    (200, 16),      # fallback for 100+ page books such as radicals.pdf
]


def read_page(doc, index, fallback_dpi=600):
    """Extract the embedded raster losslessly if the page is a single image (as from img2pdf), else render it."""
    pg = doc[index]
    w_pt, h_pt = pg.get_size()
    objs = list(pg.get_objects(filter=(pypdfium2.raw.FPDF_PAGEOBJ_IMAGE,)))
    if len(objs) == 1:
        arr = np.array(objs[0].get_bitmap().to_pil().convert('L'))
    else:
        arr = np.array(pg.render(scale=fallback_dpi / 72.0).to_pil().convert('L'))
    return arr, (round(w_pt, 2), round(h_pt, 2))


def quant_lut(levels):
    if levels >= 256:
        return None
    v = np.arange(256, dtype=np.float32)
    return np.round(np.round(v * (levels - 1) / 255.0) * 255.0 / (levels - 1)).astype(np.uint8)


def encode_page(arr, size_pt, dpi, lut):
    w_pt, h_pt = size_pt
    src_dpi = round(arr.shape[1] * 72.0 / w_pt)
    out = arr
    if dpi < src_dpi:
        w = max(1, round(arr.shape[1] * dpi / src_dpi))
        h = max(1, round(arr.shape[0] * dpi / src_dpi))
        out = cv2.resize(out, (w, h), interpolation=cv2.INTER_AREA)
    if lut is not None:
        out = lut[out]
    ok, buf = cv2.imencode('.png', out, [cv2.IMWRITE_PNG_COMPRESSION, 9, cv2.IMWRITE_PNG_STRATEGY, cv2.IMWRITE_PNG_STRATEGY_RLE])
    if not ok:
        raise RuntimeError('PNG encoding failed')
    return buf.tobytes()


def encode_all(doc, n_pages, dpi, levels):
    lut = quant_lut(levels)
    pngs, size_pt = [], None
    with ThreadPoolExecutor(5) as threads:
        for start in range(0, n_pages, 5):      # keep only one batch of uncompressed pages in memory at once
            batch = [read_page(doc, i, fallback_dpi=dpi) for i in range(start, min(start + 5, n_pages))]
            size_pt = size_pt or batch[0][1]
            pngs.extend(threads.map(lambda item: encode_page(item[0], item[1], dpi, lut), batch))
    return img2pdf.convert(pngs, layout_fun=img2pdf.get_layout_fun(size_pt))


parser = argparse.ArgumentParser(usage=__doc__, add_help=False)
parser.add_argument('src')
parser.add_argument('out', nargs='?')
parser.add_argument('--under', type=float, default=25.0)
parser.add_argument('--dpi', type=int)
parser.add_argument('--levels', type=int)
a = parser.parse_args()

if not os.path.exists(a.src):
    raise SystemExit(f'{a.src}: not found')
if a.levels is not None and not 2 <= a.levels <= 256:
    raise SystemExit('--levels must be between 2 and 256')
if a.dpi is not None and a.dpi < 72:
    raise SystemExit('--dpi must be at least 72')

orig_bytes = os.path.getsize(a.src)
target_bytes = int(a.under * 1_000_000)      # decimal MB so the result fits both MB and MiB limits
forced = a.dpi is not None or a.levels is not None
if not forced and orig_bytes < target_bytes:
    print(f'{a.src}: already {orig_bytes / 1e6:.2f} MB (< {a.under:g} MB); pass --under, --dpi or --levels to compress anyway')
    raise SystemExit(0)

out_path = a.out or (a.src[:-4] + '_share.pdf' if a.src.lower().endswith('.pdf') else a.src + '_share.pdf')
if a.dpi is not None and a.levels is not None:
    rungs = [(a.dpi, a.levels)]
elif a.dpi is not None:
    rungs = [(a.dpi, lvl) for lvl in (32, 16, 8)]
elif a.levels is not None:
    rungs = [(dpi, a.levels) for dpi in (600, 450, 400, 300, 200)]
else:
    rungs = list(LADDER)

doc = pypdfium2.PdfDocument(a.src)
n_pages = len(doc)
if n_pages == 0:
    raise SystemExit(f'{a.src}: no pages')

# Probe up to 4 evenly spread pages to skip straight to the highest-quality rung likely to fit under target_bytes.
start_idx = 0
if len(rungs) > 1:
    sample_idx = sorted({0, n_pages // 3, 2 * n_pages // 3, n_pages - 1}) if n_pages > 4 else list(range(n_pages))
    sample = [read_page(doc, i) for i in sample_idx]
    for idx, (dpi, levels) in enumerate(rungs):
        lut = quant_lut(levels)
        with ThreadPoolExecutor(min(5, len(sample))) as threads:
            sizes = [len(b) for b in threads.map(lambda item: encode_page(item[0], item[1], dpi, lut), sample)]
        est = sum(sizes) / len(sizes) * n_pages
        if est < target_bytes * 0.96 or idx == len(rungs) - 1:
            start_idx = idx
            break

chosen, pdf_bytes = None, None
for dpi, levels in rungs[start_idx:]:
    pdf_bytes = encode_all(doc, n_pages, dpi, levels)
    chosen = (dpi, levels)
    if len(rungs) == 1 or len(pdf_bytes) < target_bytes:
        break

os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
tmp_path = out_path + '.tmp'
with open(tmp_path, 'wb') as f:
    f.write(pdf_bytes)
os.replace(tmp_path, out_path)

new_bytes = len(pdf_bytes)
pct = (1 - new_bytes / orig_bytes) * 100
status = '' if len(rungs) == 1 or new_bytes < target_bytes else f' (still >= {a.under:g} MB; try lower --dpi or --levels)'
print(f'{out_path}: {orig_bytes / 1e6:.2f} -> {new_bytes / 1e6:.2f} MB (-{pct:.1f}%), {n_pages} pages, {chosen[0]} dpi, {chosen[1]} levels{status}')
