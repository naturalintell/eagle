#!/usr/bin/env python3
"""Make everything that is handed out, for the computer this runs on, into dist/:

    eagle-VERSION-SYSTEM.tar.gz               one folder that runs: the program, law/, sources/, skills/, the licences of what is inside
    eagle_law-VERSION-py3-none-….whl          the Python client with that folder inside
    eagle-law-VERSION.tgz                     the npm package with the client
    eagle-law-SYSTEM-VERSION.tgz              the npm package with that folder, which the client asks for
    SHA256SUMS-SYSTEM, install.sh

    lake build && python3 scripts/package.py

Needs Python and the Lean toolchain that built the program, and npm for the npm packages. Publishes nothing."""

import base64, hashlib, json, os, platform, re, shutil, stat, subprocess, sys, tarfile, zipfile
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(HOME, "dist")
VERSION = re.search(r'^version = "(.+)"', open(os.path.join(HOME, "lakefile.toml")).read(), re.M)[1]
SYSTEMS = {
    # wheel tag: the oldest system that it can be installed on
    ("Darwin", "arm64"): ("darwin-arm64", "macosx_13_0_arm64"),
    ("Linux", "x86_64"): ("linux-x64", "manylinux_2_35_x86_64"),
}

WRAPPER = """#!/bin/sh
# Starts Eagle with the laws that lie beside it. Set EAGLE_HOME to use a folder with your own law/ and sources/.
self=$0
while [ -L "$self" ]; do
  to=$(readlink "$self")
  case $to in /*) self=$to ;; *) self=$(dirname "$self")/$to ;; esac
done
here=$(cd "$(dirname "$self")/.." && pwd)
EAGLE_HOME=${EAGLE_HOME:-$here}
export EAGLE_HOME
exec "$here/libexec/eagle" "$@"
"""

NOTICE = """Eagle {version}

This folder holds the program (libexec/eagle), the laws (law/), the official texts and
judgments that they quote (sources/) and instructions for agents (skills/).

The program contains the runtime and parts of the library of Lean 4 (Apache License 2.0) and the libraries that Lean is
distributed with, among them GMP (LGPL 3) and libuv (MIT). Their licences are in LICENSE-lean and LICENSES-lean.

This is information about the law, not legal advice. Have a lawyer check before you rely on an
answer.
"""


def sh(*a, **k):
    return subprocess.run(a, check=True, capture_output=True, text=True, **k).stdout.strip()


def write(path, text, mode=0o644):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(path, mode)


def folder(to):
    """The one folder that runs."""
    program = os.path.join(to, "libexec", "eagle")
    os.makedirs(os.path.dirname(program))
    shutil.copy(os.path.join(HOME, ".lake/build/bin/eagle"), program)
    os.chmod(program, 0o755)
    if platform.system() == "Darwin":
        sh("strip", "-x", program)
        # Lean marks what it builds as being for macOS 99
        sdk = re.search(r"sdk (\S+)", sh("vtool", "-show-build", program))[1]
        sh("vtool", "-set-build-version", "macos", "13.0", sdk, "-replace", "-output", program, program)
        sh("codesign", "--force", "--sign", os.environ.get("EAGLE_SIGN_AS", "-"), program)
    else:
        sh("strip", program)
    write(os.path.join(to, "bin", "eagle-law"), WRAPPER, 0o755)
    for d in ("law", "sources"):
        shutil.copytree(os.path.join(HOME, d), os.path.join(to, d), ignore=shutil.ignore_patterns(".DS_Store"))
    shutil.copytree(os.path.join(HOME, "skills"), os.path.join(to, "skills"), ignore=shutil.ignore_patterns(".DS_Store", "evaluation"))
    lean = sh("lean", "--print-prefix", cwd=HOME)
    for n in ("LICENSE", "LICENSES"):
        shutil.copy(os.path.join(lean, n), os.path.join(to, n + "-lean"))
    if os.path.exists(os.path.join(HOME, "LICENSE")):
        shutil.copy(os.path.join(HOME, "LICENSE"), to)
    write(os.path.join(to, "NOTICE"), NOTICE.format(version=VERSION))
    write(os.path.join(to, "VERSION"), VERSION + "\n")


def works(to):
    """The folder answers from somewhere else, without Lean and without this source tree."""
    env = {"PATH": "/usr/bin:/bin", "HOME": "/nonexistent"}
    out = subprocess.run([os.path.join(to, "bin", "eagle-law"), "ask", "final_pay", "dismissed=yes", "ended=2026-11-02", "paid_on=2026-11-20", "wilful=yes", "cut_short=no", "daily_wage=$200"], cwd="/", env=env, capture_output=True, text=True)
    if "$3,600" not in out.stdout:
        sys.exit("the packed program does not answer: " + (out.stdout + out.stderr)[:500])


def files(top):
    for root, dirs, names in os.walk(top):
        dirs.sort()
        for n in sorted(names):
            p = os.path.join(root, n)
            yield p, os.path.relpath(p, top)


def tar(top, name):
    path = os.path.join(DIST, name + ".tar.gz")

    def plain(i):
        i.uid = i.gid = 0
        i.uname = i.gname = ""
        return i

    with tarfile.open(path, "w:gz", compresslevel=6) as t:
        t.add(top, name, filter=plain)
    return path


def wheel(top, tag):
    """A wheel is a zip file with a list of what is in it."""
    info = f"eagle_law-{VERSION}.dist-info"
    meta = open(os.path.join(HOME, "sdk/python/pyproject.toml")).read()
    field = lambda k: re.search(rf'^{k} = "(.*)"$', meta, re.M)[1]
    rows = []
    path = os.path.join(DIST, f"eagle_law-{VERSION}-py3-none-{tag}.whl")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:

        def put(name, data, mode=0o644):
            i = zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            i.external_attr = (stat.S_IFREG | mode) << 16
            i.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(i, data)
            rows.append(f"{name},sha256={base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()},{len(data)}")

        src = os.path.join(HOME, "sdk/python/eagle_law")
        for p, n in files(src):
            if n.endswith((".py", ".typed")) and not n.startswith("program"):
                put(f"eagle_law/{n}", open(p, "rb").read())
        for p, n in files(top):
            put(f"eagle_law/program/{n}", open(p, "rb").read(), 0o755 if os.access(p, os.X_OK) else 0o644)
        readme = open(os.path.join(HOME, "sdk/python/README.md"), encoding="utf-8").read()
        put(f"{info}/METADATA", f"Metadata-Version: 2.1\nName: eagle-law\nVersion: {VERSION}\nSummary: {field('description')}\nRequires-Python: {field('requires-python')}\nDescription-Content-Type: text/markdown\n\n{readme}".encode())
        put(f"{info}/WHEEL", f"Wheel-Version: 1.0\nGenerator: eagle\nRoot-Is-Purelib: false\nTag: py3-none-{tag}\n".encode())
        put(f"{info}/entry_points.txt", b"[console_scripts]\neagle-law = eagle_law.client:main\n")
        rows.append(f"{info}/RECORD,,")
        z.writestr(zipfile.ZipInfo(f"{info}/RECORD", (2026, 1, 1, 0, 0, 0)), "\n".join(rows) + "\n")
    return path


def npm(top, system, work):
    if not shutil.which("npm"):
        print("npm is not here; the npm packages were left out")
        return []
    client, native = os.path.join(work, "npm-client"), os.path.join(work, "npm-native")
    shutil.copytree(os.path.join(HOME, "sdk/typescript"), client, ignore=shutil.ignore_patterns("node_modules"))
    p = json.load(open(os.path.join(client, "package.json")))
    p["version"] = VERSION
    p["optionalDependencies"] = {k: VERSION for k in p["optionalDependencies"]}
    write(os.path.join(client, "package.json"), json.dumps(p, indent=2) + "\n")
    shutil.copytree(top, native)
    o, c = system.split("-")
    write(os.path.join(native, "package.json"), json.dumps({"name": f"eagle-law-{system}", "version": VERSION, "description": f"The program behind eagle-law, for {system}. Install eagle-law instead.", "os": [o], "cpu": [c], "license": "SEE LICENSE IN NOTICE"}, indent=2) + "\n")
    env = {**os.environ, "npm_config_cache": os.path.join(work, "npm-cache"), "npm_config_update_notifier": "false"}
    return [os.path.join(DIST, sh("npm", "pack", "--silent", "--pack-destination", DIST, cwd=d, env=env).split("\n")[-1]) for d in (client, native)]


def main():
    key = (platform.system(), platform.machine())
    if key not in SYSTEMS:
        sys.exit(f"there is no build for {' '.join(key)}; there is one for " + ", ".join(" ".join(k) for k in SYSTEMS))
    system, tag = SYSTEMS[key]
    shutil.rmtree(DIST, ignore_errors=True)
    write(os.path.join(DIST, ".gitignore"), "*\n")
    sh(sys.executable, os.path.join(HOME, "scripts/write_types.py"))
    name = f"eagle-{VERSION}-{system}"
    work = os.path.join(DIST, "work")
    top = os.path.join(work, name)
    folder(top)
    works(top)
    with ThreadPoolExecutor(3) as pool:
        jobs = [pool.submit(tar, top, name), pool.submit(wheel, top, tag), pool.submit(npm, top, system, work)]
        made = [jobs[0].result(), jobs[1].result(), *jobs[2].result()]
    shutil.copy(os.path.join(HOME, "scripts/install.sh"), DIST)
    shutil.rmtree(work)
    write(os.path.join(DIST, f"SHA256SUMS-{system}"), "".join(f"{hashlib.sha256(open(p, 'rb').read()).hexdigest()}  {os.path.basename(p)}\n" for p in made))
    for p in made:
        print(f"{os.path.getsize(p) / 1e6:6.1f} MB  dist/{os.path.basename(p)}")


if __name__ == "__main__":
    main()
