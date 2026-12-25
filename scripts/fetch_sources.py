"""Download the source texts into sources/raw/ and record URL, date and SHA-256 in MANIFEST.json.
Existing files are kept. Usage: python scripts/fetch_sources.py"""
import datetime, hashlib, json, pathlib, urllib.request

RAW = pathlib.Path(__file__).resolve().parent.parent / "sources" / "raw"
OITI = "https://raw.githubusercontent.com/OpenITI/"
FILES = {
    "quduri.txt": OITI + "0450AH/master/data/0428AbuHusaynQuduri/0428AbuHusaynQuduri.Mukhtasar/0428AbuHusaynQuduri.Mukhtasar.Sham19Y0124336-ara1",
    "lubab.txt": OITI + "1300AH/master/data/1298IbnTalibDimashqiMaydani/1298IbnTalibDimashqiMaydani.LubabFiSharhKitab/1298IbnTalibDimashqiMaydani.LubabFiSharhKitab.Shamela0021496-ara1",
    "jawhara.txt": OITI + "0800AH/master/data/0800IbnCaliYamaniZabidi/0800IbnCaliYamaniZabidi.JawharaNayyira/0800IbnCaliYamaniZabidi.JawharaNayyira.Shamela0021596-ara1",
    "NisabBnin.pdf": "https://wifaqulmadaris.org/downloads/nisab/NisabBnin.pdf",
}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (study-app fetcher)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    mf = RAW / "MANIFEST.json"
    man = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {}
    for name, url in FILES.items():
        path = RAW / name
        if path.exists() and name in man:
            print("keep", name); continue
        data = None
        # OpenITI files carry an optional annotation-status suffix
        for suffix in ([".completed", ".mARkdown", ""] if url.startswith(OITI) else [""]):
            try:
                data, used = get(url + suffix), url + suffix
                break
            except urllib.error.HTTPError as e:
                if e.code != 404: raise
        if data is None:
            raise SystemExit(f"not found: {url}")
        path.write_bytes(data)
        man[name] = {"url": used, "date": datetime.date.today().isoformat(),
                     "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}
        print("got ", name, len(data))
    mf.write_text(json.dumps(man, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
