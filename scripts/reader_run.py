"""Write what the generator needs for one unit: a per-kitab terms file, and print the --context string.

Usage: python scripts/reader_run.py NNN-slug   (writes sources/readers-out/NNN-slug.terms.json)
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main(uid):
    sys.stdout.reconfigure(encoding="utf-8")
    u = next(u for u in json.loads((ROOT / "sources" / "matn" / "units.json").read_text(encoding="utf-8")) if u["id"] == uid)
    tm = json.loads((ROOT / "scripts" / "term_map.json").read_text(encoding="utf-8"))
    terms = {t["ar"]: t for t in tm["terms"]}
    terms.update({t["ar"]: t for t in tm["overrides"].get(u["kitab"], [])})
    out = ROOT / "sources" / "readers-out"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{uid}.terms.json").write_text(json.dumps({"terms": list(terms.values())}, ensure_ascii=False, indent=1), encoding="utf-8")
    where = u["kitab"] + (f", {u['bab']}" if u["bab"] else "")
    print(f"Mukhtasar al-Quduri, the matn of Hanafi fiqh (worship and family law), {where}: {u['title']}. "
          "Translate legal terms in their technical fiqh sense. Write 'Allah', never 'God'. This book is not Hidayat al-Nahw: never mention that book "
          "in a note. Where the text reports a difference between Abu Hanifah and his companions, keep each view with its owner.")


if __name__ == "__main__":
    main(sys.argv[1])
