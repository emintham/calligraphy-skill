#!/bin/sh
# run.sh is the only command you need. Run it from the workspace, the folder that holds jobs/, works/ and chars/.
#
#   run.sh new NAME                 make jobs/NAME from the template
#   run.sh jobs/NAME STEP...        run steps, in this order:
#       straighten                  only for one whole ruled sheet: make its squares level and equal (straighten.py)
#       strips                      only for one tall sheet whose columns bend: cut it into a strip per column (strips.py)
#       panels view                 find the writing on the scans; view*.png is for typing the text into texts.py
#       clean upscale cut           cut*.png: check every cut, correct in cutfix.py, repeat cut
#       chars auto pieces edge      auto*.png, pieces*.png, edge*.png: is anything kept that is dirt, or removed that is a stroke?
#       beside                      beside*.png, each character next to its photograph: has it lost a stroke?
#       export save                 PDFs and images into works/, finished characters into chars/
#     all  = panels clean upscale cut chars auto export save      redo = auto export save, after editing the .txt files
#   run.sh jobs/NAME pieces 23.7.3:4,5     switch pieces 4 and 5 of a character between kept and removed
#   run.sh jobs/NAME zoom 23.7.3 0.0.2     photo and pieces under a ruler: zoom.png
#   run.sh jobs/NAME swap STEM 2.1.1 ...   take damaged characters from another finished version of the work
#   run.sh scans|preview|compare|radicals|coverage|pick|trace|harvard|compress ...     tools that need no job; each explains itself at the top of its script
#
# Everything in between goes to jobs/NAME/build (often 1-3 GB). Once `save` has run, only further corrections to that job need it.
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
export CALLIGRAPHY_TOOLS="${CALLIGRAPHY_TOOLS:-${XDG_CACHE_HOME:-$HOME/.cache}/calligraphy-skill}"
# One thread per process: numpy and OpenCV threads times the worker processes made every step slower, not faster.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore
PYTHON=$CALLIGRAPHY_TOOLS/venv/bin/python
usage() { sed -n '2,/^# Everything/p' "$0" | sed 's/^# \{0,1\}//; $d'; exit 1; }
[ $# -ge 1 ] || usage
[ -x "$PYTHON" ] || { echo "first run $HERE/setup.sh" >&2; exit 1; }

case $1 in
  new)
    [ -n "$2" ] || usage
    [ ! -e "jobs/$2" ] || { echo "jobs/$2 already exists" >&2; exit 1; }
    mkdir -p jobs works chars; cp -r "$HERE/../assets/job" "jobs/$2"
    echo "jobs/$2: next, put the scans in works/<work>/source/ and fill in jobs/$2/job.py"; exit;;
  scans|preview|compare|radicals|coverage|pick|trace|harvard|compress)
    tool=$1; shift; export CALLIGRAPHY_WORKSPACE="$PWD" PYTHONPATH="$PWD:$HERE"; exec "$PYTHON" "$HERE/$tool.py" "$@";;
esac

[ -f "$1/job.py" ] || { echo "$1 is neither a job folder nor a tool" >&2; usage; }
JOB=$(cd "$1" && pwd); shift; [ $# -ge 1 ] || usage
export CALLIGRAPHY_WORKSPACE="$(dirname "$(dirname "$JOB")")" PYTHONPATH="$JOB:$HERE"
mkdir -p "$JOB/build"; cd "$JOB/build"

step() {
  echo "== $1"
  # A step first removes its own check images. Otherwise a failed run leaves the old ones, and they look like the new result.
  case $1 in straighten|view|cut|auto|pieces|beside|edge) rm -f "$1"*.png;; esac
  case $1 in
    straighten|strips|panels|view|clean|upscale|cut|chars|auto|pieces|beside|edge|export|save) "$PYTHON" "$HERE/$1.py";;
    *) echo "unknown step: $1" >&2; exit 1;;
  esac
}
case $1 in zoom|swap) tool=$1; shift; exec "$PYTHON" "$HERE/$tool.py" "$@";; esac
case $1:$2 in beside:[0-9]*) shift; rm -f beside*.png; exec "$PYTHON" "$HERE/beside.py" "$@";; esac
case $1:$2 in pieces:*:*) shift; exec "$PYTHON" "$HERE/pieces.py" "$@";; esac
for s in "$@"; do
  case $s in
    all)  for t in panels clean upscale cut chars auto export save; do step $t; done;;
    redo) for t in auto export save; do step $t; done;;
    *) step "$s";;
  esac
done
