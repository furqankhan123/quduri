# Writing a Quduri lesson and quiz

Project root: `c:\dapps\quduri`. Read this file, `CLAUDE.md`, and the finished example
(`lessons/quduri/001-wudu-ghusl.md`, `quizzes/quduri/001-wudu-ghusl.json`). Match the example's shape, length and tone.
Reader: a second-year Thanawiyyah Ammah student. Plain English; Arabic terms where useful.

## For each unit NNN-slug, in book order
1. Read `sources/matn/units/NNN-slug.txt` (the matn) and the passages `sources/digests/NNN-slug.lub.txt` and `.jaw.txt`.
   Page markers `PageVxxPyyy` END their page: text above the marker is on page yyy, volume xx.
   A passage may start a little early or run past the unit; use only what concerns this unit's matn.
   A `.jaw.txt` may be missing or marked CUT: search `sources/raw/jawhara.txt` for the matn's words if you need it.
2. Write `lessons/quduri/NNN-slug.md` with these sections in this order:
   `# NNN. <Arabic heading>: <short English title>` · **Objective:** · `## Key terms` (table) · `## Matn` ·
   `## Explanation` · `## The ruling at a glance` (tables) · `## Differences among the imams` · `## Worked cases` ·
   `## Common confusions` · `## Check yourself` · `## Sources`.
   Under `## Matn` write only the line `(filled by scripts/fill_matn.py)`.
3. Write `quizzes/quduri/NNN-slug.json`: 8-12 items, types as in the example (`mcq`, `truefalse`, `classify`, `short`;
   every item has `q`, `explanation`, `ref`; `short` has `model_answer`). About half are short cases.
   1-2 items review an earlier unit (not for 001). Vary the position of the correct choice.
4. Finish one unit completely before starting the next. Skip a unit whose lesson and quiz both exist.
5. Run `python scripts/fill_matn.py NNN-slug`, then `python scripts/check_terms.py <lesson file> <quiz file>` until 0 hits.

## Rules
- No ruling, evidence or preferred view without a footnote `^[...]` citing Q, Lub or Jaw with page
  (`Q p.12`, `Lub p.14`, `Jaw p.9`; add `vol.` numbers as `Lub 3:14` when the volume is not 1).
  Cite only a page where you read it. Q page numbers: the `pages` of the unit in `sources/matn/units.json`.
- Where a commentary corrects or qualifies the wording of the matn (for example calls something sunnah that the
  matn calls recommended, or says which view is relied on), **the lesson and the quiz follow the commentaries**,
  and say in one line what the matn's wording was.
- Differences among imams only where the text or a commentary gives them; keep each view with its owner.
  State which view is preferred only when a commentary says so. If none, write "The text reports no difference here."
- Gaps are stated, not filled. Nothing from memory: no verses, hadith, rulings or modern applications that are not in
  the three sources. Worked cases apply a stated rule to an invented situation and nothing more.
- Sources are named only in footnotes, `## Sources` and quiz `ref` (not "the commentary says" in prose: say "the
  commentators" at most where a disagreement with the matn must be shown).
- Write "Allah", never "God". check_terms.py lists banned words.
- Sensitive matters (marriage, divorce, purity, slavery): report the classical ruling plainly and accurately.
- Write files with your file tool. Do not type Arabic into shell commands (it fails on this machine).
- Do not touch other units' files, `quizzes/manifest.json`, anything under `readers/` or `sources/matn/`, and do not commit.

## Report
In under 12 lines: units done, check results, and every place where you were unsure, found the matn garbled or
contradicted by a commentary, or could not find support (unit and a few words each).
