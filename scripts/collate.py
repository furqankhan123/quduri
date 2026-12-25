"""Compare the matn with the matn printed inside the Lubab, and count each reading in the Jawharah.

Writes sources/matn/collation.json (every difference) and collation.txt (one line each, for review):
  #id class para page | context [ours => lubab] context | L:ours/theirs J:ours/theirs
L and J count the reading (with one word either side) anywhere in that sharh, commentary included.
class: typo? = close in spelling and both sharhs support the other reading; spell = close in spelling;
word = other word(s); add = in the Lubab only; drop = in ours only.
Usage: python scripts/collate.py
"""
import difflib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "sources" / "raw"
OUT = ROOT / "sources" / "matn"
WORD = re.compile(r"[ء-يٱً-ْٰ]+")


def norm(w):
    w = re.sub(r"[ً-ْٰـ]", "", w)
    return re.sub("[أإآٱ]", "ا", w).replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي")


def words(s):
    return [m.group(0) for m in WORD.finditer(s)]


def body(name):
    t = (RAW / name).read_text(encoding="utf-8-sig").split("#META#Header#End#", 1)[1]
    t = re.sub(r"PageV\d+P\d+|ms\d+|~~|^#+ *\|*", " ", t, flags=re.M)
    return t


def lubab_matn():
    spans = re.findall(r'<span[^>]*class="matn">(.*?)</span>', body("lubab.txt"), re.S)
    return [w for s in spans for w in words(s)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    paras = json.loads((OUT / "paragraphs.json").read_text(encoding="utf-8"))
    ours = [(w, p["n"], p["page"]) for p in paras for w in words(p["text"])]
    wit = lubab_matn()
    a, b = [norm(x[0]) for x in ours], [norm(x) for x in wit]
    full = {}
    for k, name in (("L", "lubab.txt"), ("J", "jawhara.txt")):
        full[k] = " " + " ".join(norm(w) for w in words(re.sub(r"<[^>]*>", " ", body(name)))) + " "
    diffs, matched = [], 0
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    for tag, i1, i2, j1, j2 in ops:
        if tag == "equal":
            matched += i2 - i1
            continue
        # long runs are whole kitabs the Lubab has and we left out
        if tag == "insert" and j2 - j1 > 60:
            continue
        pre, post = a[i1 - 1:i1] if i1 else [], a[i2:i2 + 1]
        mine, theirs = a[i1:i2], b[j1:j2]
        count = {k: [t.count(" " + " ".join(pre + r + post) + " ") for r in (mine, theirs)] for k, t in full.items()}
        close = tag == "replace" and difflib.SequenceMatcher(None, "".join(mine), "".join(theirs)).ratio() >= 0.6
        if close:
            kind = "typo?" if count["J"][1] > count["J"][0] else "spell"
        else:
            kind = {"replace": "word", "insert": "add", "delete": "drop"}[tag]
        _, n, page = ours[min(i1, len(ours) - 1)]
        diffs.append({"id": len(diffs) + 1, "i1": i1, "kind": kind, "para": n, "page": page,
                      "before": [x[0] for x in ours[max(0, i1 - 4):i1]], "ours": [x[0] for x in ours[i1:i2]],
                      "lubab": wit[j1:j2], "after": [x[0] for x in ours[i2:i2 + 4]], "count": count})
    (OUT / "collation.json").write_text(json.dumps(diffs, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = []
    for d in diffs:
        c = d["count"]
        lines.append(f"{d['id']} {d['kind']} p{d['page']} n{d['para']} | {' '.join(d['before'])} [{' '.join(d['ours'])} => "
                     f"{' '.join(d['lubab'][:12])}] {' '.join(d['after'])} | L{c['L'][0]}/{c['L'][1]} J{c['J'][0]}/{c['J'][1]}")
    (OUT / "collation.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    kinds = {}
    for d in diffs:
        kinds[d["kind"]] = kinds.get(d["kind"], 0) + 1
    print(f"{len(a)} words, {matched} matched ({matched / len(a):.1%}); {len(diffs)} differences {kinds}")


if __name__ == "__main__":
    main()
