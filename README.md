# Quduri study app

Mukhtasar al-Quduri, the first Wifaq portion (Thanawiyyah Ammah year 2): from the start to Kitab al-Buyu' (purity, prayer, zakah, fasting, hajj) and Kitab al-Nikah to the end of Kitab al-Nafaqat (marriage and divorce). 70 units.

**This is a study aid, not a source of fatwa.** Translations, i'rab, lessons and quizzes are AI-generated and may be wrong. No teacher has checked them. Ask a scholar before acting on a ruling.

Live: https://furqankhan123.github.io/quduri/

## Run
In this folder:

    python -m http.server

then open http://localhost:8000/web/

## What is in it
- **Matn reader** for every unit: tap a word for its meaning and i'rab; switch to "Full i'rab" for a table. Markers flag alternative readings.
- **Lesson** per unit: key terms, matn, explanation, ruling tables, differences among the imams with the view the commentators select, worked cases, common confusions, review questions, sources.
- **Quiz** per unit, with missed questions kept for review.
- **Search** over lessons, matn and the glossary. Glossary terms show a tooltip in lessons.

## Sources
| Ref | Text |
|---|---|
| Q | al-Quduri, *al-Mukhtasar*, ed. Uwaydah, Dar al-Kutub al-'Ilmiyyah, 1997 (digital text from OpenITI) |
| Lub | al-Maydani, *al-Lubab* (OpenITI) |
| Jaw | al-Haddadi, *al-Jawharah al-Nayyirah* (OpenITI) |

The printed edition of the matn has misprints and omissions; each correction and its reason is in `sources/matn/CORRECTIONS.json`. Page numbers in footnotes come from the digital texts and have not been checked against scans.

## Rebuilding
| Step | Command |
|---|---|
| fetch the source texts | `python scripts/fetch_sources.py` |
| split, compare, freeze, cut into units | `split_matn.py`, `collate.py`, `freeze.py`, `units.py` |
| generate readers | `pwsh scripts/gen_readers.ps1` (needs the marginalia generator) |
| fill lesson matn | `python scripts/fill_matn.py` |
| manifest and glossary | `python scripts/build_manifest.py`, `python scripts/build_glossary.py` |
| checks | `validate_readers.py`, `validate_quizzes.py`, `check_terms.py` |

Hand fixes to readers go in `readers/quduri/FIXES.json`, never in the reader files. Writing rules for lessons are in `scripts/LESSON_BRIEF.md`. Status is in `PROGRESS.md`; units are listed in `syllabus.md`.
