#!/usr/bin/env bash
# Import frames exported from Figma (File → Export, PNG/JPG) and rebuild the site.
# Usage: scripts/import-exports.sh <folder-with-exports>
# Figma names exports after the layer, e.g. "Velora@2x.png", "image 1729.png".
set -euo pipefail
SRC=${1:?usage: import-exports.sh <folder>}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

# Figma frame name -> case-study folder
declare -A CASES=(
  ["Velora"]=velora ["ReGen-X"]=regen-x ["Puresail"]=puresail
  ["ZGuard"]=zguard ["Mentorship"]=mentorship ["Organicity"]=organicity
  ["Graphic design"]=graphic ["Packaging"]=packaging
  ["Journey Joy"]=journeyjoy ["Brew Buddy"]=brewbuddy
  ["Levique"]=levique ["PETZero"]=petzero ["Frosting Fantasy"]=frosting
)
# Figma image layer name -> cover image
declare -A COVERS=(
  ["image 1729"]=velora ["image 1732"]=regen-x ["image 1733"]=puresail
  ["image 1739"]=mentorship ["image 1740"]=zguard ["image 1741"]=organicity
)

shopt -s nullglob nocaseglob
found=0
for f in "$SRC"/*.png "$SRC"/*.jpg "$SRC"/*.jpeg; do
  base=$(basename "$f"); name=${base%.*}; name=${name%@*}     # strip extension and @2x
  if [[ -n "${CASES[$name]:-}" ]]; then
    c=${CASES[$name]}
    rm -rf "assets/case/$c"
    scripts/slice.sh "$f" "assets/case/$c" "$c" >/dev/null
    echo "case study  $name -> assets/case/$c ($(ls assets/case/$c | wc -l) slices)"
    found=$((found+1))
  elif [[ -n "${COVERS[$name]:-}" ]]; then
    c=${COVERS[$name]}
    ffmpeg -loglevel error -y -i "$f" -vf "scale='min(598,iw)':-2:flags=lanczos" -c:v libwebp -quality 88 "assets/img/cover-$c.webp"
    echo "cover       $name -> assets/img/cover-$c.webp"
    found=$((found+1))
  else
    echo "skipped     $base (unknown layer name)"
  fi
done
[[ $found -gt 0 ]] || { echo "No recognised exports found in $SRC"; exit 1; }
python3 scripts/build.py
