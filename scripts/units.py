"""Cut the frozen matn into units and write their text, sources/matn/units.json and syllabus.md.

A unit runs from its first paragraph (number in frozen.json) to the next unit's. Ids are NNN-slug
in book order. Fails if the units do not rejoin to the frozen text or a kitab starts inside a unit.
Usage: python scripts/units.py
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MATN = ROOT / "sources" / "matn"

# (first paragraph, slug, English title)
UNITS = [
    (1, "wudu-ghusl", "Purity: wudu and ghusl"), (20, "water", "Which water purifies"), (35, "wells", "Wells and leftover water"),
    (47, "tayammum", "Tayammum"), (62, "khuffayn", "Wiping over leather socks"), (75, "hayd", "Menstruation and related bleeding"),
    (92, "anjas", "Removing filth; istinja"),
    (105, "prayer-times", "Times of the prayers"), (113, "adhan-shurut", "The adhan and the preconditions of prayer"),
    (126, "description", "How the prayer is performed"), (138, "recitation-witr", "Recitation and Witr"),
    (148, "congregation", "Congregation and the imam"), (164, "disliked-nullifiers", "Disliked acts and what breaks the prayer"),
    (173, "qada-times", "Making up prayers; disliked times"), (178, "nawafil", "Voluntary prayers"),
    (187, "sahw", "The prostration of forgetfulness"), (195, "sick", "The prayer of the sick"),
    (201, "tilawah", "The prostration of recitation"), (208, "traveller", "The traveller's prayer"), (221, "jumuah", "The Friday prayer"),
    (236, "eid", "The two Eids"), (247, "eclipse-rain-tarawih", "Eclipse, rain and Ramadan night prayers"),
    (254, "fear", "The prayer in danger"), (259, "washing-shrouding", "Washing and shrouding the dead"),
    (269, "funeral-burial", "The funeral prayer and burial"), (275, "martyr-kabah", "The martyr; prayer in the Kabah"),
    (283, "zakah-camels", "Who owes zakah; camels"), (293, "cattle-sheep", "Cattle and sheep"), (296, "horses", "Horses and related rules"),
    (307, "silver-gold-goods", "Silver, gold and trade goods"), (314, "crops", "Crops and fruit"),
    (321, "recipients", "Who may receive zakah"), (333, "fitr", "Zakat al-fitr"),
    (340, "intention-moon", "Kinds of fasting, intention and the new moon"), (348, "breaking-fast", "What breaks the fast and what does not"),
    (354, "excuses-itikaf", "Excuses, making up, and itikaf"),
    (367, "ihram", "Obligation of Hajj, miqats and ihram"), (378, "tawaf-say", "Restrictions of ihram, tawaf and say"),
    (388, "arafah", "Mina, Arafah and Muzdalifah"), (399, "completion", "The rites after Muzdalifah"),
    (406, "qiran", "Qiran"), (413, "tamattu", "Tamattu"), (429, "violations-body", "Violations: scent, clothing, hair, intercourse"),
    (437, "violations-rites", "Violations in tawaf and the other rites"), (444, "game", "Hunting in ihram and the Haram"),
    (455, "ihsar-fawat", "Being prevented; missing the Hajj"), (465, "hady", "The sacrificial offering"),
    (475, "mahram", "The contract and whom one may not marry"), (486, "wali-kafaah", "Guardians and suitability"),
    (502, "mahr", "The dower"), (513, "invalid-slaves", "Invalid contracts, slaves and conditions"),
    (528, "number-defects", "How many wives; defects"), (539, "conversion-equity", "Conversion, apostasy and fairness between wives"),
    (554, "rada", "Suckling"),
    (570, "sunnah-talaq", "Sunnah and innovated divorce"), (579, "wording", "Plain and indirect divorce"),
    (593, "conditional", "Divorce tied to a condition"), (604, "numbers-delegation", "Number, delegation and final illness"),
    (618, "rajah", "Taking back the wife"),
    (636, "ila", "Ila"), (645, "khul", "Khul"),
    (653, "zihar", "Zihar"), (660, "zihar-kaffarah", "The expiation for zihar"), (670, "lian", "Lian"),
    (683, "iddah", "The waiting period and mourning"), (704, "lineage", "Establishing lineage"),
    (717, "wife", "The wife's maintenance"), (733, "absent-children", "Claims, the absent husband and small children"),
    (746, "custody", "Custody of the child"), (752, "relatives", "Maintenance of relatives"),
]


def words(s):
    return len(re.findall(r"[ء-يٱً-ْٰ]+", s))


def display(text):
    """Printed verse braces become ornate brackets; the letters are untouched."""
    return " ".join(text.replace("{", "﴿").replace("}", "﴾").replace("*", " ").split())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    paras = json.loads((MATN / "frozen.json").read_text(encoding="utf-8"))
    starts = [u[0] for u in UNITS]
    assert starts == sorted(set(starts)) and set(starts) <= {p["n"] for p in paras}, "bad unit starts"
    groups = []
    for p in paras:
        if p["n"] in starts:
            groups.append([])
        groups[-1].append(p)
    assert [p for g in groups for p in g] == paras, "units do not rejoin to the frozen text"
    udir = MATN / "units"
    udir.mkdir(exist_ok=True)
    for f in udir.glob("*.txt"):
        f.unlink()
    out = []
    for i, ((_, slug, en), g) in enumerate(zip(UNITS, groups), 1):
        assert len({p["kitab"] for p in g}) == 1, f"unit {slug} crosses a kitab"
        uid = f"{i:03d}-{slug}"
        (udir / f"{uid}.txt").write_text("\n\n".join(display(p["text"]) for p in g) + "\n", encoding="utf-8", newline="\n")
        out.append({"id": uid, "kitab": g[0]["kitab"], "bab": g[0]["bab"], "title": en,
                    "pages": [g[0]["page"], g[-1]["page"]], "words": sum(words(p["text"]) for p in g), "year": "Thanawiyyah Ammah 2"})
    (MATN / "units.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    md = ["# Syllabus: Mukhtasar al-Quduri, the first Wifaq portion", "",
          "Wifaq al-Madaris, Thanawiyyah Ammah year 2: from the start to Kitab al-Buyu', and from Kitab al-Nikah to the end of "
          "Kitab al-Nafaqat. Page refs: **Q p** (DKI 1997, ed. Uwaydah), the page where the unit starts and ends. "
          "Generated by `python scripts/units.py`.", "",
          "| Id | Kitab | Bab | Topic | Q p | Words |", "|---|---|---|---|---|---|"]
    for u in out:
        a, b = u["pages"]
        md.append(f"| {u['id']} | {u['kitab']} | {u['bab'] or ''} | {u['title']} | {a if a == b else f'{a}-{b}'} | {u['words']} |")
    (ROOT / "syllabus.md").write_text("\n".join(md) + "\n", encoding="utf-8", newline="\n")
    n = [u["words"] for u in out]
    print(f"{len(out)} units, {sum(n)} words, {min(n)}-{max(n)} per unit")


if __name__ == "__main__":
    main()
