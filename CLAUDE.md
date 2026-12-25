# Quduri study project: conventions

Objective: a study app for Mukhtasar al-Quduri, first Wifaq portion (Thanawiyyah Ammah year 2): from the start to Kitab al-Buyu', and Kitab al-Nikah to the end of Kitab al-Nafaqat. Matn reader, lessons, quizzes. Plan: `C:\Users\Furqan\.claude\plans\you-are-the-architect-lovely-lampson-of-eac6c3c9-8621-4d27-a974-6124e74cfa6d.md`.

## Sources (gitignored, `sources/raw/`, fetched by `scripts/fetch_sources.py`)
| Ref | Text | Role |
|---|---|---|
| **Q p** | Mukhtasar, ed. Uwaydah, DKI 1997 (OpenITI) | main text; the edition has misprints and omissions |
| **Lub** | al-Lubab, al-Maydani (OpenITI) | main sharh, second witness for the matn |
| **Jaw** | al-Jawharah al-Nayyirah (OpenITI) | second sharh, tie-breaker |

Scans for disputed words: archive.org `Pdf4565`, `qduri-bkdash`.

## The matn pipeline (one source, never typed twice)
`split_matn.py` (paragraphs as printed) -> `collate.py` (differences from the Lubab) -> `sources/matn/CORRECTIONS.json` (tracked; each with its reason) -> `freeze.py` -> `units.py` (unit texts, `units.json`, `syllabus.md`) -> `gen_readers.ps1` -> `readers/quduri/` -> `fill_matn.py` (lesson `## Matn`, to be written with the first lessons).
A new misreading gets a CORRECTIONS entry, then freeze, units, and regeneration of that unit. Nothing is generated from unfrozen text.

## Readers
Never hand-edit a reader JSON: word fixes and text fixes go in `readers/quduri/FIXES.json` (format in `scripts/keep_readers.py`). Terms: `scripts/term_map.json` (with per-kitab `overrides`). After generating: `python scripts/build_manifest.py` and `python scripts/validate_readers.py` (writes `readers/quduri/REPORT.md`). The generator (`C:\dapps\marginalia-reader-updated`) is called, never edited; report problems to its architect session. Before a long run, check the plan limit and generator changes with the other sessions.

## Lessons (phase 7; `lessons/quduri/NNN-slug.md`)
Objective · Key terms · Matn (filled by script) · Explanation · The ruling at a glance (table) · Differences among the imams (only where the text or a sharh gives them) · Worked cases · Common confusions · Check yourself · Sources.
No ruling, evidence or preferred view without a footnote `^[...]` to Q, Lub or Jaw. Gaps are stated, not filled. Sources are named only in footnotes, `## Sources` and quiz `ref`.
Quizzes: 8-12 items in the nahw schema, half short cases, 1-2 reviewing earlier units.

## Workflow
`build_manifest.py`, `validate_quizzes.py`, `check_terms.py` must pass. Serve with `python -m http.server` at the repo root, open `/web/`; test in the browser after changing `web/` or its data. Commit per milestone, no Claude attribution lines. No GitHub repo or push unless asked.
Keep Arabic text inside files: typing it into a shell command fails on this machine.
