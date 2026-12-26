"""Cut the two commentaries into one passage per unit, for writing lessons.

Writes sources/digests/NNN-slug.lub.txt and .jaw.txt (gitignored). Page markers PageVxxPyyy are kept:
each marker ENDS its page. A unit's passage starts where the unit's opening words are found and runs
to the start of the next unit found. Usage: python scripts/split_sharh.py"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = re.compile(r"PageV\d+P\d+|ms\d+|<[^>]*>|\n~~|[#|~]")


def norm_word(w):
    w = re.sub("[^ء-ي]", "", w)
    return re.sub("[أإآٱ]", "ا", w).replace("ى", "ي").replace("ة", "ه").replace("ؤ", "و").replace("ئ", "ي")


def words(text):
    """(normalised word, offset) pairs, ignoring markup."""
    clean = MARK.sub(lambda m: " " * len(m.group()), text)
    return [(n, m.start()) for m in re.finditer(r"\S+", clean) if (n := norm_word(m.group()))]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    units = json.loads((ROOT / "sources" / "matn" / "units.json").read_text(encoding="utf-8"))
    out = ROOT / "sources" / "digests"
    out.mkdir(parents=True, exist_ok=True)
    heads = [[n for n in map(norm_word, (ROOT / "sources" / "matn" / "units" / f"{u['id']}.txt").read_text(encoding="utf-8").split()) if n] for u in units]
    for key, name in (("lub", "lubab"), ("jaw", "jawhara")):
        text = (ROOT / "sources" / "raw" / f"{name}.txt").read_text(encoding="utf-8").split("#META#Header#End#")[-1]
        ws = words(text)
        index = {}
        for n in (4, 3):
            for i in range(len(ws) - n + 1):
                index.setdefault(tuple(w for w, _ in ws[i:i + n]), []).append(i)
        starts, last = [], 0
        for u, head in zip(units, heads):
            jump = u["id"].startswith("048")  # the two portions are far apart in the book
            found = None
            # a later window of the opening words if the first differs in this book; three words if four never match
            for n, skip in ((n, k) for n in (4, 3) for k in range(30)):
                hits = [i for i in index.get(tuple(head[skip:skip + n]), []) if i - skip >= last - 40]
                # not too far ahead: a unit's passage is a few thousand words
                hits = [i for i in hits if jump or i - last < 30000 or not starts]
                if hits:
                    found = max(last, hits[0] - skip)
                    break
            starts.append(found)
            if found is not None:
                last = found + len(head)
        missing = [u["id"] for u, s in zip(units, starts) if s is None]
        sizes = []
        for n, (u, s) in enumerate(zip(units, starts)):
            if s is None:
                continue
            nxt = next((x for x in starts[n + 1:] if x is not None), len(ws) - 1)
            # the last unit of each portion stops at the next kitab's heading
            stop = {"047": ["كتاب", "البيوع"], "070": ["كتاب", "العتاق"]}.get(u["id"][:3])
            if stop:
                stop = [norm_word(w) for w in stop]
                nxt = next((i for i in range(s + 200, len(ws) - 1) if [ws[i][0], ws[i + 1][0]] == stop), nxt)
            a, b = ws[max(0, s - 60)][1], ws[min(len(ws) - 1, max(nxt, s + 200) + 60)][1]
            seg = text[a:b + 4000 if nxt >= len(ws) - 1 else b]
            seg = re.sub(r"ms\d+|<[^>]*>", "", seg).replace("\n~~", " ")
            after = re.search(r"PageV\d+P\d+", text[b:])
            if after:
                seg += "\n" + after.group()
            if len(seg.split()) > 14000:  # the next opening was not found: cut, and say so
                seg = " ".join(seg.split(" ")[:14000]) + "\n[CUT: search the raw file for the rest]"
            sizes.append(len(seg.split()))
            (out / f"{u['id']}.{key}.txt").write_text(seg, encoding="utf-8")
        print(f"{name}: {len(sizes)} passages, {sum(sizes)} words, largest {max(sizes)}; not found: {missing}")


if __name__ == "__main__":
    main()
