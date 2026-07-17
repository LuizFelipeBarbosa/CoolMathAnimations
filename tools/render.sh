#!/usr/bin/env bash
# Render a scene.
#
#   tools/render.sh three_distributions             # draft (480p15), fast
#   tools/render.sh three_distributions final       # 1080p60, opens on TTY, checks 60s cap
#   tools/render.sh three_distributions final open  # 1080p60, always opens, checks 60s cap
#
# The scene file is scenes/<name>/<name>.py; the scene class is discovered
# from it.
set -euo pipefail
cd "$(dirname "$0")/.."

name=${1:?usage: tools/render.sh <scene-file-stem> [draft|final] [open]}
mode=${2:-draft}
file="scenes/${name}/${name}.py"
[[ -f $file ]] || { echo "no such scene file: $file"; exit 1; }

# The scene class = the class that subclasses BrandScene or BrandShortScene.
scene=$(grep -oE '^class ([A-Za-z0-9_]+)\((BrandScene|BrandShortScene)\)' "$file" \
        | head -1 | sed -E 's/^class ([A-Za-z0-9_]+).*/\1/')
[[ -n $scene ]] || { echo "no BrandScene/BrandShortScene subclass found in $file"; exit 1; }

if [[ $mode == final ]]; then
  echo "rendering $scene @ 1080p60 ..."
  if [[ -t 1 || ${3:-} == open ]]; then
    uv run manim -pqh "$file" "$scene"
  else
    uv run manim -qh "$file" "$scene"
  fi

  nullglob_was_set=false
  if shopt -q nullglob; then
    nullglob_was_set=true
  fi
  shopt -s nullglob
  videos=(media/videos/"$name"/*/*.mp4)
  if ! $nullglob_was_set; then
    shopt -u nullglob
  fi

  rendered=
  for video in "${videos[@]}"; do
    if [[ $video == *_vo.mp4 ]]; then
      continue
    fi
    if [[ -z $rendered || $video -nt $rendered ]]; then
      rendered=$video
    fi
  done
  [[ -n $rendered ]] || { echo "no rendered mp4 found under media/videos/$name" >&2; exit 1; }

  echo "$rendered"
  raw_duration=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$rendered")
  duration=$(LC_NUMERIC=C awk -v duration="$raw_duration" 'BEGIN { printf "%.1f", duration }')
  echo "duration: ${duration}s"
  if LC_NUMERIC=C awk -v duration="$raw_duration" 'BEGIN { exit !(duration > 60.0) }'; then
    echo "WARNING: ${duration}s exceeds the 60s platform cap — cut waits and re-render"
    exit 3
  elif LC_NUMERIC=C awk -v duration="$raw_duration" 'BEGIN { exit !(duration < 45.0) }'; then
    echo "note: ${duration}s is under the 45s target"
  fi
else
  echo "rendering $scene @ 480p15 (draft) ..."
  uv run manim -ql "$file" "$scene"
fi
