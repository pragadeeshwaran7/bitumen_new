#!/usr/bin/env bash
# Usage: slice.sh <input-image> <out-dir> <name> [width] [slice-height]
# Scales a tall Figma export to web width and cuts it into WebP slices.
set -euo pipefail
in=$1; out=$2; name=$3; W=${4:-1600}; SH=${5:-1400}
mkdir -p "$out"
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
ffmpeg -loglevel error -y -i "$in" -vf "scale=${W}:-2:flags=lanczos,format=rgb24" "$tmp/full.png"
H=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$tmp/full.png")
count=$(( (H + SH - 1) / SH )); EH=$(( (H + count - 1) / count ))
n=0; y=0
while [ "$y" -lt "$H" ]; do
  h=$(( H - y < EH ? H - y : EH ))
  n=$((n+1))
  ffmpeg -loglevel error -y -i "$tmp/full.png" -vf "crop=${W}:${h}:0:${y}" -c:v libwebp -quality 82 "$out/${name}-$(printf %02d $n).webp"
  echo "${name}-$(printf %02d $n).webp ${W}x${h}"
  y=$((y+EH))
done
