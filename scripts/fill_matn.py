"""Fill the `## Matn` section of each lesson from its unit's reader (the vowelled form of the frozen matn).

Usage: python scripts/fill_matn.py [NNN-slug ...]   (no arguments: every lesson)
Run again after a unit is regenerated."""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def matn(uid):
    d = json.loads((ROOT / "readers" / "quduri" / f"{uid}.json").read_text(encoding="utf-8"))
    out = []
    for s in d["sections"]:
        t = " ".join(w["ar"] for w in s["words"])
        t = re.sub(r" ([.،؛:؟!\]﴾)])", r"\1", t)
        out.append(re.sub(r"([\[﴿(]) ", r"\1", t))
    return "\n\n".join(out)


def main(ids):
    files = [ROOT / "lessons" / "quduri" / f"{i}.md" for i in ids] or sorted((ROOT / "lessons" / "quduri").glob("*.md"))
    for f in files:
        md = f.read_text(encoding="utf-8")
        new, n = re.subn(r"(?ms)^## Matn\n.*?(?=^## )", lambda m: f"## Matn\n{matn(f.stem)}\n\n", md)
        if n != 1:
            sys.exit(f"{f.name}: expected one '## Matn' section followed by another section")
        f.write_text(new, encoding="utf-8", newline="\n")
        print("filled", f.name)


if __name__ == "__main__":
    main(sys.argv[1:])
