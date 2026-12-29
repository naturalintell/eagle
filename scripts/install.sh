#!/bin/sh
# Install Eagle into ~/.eagle: one folder, no Lean, nothing else changed.
#
#   sh install.sh                      the newest release
#   sh install.sh 0.1.0                this release
#   sh install.sh eagle-0.1.0-….tar.gz a file that you already have (its checksum is taken from SHA256SUMS-… beside it)
#
# EAGLE_INSTALL is the folder to install to, ~/.eagle if it is not set. While the repository is private, the download needs the
# GitHub program `gh`, signed in to an account that can read it.
set -eu

repo=naturalintell/eagle
to=${EAGLE_INSTALL:-$HOME/.eagle}
want=${1:-latest}

say() { printf '%s\n' "$*"; }
stop() { say "$*" >&2; exit 1; }

case "$(uname -s) $(uname -m)" in
  "Darwin arm64") system=darwin-arm64 ;;
  "Linux x86_64") system=linux-x64 ;;
  *) stop "There is no build for $(uname -s) $(uname -m) yet, only for macOS on Apple silicon and Linux on x86-64. With Lean you can build it yourself: git clone, then lake build." ;;
esac

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

case $want in
  *.tar.gz)
    [ -f "$want" ] || stop "There is no file $want."
    cp "$want" "$work/"
    sums=$(dirname "$want")/SHA256SUMS-$system
    [ -f "$sums" ] || stop "SHA256SUMS-$system is not beside $want, so the file cannot be checked. Download both."
    cp "$sums" "$work/"
    ;;
  *)
    if [ "$want" = latest ]; then tag=; path=latest/download; else tag=v${want#v}; path=download/$tag; fi
    if command -v gh >/dev/null 2>&1 && gh release download $tag --repo "$repo" --dir "$work" --pattern "eagle-*-$system.tar.gz" --pattern "SHA256SUMS-$system" 2>/dev/null; then :
    elif curl -fsSL -o "$work/SHA256SUMS-$system" "https://github.com/$repo/releases/$path/SHA256SUMS-$system"; then
      file=$(sed -n 's/^[0-9a-f]*  \(eagle-.*\.tar\.gz\)$/\1/p' "$work/SHA256SUMS-$system")
      curl -fSL --progress-bar -o "$work/$file" "https://github.com/$repo/releases/$path/$file"
    else
      stop "The release could not be downloaded. If the repository is private, run 'gh auth login' with an account that can read $repo, then try again."
    fi
    ;;
esac

file=$(cd "$work" && ls eagle-*-"$system".tar.gz) || stop "The release has no build for $system."
line=$(grep "  $file\$" "$work/SHA256SUMS-$system") || stop "SHA256SUMS-$system does not list $file."
if command -v sha256sum >/dev/null 2>&1; then sum=$(sha256sum "$work/$file"); else sum=$(shasum -a 256 "$work/$file"); fi
[ "${line%% *}" = "${sum%% *}" ] || stop "The checksum of $file is wrong. Nothing was installed. Download it again."

tar -xzf "$work/$file" -C "$work"
new=$work/${file%.tar.gz}
"$new/bin/eagle-law" laws >/dev/null || stop "The program does not start on this computer. Nothing was installed."

if [ -e "$to" ] && [ ! -f "$to/libexec/eagle" ] && [ -n "$(ls -A "$to" 2>/dev/null)" ]; then
  stop "$to exists and is not an installation of Eagle. Set EAGLE_INSTALL to another folder."
fi
mkdir -p "$(dirname "$to")"
# the version before is kept beside it, once
if [ -e "$to" ]; then
  if [ -f "$to.previous/libexec/eagle" ]; then rm -rf "$to.previous"; fi
  [ ! -e "$to.previous" ] || stop "$to.previous is in the way. Move it and try again."
  mv "$to" "$to.previous"
fi
mv "$new" "$to"

say "Eagle $(cat "$to/VERSION") is in $to."
case ":$PATH:" in
  *":$to/bin:"*) ;;
  *) say "To call it by name, add this line to ~/.zshrc or ~/.bashrc:"; say "  export PATH=\"$to/bin:\$PATH\"" ;;
esac
say "Try it:"
say "  $to/bin/eagle-law ask warn workforce=60 aggregate_hours=no give_notice"
