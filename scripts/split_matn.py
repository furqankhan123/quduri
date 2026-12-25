"""Extract the Wifaq kitabs from sources/raw/quduri.txt (OpenITI markup removed).

Writes sources/matn/paragraphs.json: [{n, kitab, bab, page, text}], text exactly as printed (before
corrections), page = printed page where the paragraph starts. Usage: python scripts/split_matn.py
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "sources" / "raw" / "quduri.txt"
OUT = ROOT / "sources" / "matn"
WANTED = [1, 2, 3, 4, 5, 30, 31, 32, 33, 34, 35]
PAGE = re.compile(r"PageV\d+P(\d+)")
MS = re.compile(r"ms\d+")


def parse():
    body = RAW.read_text(encoding="utf-8-sig").split("#META#Header#End#", 1)[1]
    paras, cur, page, kitab, bab = [], None, 1, None, None
    for line in body.split("\n"):
        line = line.strip()
        if line.startswith("###"):
            cur = None
            line = MS.sub("", line).strip()
            m = re.match(r"### \| AUTO (\d+) - (.+)", line)
            if m:
                n = int(m.group(1))
                kitab, bab = (m.group(2).strip() if n in WANTED else None), None
            else:
                m = re.match(r"### \|\| AUTO (.+)", line)
                if not m:
                    raise SystemExit(f"unknown heading: {line}")
                bab = m.group(1).strip()
            continue
        if line.startswith("# "):
            cur, line = None, line[2:]
        elif line.startswith("~~"):
            line = line[2:]
        # a PageV..P.. marker closes its page, so text after it is on the next one
        for i, part in enumerate(PAGE.split(line)):
            if i % 2:
                page = int(part) + 1
                continue
            part = " ".join(MS.sub(" ", part).split())
            if not part or not kitab:
                continue
            if cur is None:
                cur = {"kitab": kitab, "bab": bab, "page": page, "text": part}
                paras.append(cur)
            else:
                cur["text"] += " " + part
    for n, p in enumerate(paras, 1):
        p["n"] = n
    return paras


def words(s):
    return len(re.findall(r"[ء-يٱً-ْٰ]+", s))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    paras = parse()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "paragraphs.json").write_text(json.dumps(paras, ensure_ascii=False, indent=1), encoding="utf-8")
    totals, babs = {}, {}
    for p in paras:
        totals[p["kitab"]] = totals.get(p["kitab"], 0) + words(p["text"])
        babs.setdefault((p["kitab"], p["bab"]), []).append(p)
    out = []
    for (kitab, bab), ps in babs.items():
        t = sum(words(p["text"]) for p in ps)
        out.append(f"== {kitab} / {bab} {t}w p{ps[0]['page']}")
        if t > 350:
            out += [f"{p['n']} {words(p['text'])} {p['text'][:50]}" for p in ps]
    (OUT / "outline.txt").write_text("\n".join(out), encoding="utf-8")
    for k, v in totals.items():
        print(v, k)
    print(sum(totals.values()), "words,", len(paras), "paragraphs,", len(totals), "kitabs")


if __name__ == "__main__":
    main()
