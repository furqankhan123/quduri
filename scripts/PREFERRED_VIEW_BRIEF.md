# Adding the selected view to "Differences among the imams"

Project root `c:\dapps\quduri`. Also read the rules in `scripts/LESSON_BRIEF.md`.

For each lesson in your range, make the table under `## Differences among the imams` say, row by row, which view
the commentators select (fatwa, "sahih", "asahh", relied on, chosen by named authorities).

- Table shape: `| Point | Views | Selected view |`. The third cell names the view and, in a few words, the
  strength the source gives it (for example "the two companions'; fatwa is on it"), with a footnote `^[...]`.
- Search for it: `sources/digests/NNN-slug.lub.txt` and `.jaw.txt` at the point concerned; where missing or cut,
  `sources/raw/lubab.txt` / `jawhara.txt`. Look for الفتوى, المختار, الصحيح, الأصح, المعتمد, وبه نأخذ, التصحيح.
  Read the sentence: make sure it refers to this very point.
- Where neither commentary selects a view, write `Not stated`. Never infer one from your own knowledge or from
  which view is listed first. Where they select differently, give both, each with its footnote.
- Rows about other schools (al-Shafi'i, Malik, Zufar): a commentary defending the Hanafi ruling is enough only if
  it actually says which is relied on; otherwise `Not stated`.
- If the section has no table (no differences), leave it. If differences appear as bullets, turn them into the table.
  If the text elsewhere in the lesson states a preference that the sources do not support, fix it.
- If a quiz item contradicts a selected view you found, fix the item.
- Change nothing else. Do not add or edit `## Matn`, `## Sources` page ranges excepted.
- Check: `python scripts/check_terms.py <files>` shows 0 hits. No Arabic in shell commands. No commit.

## Report
Under 10 lines: units done, rows total, rows `Not stated`, and any place where the lesson had been wrong.
