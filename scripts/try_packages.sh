#!/bin/bash
# Install each package from dist/ into an empty folder and ask one question. Uses no network and leaves nothing behind.
set -euo pipefail
dist=$(cd "$(dirname "$0")/../dist" && pwd)
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
export EAGLE_INSTALL=$work/installed
unset EAGLE_BIN EAGLE_HOME || true

folder() {
  sh "$dist/install.sh" "$dist"/eagle-*.tar.gz >/dev/null
  cd / && "$EAGLE_INSTALL/bin/eagle-law" ask final_pay dismissed=yes ended=2026-11-02 paid_on=2026-11-20 wilful=yes cut_short=no 'daily_wage=$200' penalty | grep -q '\$3,600'
  # a file that was changed on the way is refused
  cp "$dist"/eagle-*.tar.gz "$dist"/SHA256SUMS-* "$work/"
  echo x >> "$work"/eagle-*.tar.gz
  if EAGLE_INSTALL=$work/other sh "$dist/install.sh" "$work"/eagle-*.tar.gz >/dev/null 2>&1; then echo "a damaged file was installed"; exit 1; fi
  echo "ok  the folder, through install.sh"
}

wheel() {
  mkdir "$work/py" && cd "$work/py"
  python3 -m venv v
  v/bin/pip install -q --no-index --disable-pip-version-check "$dist"/*.whl
  EAGLE_INSTALL=$work/none v/bin/python -c "
from eagle_law import Eagle, laws
a = Eagle().ask(laws.final_pay(dismissed=True, ended='2026-11-02', paid_on='2026-11-20', wilful=True, cut_short=False, daily_wage=200))
assert a['penalty'].value == 3600, a"
  v/bin/eagle-law laws cash | grep -q currency_reports
  echo "ok  the Python package"
}

npm_() {
  mkdir "$work/js" && cd "$work/js"
  echo '{"type":"module"}' > package.json
  npm install --silent --no-audit --no-fund --offline --cache "$work/npm" "$dist"/eagle-law-*.tgz
  cat > t.js <<'J'
import { Eagle } from "eagle-law";
const a = await new Eagle().ask("final_pay", { dismissed: true, ended: "2026-11-02", paid_on: "2026-11-20", wilful: true, cut_short: false, daily_wage: 200 });
if (a.get("penalty").value !== 3600) throw new Error(a.say);
J
  EAGLE_INSTALL=$work/none node t.js
  npx --no-install eagle-law laws cash | grep -q currency_reports
  echo "ok  the npm packages"
}

pids=()
folder & pids+=($!)
wheel & pids+=($!)
if command -v npm >/dev/null; then npm_ & pids+=($!); fi
for p in "${pids[@]}"; do wait "$p"; done
