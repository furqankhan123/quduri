"""Build glossary.json from the Key terms tables of lessons/*/*.md."""
import json, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
__import__("sys").stdout.reconfigure(encoding="utf-8")
g = {}
conflicts = []
for lf in sorted((root / "lessons").glob("*/*.md")):
    inside = False
    for line in lf.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "): inside = line.strip() == "## Key terms"; continue
        if not inside or not line.startswith("|"): continue
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 3: c[2] = re.sub(r"\^\[(?:[^\[\]]|\[[^\]]*\])*\]", "", c[2]).strip()  # footnotes stay in the lesson, not the tooltip
        if len(c) < 3 or c[0] in ("Arabic",) or set(c[0]) <= set("-: "): continue
        if c[0] in g and g[c[0]]["meaning"] != c[2]:
            conflicts.append((c[0], g[c[0]]["lesson"], g[c[0]]["meaning"], lf.parent.name + "/" + lf.stem, c[2]))
        g.setdefault(c[0], {"arabic": c[0], "translit": c[1], "meaning": c[2], "lesson": lf.stem})
# words with more than one sense in the book, or worded differently by lesson
SENSES = {
    "الإِقَامَة": "the call that opens the prayer; in travel rulings, intending to stay",
    "السَّعْي": "on Friday, setting out for the prayer; in Hajj, going between al-Ṣafā and al-Marwah",
    "الوَلِيّ": "the person with authority: next of kin at a funeral; guardian in marriage",
    "الإِيمَاء": "nodding or gesturing in place of bowing and prostration",
    "الوَاجِب": "necessary in practice, below what is farḍ",
    "النُّشُوز": "aversion and ill treatment from a spouse; a wife's leaving the house without permission and without right",
    "الصَّدَقَة": "charity; in Hajj penalties, unnamed, half a ṣāʿ of wheat",
    "الصَّاع": "a dry measure",
    "التَّمَتُّع": "Umrah, then Hajj, in the Hajj months of one year, with a release between"
}
for k, v in SENSES.items():
    if k in g: g[k]["meaning"] = v
(root / "glossary.json").write_text(json.dumps(g, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(g), "terms")
if "--conflicts" in __import__("sys").argv:
    for x in conflicts: print("CONFLICT", *x, sep=" | ")
    print(len(conflicts), "differing glosses")
