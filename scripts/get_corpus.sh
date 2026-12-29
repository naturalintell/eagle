#!/bin/sh
# Get the law as Eagle programs, in ~/.cache/eagle/corpus (or $EAGLE_CORPUS): federal law and the law of 27 states.
# It downloads 700 MB of structured law and compiles everything.
#
#     sh scripts/get_corpus.sh
#
# The other 23 states and the District of Columbia are not in the download. Their law, like the official words of any state's sections, is read from files with one
# section a line, {"id", "status", "head", "text"}, named ny-code.jsonl, ny-const.jsonl and ny-admin.jsonl, in ~/.cache/eagle/sections (or $EAGLE_STATE_SECTIONS).
set -eu
home=$(cd "$(dirname "$0")/.." && pwd)
out=${EAGLE_CORPUS:-$HOME/.cache/eagle/corpus}
data=${EAGLE_LAW_DATA:-$HOME/.cache/eagle/data}
sections=${EAGLE_STATE_SECTIONS:-$HOME/.cache/eagle/sections}
texts=${EAGLE_US_LAW:-$HOME/.cache/eagle-us-law}/law.sqlite
mkdir -p "$data"
if [ ! -d "$data/UsLaw" ]; then
  curl -fL --retry 3 https://codeload.github.com/lexifina/lean-us-law/tar.gz/07d1dc154aefdea4e156a0fdb794ed8ac71d43cc | tar -xz -C "$data" --strip-components 1
fi
set --
if [ -f "$texts" ]; then set -- "$@" --text "$texts"; fi
if [ -d "$sections" ]; then set -- "$@" --sections "$sections" --parsed "$data/parsed"; fi
rm -rf "$out.new"
python3 "$home/scripts/corpus.py" "$data" "$out.new" "$@"
rm -rf "$out.new/parsed" "$out"
mv "$out.new" "$out"
echo "The corpus is in $out"
