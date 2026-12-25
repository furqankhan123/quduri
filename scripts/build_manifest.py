"""Build quizzes/manifest.json: every unit that has a reader or a lesson with its quiz, in book order."""
import json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
units = json.loads((root / "sources" / "matn" / "units.json").read_text(encoding="utf-8"))
out = []
for u in units:
    e = {"id": u["id"], "book": "quduri", "kitab": u["kitab"], "title": u["title"], "year": u["year"]}
    lf = root / "lessons" / "quduri" / f"{u['id']}.md"
    qf = root / "quizzes" / "quduri" / f"{u['id']}.json"
    rf = root / "readers" / "quduri" / f"{u['id']}.json"
    if lf.exists() and qf.exists():
        e["title"] = next((l[2:].strip() for l in lf.read_text(encoding="utf-8").splitlines() if l.startswith("# ")), u["title"])
        e["lesson"] = lf.relative_to(root).as_posix()
        e["quiz"] = qf.relative_to(root).as_posix()
    if rf.exists():
        e["reader"] = rf.relative_to(root).as_posix()
    if "lesson" in e or "reader" in e:
        out.append(e)
(root / "quizzes").mkdir(exist_ok=True)
(root / "quizzes" / "manifest.json").write_text(json.dumps({"lessons": out}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(out), "units in manifest")
