#!/bin/bash
# Rebuild the approved timeline in a new folder. No downloads or in-place renders.
set -euo pipefail
if [[ $# -lt 2 || $# -gt 3 || ! -d "$1" || -z "$2" ]]; then
  echo "Usage: bash replay.sh PATH_TO_V11 NEW_OUTPUT_DIRECTORY [extended|encore]" >&2
  exit 2
fi
export MENSAHE_CUT=${3:-extended}
case "$MENSAHE_CUT" in
  extended) title="Mula UniTeam hanggang Davao"; output=Mensahe-Extended.mp4 ;;
  encore) title="Encore"; output=Mensahe-Encore.mp4 ;;
  *) echo "Choose extended or encore" >&2; exit 2 ;;
esac
here=$(cd "$(dirname "$0")" && pwd -P)
export RECAP_MEDIA=$(cd "$1" && pwd -P)
export PYTHONDONTWRITEBYTECODE=1
python=${PYTHON:-"$RECAP_MEDIA/../../../.venv/bin/python"}
if [[ ! -x "$python" ]]; then python=python3; fi
python=$(command -v "$python")
if [[ "$python" != /* ]]; then python="$PWD/$python"; fi
for exe in ffmpeg ffprobe clang++; do command -v "$exe" >/dev/null; done
frames=$("$python" - "$here" <<'PY'
import sys
sys.path.insert(0, sys.argv[1])
from shots import L, MEDIA, N
inputs = {row[1] for row in L} | {"../v8/scratch/sienna0.m4a"}
missing = sorted(src for src in inputs if not (MEDIA/src).is_file())
if missing:
    sys.exit("Missing archive files relative to v11\n" + "\n".join(missing))
print(N)
PY
)
mkdir -- "$2"
cd -- "$2"
mkdir work
export TMPDIR="$PWD/work"
prefix=${CAIRO_PREFIX:-/opt/homebrew}
clang++ -std=c++17 -O3 -I"$prefix/include/cairo" -L"$prefix/lib" "$here/grade.cpp" -lcairo -o work/grade
"$python" -B "$here/mix.py"
"$python" -B "$here/shots.py" | work/grade "$frames" | \
  ffmpeg -loglevel error -nostdin -n -f rawvideo -pixel_format bgra -video_size 720x1280 \
  -framerate 30 -i - -i work/score.wav -vf 'scale=720:1280:out_color_matrix=bt709,format=yuv420p' \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:v libx264 -crf 18 -preset veryfast \
  -threads 5 -c:a aac -b:a 256k -movflags +faststart -metadata title="Mensahe • $title" work/test.mp4
mv work/test.mp4 "$output"
