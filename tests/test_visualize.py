"""Checks that the replay page shows exactly what was saved. No keys or internet needed.

  python tests/test_visualize.py
The replay code inside the page is run with Node.js if it is installed. Otherwise that one part is skipped, and this says so.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import visualize
from engine import creator
from engine.config import PERSONAS, TARGET

# The page's own copies of the rules must be the engine's rules.
assert visualize.TOPIC == {p: t for p, (t, _) in PERSONAS.items()} and visualize.LIMIT == {p: n for p, (_, n) in PERSONAS.items()}
assert tuple(visualize.TARGET) == tuple(TARGET)

REPLAY = """
const fs = require("fs"), html = fs.readFileSync(0, "utf8");
const data = JSON.parse(html.match(/const DATA = (.*);<\\/script>/)[1]);
const core = html.match(/<script id="core">([\\s\\S]*?)<\\/script>/)[1];
const { stateAt, cellsOf } = new Function(core + "; return { stateAt, cellsOf };")();
let plays = 0, steps = 0;
const must = (ok, what) => { if (!ok) { console.error("FAILED: " + what); process.exit(1); } };
for (const p of data.puzzles) for (const play of p.plays) {
  const limit = data.limits[play.persona], won = new Map(), name = p.label + " " + play.persona;
  for (let k = 0; k <= play.attempts.length; k++) {
    const s = stateAt(p, play, k, limit), a = play.attempts[k - 1];
    if (a && a.correct) cellsOf(p.words.find(w => w.id === a.word)).forEach((c, i) => won.set(c, a.guess[i]));
    must(Object.keys(s.letters).length === won.size && Object.entries(s.letters).every(([c, x]) => won.get(c) === x), name + ": a letter shows before it was won");
    for (const [c, x] of Object.entries(s.letters)) { const [r, q] = c.split(",").map(Number); must(p.grid[r - 1][q - 1] === x, name + ": a letter does not fit the grid"); }
    must(k === play.attempts.length || !s.gaveUp, name + ": gives up too early");
    steps++;
  }
  const end = stateAt(p, play, play.attempts.length, limit);
  must(end.solved === play.words_solved && end.gaveUp === play.gave_up, name + ": ends differently from the saved file");
  must(JSON.stringify(stateAt(p, play, 99, limit)) === JSON.stringify(end), name + ": changes after the last try");
  plays++;
}
console.log(plays + " plays and " + steps + " steps match the saved files");
"""

for folder in (ROOT, ROOT / "practice" / "run-1", ROOT / "practice" / "run-2"):
    if not (folder / "comparison.md").exists():
        continue
    data = visualize.load(folder)
    for p, name in zip(data["puzzles"], [f"round-{r['round']}" for r in data["rounds"]] + ["final-1", "final-2", "final-3"], strict=True):
        saved = json.loads((folder / "runs" / "details" / f"{name}.json").read_text(encoding="utf-8"))
        want = creator.marks(saved["puzzle"]["words"], saved["plays"])
        for k in ("leaked", "unfair"):
            assert p[k] == [[x["word"], x["persona"]] for x in want[k]], f"{name}: {k} words differ from the engine's count"
        assert [q["attempts"] for q in p["plays"]] == [q["attempts"] for q in saved["plays"]], f"{name}: the tries were changed"
    md, c = (folder / "comparison.md").read_text(encoding="utf-8"), data["compare"]
    assert f"| Scores in target | {c['untrained']['inside']} of {c['untrained']['scores']} | {c['trained']['inside']} of {c['trained']['scores']} |" in md
    for title, k in (("Leaked", "leaked"), ("Unfair", "unfair")):
        if f"| {title} |" in md:     # older runs did not count these
            of = {"leaked": "leak_chances", "unfair": "unfair_chances"}[k]
            assert f"| {title} | {c['untrained'][k]} of {c['untrained'][of]} | {c['trained'][k]} of {c['trained'][of]} |" in md
    a, b = map(float, re.search(r"Average miss \| ([\d.]+) \| ([\d.]+)", md).groups())
    assert abs(a - c["untrained"]["miss"]) < .011 and abs(b - c["trained"]["miss"]) < .011
    html = visualize.page(data)
    assert json.loads(re.search(r"const DATA = (.*);</script>", html).group(1)) == json.loads(json.dumps(data))
    assert not re.search(r'(?:src|href)="https?://(?!kbsanchai|github\.com/KBSanchai)', html), "the page loads something from the internet"
    node = shutil.which("node")
    if node:
        r = subprocess.run([node, "-e", REPLAY], input=html, capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stderr
        print(f"{folder.name}: {r.stdout.strip()}")
    else:
        print(f"{folder.name}: saved data matches. Node.js is not installed, so the replay code was SKIPPED.")

# Saved text can never become part of the page's code, and files from different runs are refused.
evil = visualize.load(ROOT); evil["rounds"][0]["saw"] = "</script><b>"
assert "</script><b>" not in visualize.page(evil)
with tempfile.TemporaryDirectory() as t:
    t = Path(t)
    for x in ("final", "improvement_log.json", "comparison.md", "runs/rounds", "runs/details"):
        (shutil.copytree if (ROOT / x).is_dir() else shutil.copy)(ROOT / x, (t / x) if (ROOT / x).is_dir() else t)
    visualize.load(t)
    log = t / "improvement_log.json"
    log.write_text(log.read_text(encoding="utf-8").replace(json.loads(log.read_text(encoding="utf-8"))["rounds"][0]["news_date"], "2020-01-01"), encoding="utf-8")
    try:
        visualize.load(t)
    except SystemExit:
        pass
    else:
        raise AssertionError("files from different runs were accepted")
print("Replay test passed.")
