"""Apply sources/matn/CORRECTIONS.json to paragraphs.json and write the frozen matn.

sources/matn/frozen.json: [{n, kitab, bab, page, text}]. Headings printed inside the running text
are dropped (the unit list titles those passages). Nothing is generated from text that is not in this file.
Usage: python scripts/freeze.py
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MATN = ROOT / "sources" / "matn"
HEADING = re.compile(r"^(?:\d+ - كتاب|باب) [^:.]{0,40}$")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    paras = json.loads((MATN / "paragraphs.json").read_text(encoding="utf-8"))
    fixes = json.loads((MATN / "CORRECTIONS.json").read_text(encoding="utf-8"))
    by_para, bad = {}, []
    for f in fixes:
        by_para.setdefault(f["para"], []).append(f)
    out = []
    for p in paras:
        text = p["text"]
        # locate every fix on the printed text first, so one fix cannot shift another's target
        plan = []
        for f in by_para.get(p["n"], []):
            if text.count(f["find"]) != 1:
                bad.append(f"#{f['id']} para {p['n']}: {f['find']!r} found {text.count(f['find'])} times")
                continue
            at = text.index(f["find"])
            common = 0
            while common < min(len(f["find"]), len(f["replace"])) and f["find"][common] == f["replace"][common]:
                common += 1
            plan.append((at + common, at + len(f["find"]), f["replace"][common:], f["id"]))
        plan.sort()
        for (a0, b0, _, i0), (a1, _, _, i1) in zip(plan, plan[1:]):
            if a1 < b0:
                bad.append(f"#{i0} and #{i1} overlap in para {p['n']}")
        for a, b, new, _ in reversed(plan):
            text = text[:a] + new + text[b:]
        text = " ".join(text.split())
        if HEADING.match(text):
            continue
        q = dict(p, text=text)
        if text:
            out.append(q)
    (MATN / "frozen.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(len(re.findall(r"[ء-يٱً-ْٰ]+", p["text"])) for p in out)
    for b in bad:
        print("ERROR", b)
    print(f"{len(fixes)} corrections, {len(out)} paragraphs, {n} words frozen")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
