"""Copy generator output sources/readers-out/<id>.json to readers/quduri/<id>.json, dropping run metadata
and role tags, then apply the hand fixes in readers/quduri/FIXES.json (so a regeneration never loses them).

Fixes: {"id", "ar", "n": occurrence or "all", "set": {...}, "unset": [...], "reason"} for a word, or
{"id", "replace": [old, new], "reason"} for translations and glosses."""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DST = ROOT / "readers" / "quduri"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    DST.mkdir(parents=True, exist_ok=True)
    fx_path = DST / "FIXES.json"
    fixes = json.loads(fx_path.read_text(encoding="utf-8"))["fixes"] if fx_path.exists() else []
    ids = [u["id"] for u in json.loads((ROOT / "sources" / "matn" / "units.json").read_text(encoding="utf-8"))]
    n = applied = 0
    missing = []
    for rid in ids:
        src = ROOT / "sources" / "readers-out" / f"{rid}.json"
        if not src.exists():
            continue
        d = json.loads(src.read_text(encoding="utf-8"))
        d.pop("_run", None)
        words = []
        for s in d.get("sections", []):
            for i, w in enumerate(s.get("words", [])):
                if i and re.match("ا[\u064E-\u0650]", w.get("ar", "")):
                    w["ar"] = "ا" + w["ar"][2:]  # hamzat al-wasl inside a sentence
                for key in ("irab", "alt"):
                    if key in w:
                        w[key] = re.sub("(?<![\u0621-\u0652])\u0627[\u064E-\u0650]", "\u0627", w[key])
                w.pop("role", None)
                w.pop("partRoles", None)
                if not w.get("punct"):
                    words.append(w)
        # resolve every target on the unmodified words first, so an earlier fix cannot shift a later occurrence
        plan = []
        for fx in (x for x in fixes if x["id"] == rid and "replace" in x):
            old, new = fx["replace"]
            k = 0
            for s in d.get("sections", []):
                if old in s.get("translation", ""):
                    s["translation"] = s["translation"].replace(old, new)
                    k += 1
                for w in s.get("words", []):
                    if old in w.get("gloss", ""):
                        w["gloss"] = w["gloss"].replace(old, new)
                        k += 1
            if not k:
                missing.append(f"{rid} replace {old!r}")
            applied += k
        for fx in (x for x in fixes if x["id"] == rid and "replace" not in x):
            hits = [w for w in words if w.get("ar") == fx["ar"]]
            hits = hits if fx["n"] == "all" else hits[fx["n"] - 1:fx["n"]]
            if not hits:
                missing.append(f"{rid} {fx['ar']} #{fx['n']}")
            plan += [(w, fx) for w in hits]
        for w, fx in plan:
            w.update(fx.get("set", {}))
            for k in fx.get("unset", []):
                w.pop(k, None)
            applied += 1
        (DST / f"{rid}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        n += 1
    print(f"kept {n} reader(s) in readers/quduri/, {applied} fix(es) applied")
    for m in missing:
        print("FIX NOT MATCHED:", m)
    return 1 if missing and n == len(ids) else 0


if __name__ == "__main__":
    sys.exit(main())
