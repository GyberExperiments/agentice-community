#!/usr/bin/env bash
# Product icon sizes from the single vector source brand/icon.svg.
#
#   brand/gen-icons.sh                 # render png/icon-<N>.png (16..1024) and icon.png (256); needs rsvg-convert or ImageMagick 7
#   brand/gen-icons.sh --check         # exit 1 if any committed PNG is missing or has the wrong size (no renderer needed)
#   brand/gen-icons.sh --icns OUT      # macOS: build OUT (.icns) from the committed PNGs with iconutil
#
# The PNGs are committed so the macOS builder needs no SVG renderer; re-run this script after editing icon.svg.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SIZES=(16 24 32 48 64 128 256 512 1024)

png_size() {  # prints "W H" from the IHDR chunk (bytes 16..23), no image tool needed
  od -An -tu1 -j16 -N8 "$1" | awk '{printf "%d %d\n", $1*16777216+$2*65536+$3*256+$4, $5*16777216+$6*65536+$7*256+$8}'
}

check() {
  local bad=0 n f
  for n in "${SIZES[@]}"; do
    f="$HERE/png/icon-$n.png"
    if [[ ! -s "$f" ]]; then echo "missing $f" >&2; bad=1; continue; fi
    [[ "$(png_size "$f")" == "$n $n" ]] || { echo "wrong size: $f is $(png_size "$f"), want $n $n" >&2; bad=1; }
  done
  cmp -s "$HERE/icon.png" "$HERE/png/icon-256.png" || { echo "brand/icon.png differs from png/icon-256.png" >&2; bad=1; }
  return "$bad"
}

render() {
  local n
  tmp="$(mktemp -d)"  # global: the EXIT trap runs after render() has returned
  trap 'rm -rf --one-file-system "$tmp"' EXIT
  for n in "${SIZES[@]}"; do
    if command -v rsvg-convert >/dev/null; then
      rsvg-convert -w "$n" -h "$n" -o "$tmp/icon-$n.png" "$HERE/icon.svg"
    elif command -v magick >/dev/null; then
      # Rasterise once per size at the target density (vector AA, no bitmap downscale); no date/time chunks.
      magick -background none -density "$(awk "BEGIN{print 72*$n/256}")" "$HERE/icon.svg" -resize "${n}x${n}!" \
        -strip -define png:exclude-chunks=date,time "png32:$tmp/icon-$n.png"
    else
      echo "need rsvg-convert or ImageMagick 7 (magick) to render icon.svg" >&2; return 1
    fi
  done
  mkdir -p "$HERE/png"
  for n in "${SIZES[@]}"; do mv "$tmp/icon-$n.png" "$HERE/png/icon-$n.png"; done
  cp "$HERE/png/icon-256.png" "$HERE/icon.png.tmp" && mv "$HERE/icon.png.tmp" "$HERE/icon.png"
  check
  echo "rendered ${#SIZES[@]} sizes into $HERE/png"
}

icns() {
  local out="$1" set
  command -v iconutil >/dev/null || { echo "iconutil not found (macOS only)" >&2; return 1; }
  check
  set="$(mktemp -d)/icon.iconset"
  mkdir -p "$set"
  # Apple iconset names: <pt>x<pt>.png and <pt>x<pt>@2x.png (twice the pixels).
  for n in 16 32 128 256 512; do
    cp "$HERE/png/icon-$n.png" "$set/icon_${n}x${n}.png"
    cp "$HERE/png/icon-$((n * 2)).png" "$set/icon_${n}x${n}@2x.png"
  done
  iconutil -c icns -o "$out" "$set"
  rm -rf --one-file-system "$(dirname "$set")"
}

case "${1:-}" in
  "") render ;;
  --check) check ;;
  --icns) [[ $# -eq 2 ]] || { echo "usage: gen-icons.sh --icns OUT.icns" >&2; exit 2; }; icns "$2" ;;
  *) echo "usage: gen-icons.sh [--check | --icns OUT.icns]" >&2; exit 2 ;;
esac
