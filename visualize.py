"""Writes docs/index.html: a replay of the last saved run. It only reads saved files and makes no AI or news calls.

  python visualize.py                   the newest run
  python visualize.py practice/run-2    a run that was saved in another folder

It stops with a message if the saved files come from different runs, so the page never mixes them.
"""
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOPIC = {"sports_fan": "sports", "entertainment_fan": "entertainment", "current_affairs_fan": "current_affairs"}
LIMIT = {"sports_fan": 3, "entertainment_fan": 4, "current_affairs_fan": 6}      # misses in a row before giving up
TARGET = (5, 6)


def read(path):
    if not path.exists():
        raise SystemExit(f"{path} is missing. Finish a run first: python run.py all")
    return json.loads(path.read_text(encoding="utf-8"))


def day_name(iso):
    d = date.fromisoformat(iso)
    return f"{d.day} {d:%B %Y}"


def marks(words, plays):
    """Same rule as the engine: leaked = an article-only word solved by someone who did not read that topic,
    unfair = a word tried and missed by the fan who read the full article."""
    out = {"leaked": [], "unfair": [], "leak_chances": 0, "unfair_chances": 0}
    for p in plays:
        tried = {a["word"]: a["correct"] for a in p["attempts"]}
        for w in words:
            if w["topic"] == TOPIC[p["persona"]]:
                out["unfair_chances"] += 1
                if tried.get(w["id"]) is False:
                    out["unfair"].append([w["id"], p["persona"]])
            elif w["style"].startswith("article"):
                out["leak_chances"] += 1
                if tried.get(w["id"]):
                    out["leaked"].append([w["id"], p["persona"]])
    return out


def scores(plays):
    return {p["persona"]: p["words_solved"] for p in plays}


def miss(solved):
    """Average distance from the target. 0 is perfect."""
    return sum(max(TARGET[0] - v, v - TARGET[1], 0) for v in solved.values()) / len(solved)


def load_puzzle(root, name, label, public, day):
    """One puzzle with its plays. `public` is the finished puzzle file, which holds the headlines and links."""
    d, pub = read(root / "runs" / "details" / f"{name}.json"), read(public)
    words, plays = d["puzzle"]["words"], d["plays"]
    if not d["puzzle"]["news_date"] == pub["news_date"] == day or scores(plays) != scores(pub["plays"]):
        raise SystemExit(f"{name} was saved by a different run than the log or comparison. Finish the run, then try again.")
    source = {w["id"]: w["source"] for w in pub["words"]}
    found = marks(words, plays)
    return {"label": label, "date": day_name(day), "grid": d["puzzle"]["grid"],
            "words": [{k: w[k] for k in ("id", "direction", "row", "col", "answer", "clue", "topic", "style")}
                      | {"title": source[w["id"]]["title"], "url": source[w["id"]]["url"]} for w in words],
            "plays": [{"persona": p["persona"], "gave_up": p["gave_up"], "words_solved": p["words_solved"],
                       "attempts": [{k: a[k] for k in ("word", "guess", "correct", "confidence", "why")} for a in p["attempts"]]}
                      for p in plays],
            "leaked": found["leaked"], "unfair": found["unfair"],
            "kept": d["info"]["candidates"], "rejected": d["info"]["rejected_by_code"]}


def load_compare(root):
    """Trained against untrained. The days come from comparison.md, the numbers from the saved plays."""
    md = root / "comparison.md"
    if not md.exists():
        raise SystemExit(f"{md} is missing. Run: python run.py compare")
    rows = re.findall(r"^\| (\d{4}-\d\d-\d\d) \| (.+?) \| (.+?) \|$", md.read_text(encoding="utf-8"), re.M)
    out = {"days": []} | {k: {"inside": 0, "scores": 0, "miss": 0, "leaked": 0, "leak_chances": 0, "unfair": 0, "unfair_chances": 0}
                          for k in ("untrained", "trained")}
    finals = 0
    for day, before, after in rows:
        for i in range(1, 30):       # the same day is saved as final-N and untrained-N, or as extra-N-...
            pair = (f"untrained-{i}", f"final-{i}"), (f"extra-{i}-untrained", f"extra-{i}-trained")
            pair = next((p for p in pair if all((root / "runs" / "details" / f"{n}.json").exists() for n in p)
                         and read(root / "runs" / "details" / f"{p[0]}.json")["puzzle"]["news_date"] == day), None)
            if pair:
                break
        else:
            raise SystemExit(f"The plays for {day} in comparison.md were not saved.")
        finals += pair[1].startswith("final")
        line = {"date": day_name(day)}
        for kind, name, shown in (("untrained", pair[0], before), ("trained", pair[1], after)):
            d = read(root / "runs" / "details" / f"{name}.json")
            s, m, t = scores(d["plays"]), marks(d["puzzle"]["words"], d["plays"]), out[kind]
            if " / ".join(str(s[p]) for p in TOPIC) != shown or d["puzzle"]["news_date"] != day:
                raise SystemExit(f"{name} does not match comparison.md. Run: python run.py compare")
            line[kind] = [s[p] for p in TOPIC]
            t["inside"] += sum(TARGET[0] <= v <= TARGET[1] for v in s.values())
            t["scores"] += len(s)
            t["miss"] += miss(s) / len(rows)
            for k in ("leaked", "unfair"):
                t[k] += len(m[k])
            t["leak_chances"] += m["leak_chances"]
            t["unfair_chances"] += m["unfair_chances"]
        out["days"].append(line)
    for k in ("untrained", "trained"):
        out[k]["miss"] = round(out[k]["miss"], 2)
    return out


def load(root):
    log = read(root / "improvement_log.json")
    puzzles, rounds = [], []
    for r in log["rounds"]:
        n, c = r["round"], r["changes"]
        p = load_puzzle(root, f"round-{n}", f"Round {n}", root / "runs" / "rounds" / f"round-{n}.json", r["news_date"])
        if scores(p["plays"]) != r["words_solved"]:
            raise SystemExit(f"round-{n} does not match improvement_log.json.")
        puzzles.append(p)
        rounds.append({"round": n, "date": p["date"], "solved": r["words_solved"], "saw": c["diagnosis"],
                       "before": c["recipe_before"], "after": c["recipe_after"],
                       "added": c["lessons_added"], "dropped": c["lessons_dropped"]})
    for f in sorted((root / "final").glob("final-*.json")):
        n = f.stem.split("-")[1]
        puzzles.append(load_puzzle(root, f.stem, f"Final puzzle {n}", f, read(f)["news_date"]))
    written = datetime.fromtimestamp((root / "improvement_log.json").stat().st_mtime)
    return {"first_day": puzzles[0]["date"], "last_day": puzzles[-1]["date"], "written": day_name(written.date().isoformat()),
            "model": log["player_model"], "puzzles": puzzles, "rounds": rounds, "compare": load_compare(root),
            "limits": LIMIT, "topics": TOPIC, "target": TARGET}


def page(data):
    """The template with the data placed inside. "<" is written as \\u003c, so saved text can never become part of the page's code."""
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return (HERE / "visualize_page.html").read_text(encoding="utf-8").replace("/*DATA*/null", text)


if __name__ == "__main__":
    folder = HERE / sys.argv[1] if len(sys.argv) > 1 else HERE
    html = page(load(folder))
    out = HERE / "docs" / "index.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out} ({len(html) // 1024} KB). Double-click it to open.")
