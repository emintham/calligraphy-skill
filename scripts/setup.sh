#!/bin/sh
# setup.sh: install what the scripts need, once per computer, into $CALLIGRAPHY_TOOLS (default ~/.cache/calligraphy-skill).
# Nothing is written into the skill folder itself, so it can be read-only or shared. Everything here can be deleted and made again.
#
#   venv/       Python packages (requirements.txt)
#   esrgan/     the Real-ESRGAN upscaler, https://github.com/xinntao/Real-ESRGAN (BSD licence), only its x4plus model
#   flow.so     flow.c compiled for this computer's processor
#
# Must already be there: python3 with venv, curl, a C compiler, a graphics card with a Vulkan driver, and the font Noto Serif CJK
# (Debian/Ubuntu: fonts-noto-cjk). Tested on Linux with an NVIDIA card. The macOS branch below has never been run.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
TOOLS=${CALLIGRAPHY_TOOLS:-${XDG_CACHE_HOME:-$HOME/.cache}/calligraphy-skill}
mkdir -p "$TOOLS"

echo "== Python packages"
[ -x "$TOOLS/venv/bin/python" ] || python3 -m venv "$TOOLS/venv"
"$TOOLS/venv/bin/pip" install -q -r "$HERE/requirements.txt"

echo "== flow.so"
${CC:-cc} -O3 -march=native -ffast-math -shared -fPIC "$HERE/flow.c" -o "$TOOLS/flow.so" -lm

echo "== upscaler"
if [ ! -x "$TOOLS/esrgan/realesrgan-ncnn-vulkan" ]; then
  case $(uname -s) in
    Linux)  ZIP=realesrgan-ncnn-vulkan-20220424-ubuntu.zip; SUM=e5aa6eb131234b87c0c51f82b89390f5e3e642b7b70f2b9bbe95b6a285a40c96;;
    Darwin) ZIP=realesrgan-ncnn-vulkan-20220424-macos.zip;  SUM=;;
    *) echo "no upscaler build known for $(uname -s)" >&2; exit 1;;
  esac
  curl -fL --progress-bar -o "$TOOLS/$ZIP" "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/$ZIP"
  "$TOOLS/venv/bin/python" -I - "$TOOLS/$ZIP" "$TOOLS/esrgan" "$SUM" <<'PY'
import hashlib, os, sys, zipfile
archive, target, expected = sys.argv[1:]
found = hashlib.sha256(open(archive, 'rb').read()).hexdigest()
if expected and found != expected:
    sys.exit(f'{archive}: checksum {found}, expected {expected}')
with zipfile.ZipFile(archive) as z:
    for name in z.namelist():
        if name.endswith(('realesrgan-ncnn-vulkan', 'realesrgan-x4plus.bin', 'realesrgan-x4plus.param')):
            out = os.path.join(target, 'models' if 'x4plus' in name else '', os.path.basename(name))
            os.makedirs(os.path.dirname(out), exist_ok=True)
            open(out, 'wb').write(z.read(name))
os.chmod(os.path.join(target, 'realesrgan-ncnn-vulkan'), 0o755)
PY
  rm "$TOOLS/$ZIP"
fi

echo "== label font"
PYTHONPATH="$HERE" "$TOOLS/venv/bin/python" -B -c 'import page; print(page.REGULAR)'
echo "ready: $TOOLS"
