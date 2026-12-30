"""upscale: enlarge the cleaned panels four times with Real-ESRGAN. Slow (6-20 s a panel on a card from 2016), so only panels whose
cleaned image changed since last time are done: upscaled/<panel>.src.png keeps the input each finished panel was made from.
"""
import filecmp
import glob
import os
import shutil
import subprocess
import time

TOOL = os.environ['CALLIGRAPHY_TOOLS'] + '/esrgan'
CARD = os.environ.get('CALLIGRAPHY_GPU', '0')     # number of the graphics card

os.makedirs('upscaled', exist_ok=True)
todo = []
for src in sorted(glob.glob('clean/*.png')):
    done = 'upscaled/' + os.path.basename(src)
    kept = done[:-4] + '.src.png'
    if not (os.path.exists(done) and os.path.exists(kept) and filecmp.cmp(src, kept, shallow=False)):
        todo.append((src, done, kept))
print(len(todo), 'panels to do', flush=True)

for src, done, kept in todo:     # one after another: two at once on one card is slower, or runs out of memory
    part = done[:-4] + '.part.png'
    command = [TOOL + '/realesrgan-ncnn-vulkan', '-i', src, '-o', part, '-n', 'realesrgan-x4plus', '-m', TOOL + '/models', '-g', CARD, '-t', '256']
    for attempt in range(3):     # the graphics driver now and then refuses to open the device; a moment later it works
        run = subprocess.run(command, capture_output=True, text=True)
        if run.returncode == 0 and os.path.exists(part) and os.path.getsize(part):
            break
        time.sleep(5)
    else:
        raise SystemExit(f'{src}: the upscaler failed\n{run.stderr[-1500:]}')
    os.replace(part, done)
    shutil.copy(src, kept)
