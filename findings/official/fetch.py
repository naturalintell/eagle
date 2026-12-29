"""Download the Code of Federal Regulations and the United States Code from their official publishers.

    python3 findings/official/fetch.py

The files go to ~/.cache/eagle-us-law (or $EAGLE_US_LAW), outside this repository, one request at a time. `manifest.json`
there records for each file its address, the day it was fetched, the publisher's own date, its size and its SHA-256.
Files that are already there are kept; delete one to fetch it again.
"""
import datetime, hashlib, json, os, pathlib, re, time, urllib.request, zipfile

CACHE = pathlib.Path(os.environ.get("EAGLE_US_LAW", pathlib.Path.home() / ".cache" / "eagle-us-law"))
AGENT = {"User-Agent": "Mozilla/5.0 (compatible; bulk-data reader)"}
ECFR = "https://www.govinfo.gov/bulkdata/ECFR/title-{0}/ECFR-title{0}.xml"
USC = "https://uscode.house.gov/"


def get(url, to, log):
    if to.exists() and str(to.relative_to(CACHE)) in log:
        return
    to.parent.mkdir(parents=True, exist_ok=True)
    part = to.with_suffix(".part")
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=300) as r, open(part, "wb") as f:
        h = hashlib.sha256()
        while chunk := r.read(1 << 20):
            f.write(chunk)
            h.update(chunk)
        date = r.headers.get("Last-Modified", "")
    part.rename(to)
    log[str(to.relative_to(CACHE))] = {"url": url, "fetched": datetime.date.today().isoformat(), "published": date,
                                      "bytes": to.stat().st_size, "sha256": h.hexdigest()}
    (CACHE / "manifest.json").write_text(json.dumps(log, indent=1))
    print(to.name, to.stat().st_size, flush=True)
    time.sleep(2)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    m = CACHE / "manifest.json"
    log = json.loads(m.read_text()) if m.exists() else {}
    for t in range(1, 51):
        if t != 35:  # title 35 is reserved
            get(ECFR.format(t), CACHE / "ecfr" / f"title{t}.xml", log)
    page = urllib.request.urlopen(urllib.request.Request("https://uscode.house.gov/download.html", headers=AGENT), timeout=60).read().decode()
    name = re.search(r'href="([^"]*xml_uscAll[^"]*\.zip)"', page).group(1)
    z = CACHE / "usc" / name.rsplit("/", 1)[-1]
    get(USC + name, z, log)
    with zipfile.ZipFile(z) as f:
        for i in f.infolist():
            if i.filename.endswith(".xml"):
                out = CACHE / "usc" / pathlib.Path(i.filename).name
                if not out.exists():
                    out.write_bytes(f.read(i))


if __name__ == "__main__":
    main()
