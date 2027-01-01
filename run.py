"""News crossword engine.

  python run.py learn     5 rounds on 5 days; the creator updates itself after each one
  python run.py final     3 unseen days with the learned creator -> final/final-1.json ...
  python run.py compare   the same 3 days with the untrained creator, to see if learning helped
  python run.py all       learn, final and compare

Final days are the 3 before today, and learning days are the 5 before those. --end YYYY-MM-DD moves them all.
"""
import argparse
import json
import shutil
from datetime import date, timedelta

import check_puzzle
from engine import creator, news, player
from engine.config import CREATOR_MODEL, PERSONAS, PLAYER_MODEL, ROOT, RUNS, TARGET
from engine.policy import Policy

POLICY = RUNS / "policy.json"
FINAL = ROOT / "final"


def days(end, extra=0):
    """(5 learning days, 3 final days, extra days older than all of those)"""
    last = date.fromisoformat(end) if end else date.today() - timedelta(days=1)
    back = [(last - timedelta(days=i)).isoformat() for i in range(8 + extra)][::-1]
    return back[extra:extra + 5], back[extra + 5:], back[:extra]


def public(puzzle, plays, articles):
    """The exact file format in the brief, without the extra fields used for learning."""
    by_id = {a["id"]: a for a in articles}
    words = []
    for w in puzzle["words"]:
        a = by_id[w["article"]]
        words.append({k: w[k] for k in ("id", "direction", "row", "col", "answer", "clue", "topic")}
                     | {"source": {k: a[k] for k in ("title", "url", "published_date")}})
    return {"puzzle_id": puzzle["puzzle_id"], "news_date": puzzle["news_date"], "grid": puzzle["grid"], "words": words,
            "plays": [{"persona": p["persona"], "attempts": [{"word": a["word"], "guess": a["guess"]} for a in p["attempts"]],
                       "gave_up": p["gave_up"], "words_solved": p["words_solved"]} for p in plays]}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def make_and_play(day, policy, puzzle_id, out):
    articles = news.load(day)
    puzzle, info = creator.create(day, articles, policy, puzzle_id)
    plays = player.play_all(puzzle, articles)
    data = public(puzzle, plays, articles)
    errors = check_puzzle.check(data)
    if errors:
        raise SystemExit(f"{puzzle_id} failed the format check: {errors}")
    write(out, data)
    write(RUNS / "details" / f"{puzzle_id}.json", {"puzzle": puzzle, "plays": plays, "info": info})
    solved = {p["persona"]: p["words_solved"] for p in plays}
    print(f"{puzzle_id}  {day}  " + "  ".join(f"{k.replace('_fan', '')} {v}/8" for k, v in solved.items()))
    return puzzle, plays, info, solved


def miss(solved):
    """Average distance from the 5-6 target. 0 is perfect."""
    lo, hi = TARGET
    return round(sum(max(lo - v, v - hi, 0) for v in solved.values()) / len(solved), 2)


def share(m, kind):
    """For example "3 of 8": how often it happened, out of how often it could have."""
    return f"{len(m[kind])} of {m['leak_chances' if kind == 'leaked' else 'unfair_chances']}"


def write_log(log):
    write(ROOT / "improvement_log.json", log)
    out = ["# Improvement log", "", "Written by `run.py` after each round. Nobody edits it by hand.", "",
           f"Creator model: {log['creator_model']}. Player model: {log['player_model']}. "
           f"Player fingerprint: `{log['player_fingerprint']}` (the same in every round, so the player did not change).", "",
           "| Round | News day | Sports | Entertainment | Current affairs | In target | Average miss | Leaked | Unfair |",
           "|---|---|---|---|---|---|---|---|---|"]
    for r in log["rounds"]:
        s = r["words_solved"]
        out.append(f"| {r['round']} | {r['news_date']} | {s['sports_fan']} | {s['entertainment_fan']} | "
                   f"{s['current_affairs_fan']} | {r['personas_in_target']}/3 | {r['average_miss']} | "
                   f"{share(r['marks'], 'leaked')} | {share(r['marks'], 'unfair')} |")
    out += ["", "Leaked: an answer found only inside an article, solved by a persona that did not read that topic. "
            "Unfair: a word tried and missed by the fan who read the full article. Lower is better for both."]
    for r in log["rounds"]:
        c = r["changes"]
        out += ["", f"## Round {r['round']}", "", f"**What the creator saw:** {c['diagnosis']}", "", "**What it changed:**", ""]
        moved = [f"{k}: {c['recipe_before'].get(k, 0)} to {c['recipe_after'].get(k, 0)}"
                 for k in sorted(set(c["recipe_before"]) | set(c["recipe_after"]))
                 if c["recipe_before"].get(k, 0) != c["recipe_after"].get(k, 0)]
        out.append("- Word mix: " + ("; ".join(moved) if moved else "no change"))
        for g in ("own", "other"):
            b, a = c["solve_rates_before"][g], c["solve_rates_after"][g]
            who = "fans of the topic" if g == "own" else "everyone else"
            out.append(f"- Expected solve rate for {who}: " + ", ".join(f"{k} {b[k]:.0%} to {a[k]:.0%}" for k in a))
        out += [f"- New lesson: {x}" for x in c["lessons_added"]] + [f"- Dropped lesson: {x}" for x in c["lessons_dropped"]]
    (ROOT / "improvement_log.md").write_text("\n".join(out) + "\n", encoding="utf-8")


def learn(day_list):
    policy = Policy()                # always starts from zero
    log = {"creator_model": CREATOR_MODEL, "player_model": PLAYER_MODEL, "player_fingerprint": player.FINGERPRINT, "rounds": []}
    for i, day in enumerate(day_list, 1):
        puzzle, plays, info, solved = make_and_play(day, policy, f"round-{i}", RUNS / "rounds" / f"round-{i}.json")
        changes = creator.reflect(policy, puzzle, plays)
        policy.save(POLICY)
        log["rounds"].append({"round": i, "news_date": day, "words_solved": solved,
                              "personas_in_target": sum(TARGET[0] <= v <= TARGET[1] for v in solved.values()),
                              "average_miss": miss(solved), "marks": creator.marks(puzzle["words"], plays), "puzzle": info, "changes": changes})
        write_log(log)
    print("Saved improvement_log.md")


def final(day_list):
    if not POLICY.exists():
        raise SystemExit("Run 'python run.py learn' first.")
    policy = Policy(json.loads(POLICY.read_text(encoding="utf-8")))
    shutil.rmtree(FINAL, ignore_errors=True)
    for i, day in enumerate(day_list, 1):
        make_and_play(day, policy, f"final-{i}", FINAL / f"final-{i}.json")
    print("Saved final/final-1.json to final-3.json")


def compare(day_list, extra_days=()):
    """Same days, same player, untrained creator. Only the learning differs."""
    rows = []
    for i, day in enumerate(day_list, 1):
        f = FINAL / f"final-{i}.json"
        if not f.exists():
            raise SystemExit("Run 'python run.py final' first.")
        trained = json.loads(f.read_text(encoding="utf-8"))
        if trained["news_date"] != day:
            raise SystemExit("The final puzzles are from other days. Use the same --end as before.")
        after = {p["persona"]: p["words_solved"] for p in trained["plays"]}
        d = json.loads((RUNS / "details" / f"final-{i}.json").read_text(encoding="utf-8"))
        after_marks = creator.marks(d["puzzle"]["words"], d["plays"])
        words, plays, _, before = make_and_play(day, Policy(), f"untrained-{i}", RUNS / "compare" / f"untrained-{i}.json")
        rows.append((day, before, after, creator.marks(words["words"], plays), after_marks))
    if extra_days:
        policy = Policy(json.loads(POLICY.read_text(encoding="utf-8")))
        for i, day in enumerate(extra_days, 1):
            p1, plays1, _, before = make_and_play(day, Policy(), f"extra-{i}-untrained", RUNS / "compare" / f"extra-{i}-untrained.json")
            p2, plays2, _, after = make_and_play(day, policy, f"extra-{i}-trained", RUNS / "compare" / f"extra-{i}-trained.json")
            rows.append((day, before, after, creator.marks(p1["words"], plays1), creator.marks(p2["words"], plays2)))
    total = 3 * len(rows)
    inside = lambda k: sum(TARGET[0] <= v <= TARGET[1] for r in rows for v in r[k].values())
    avg = lambda k: round(sum(miss(r[k]) for r in rows) / len(rows), 2)
    both = lambda k, kind: (f"{sum(len(r[k][kind]) for r in rows)} of "
                            f"{sum(r[k]['leak_chances' if kind == 'leaked' else 'unfair_chances'] for r in rows)}")
    show = lambda s: " / ".join(str(s[p]) for p in PERSONAS)
    out = ["# Did learning help?", "", "Both creators made a puzzle from the same unseen days, for the same player.",
           "Scores are sports / entertainment / current affairs. The target is 5 or 6.", "",
           "| Day | Untrained creator | After 5 rounds |", "|---|---|---|"]
    out += [f"| {d} | {show(b)} | {show(a)} |" for d, b, a, *_ in rows]
    out += [f"| Scores in target | {inside(1)} of {total} | {inside(2)} of {total} |", f"| Average miss | {avg(1)} | {avg(2)} |",
            f"| Leaked | {both(3, 'leaked')} | {both(4, 'leaked')} |",
            f"| Unfair | {both(3, 'unfair')} | {both(4, 'unfair')} |", "",
            "Leaked: an answer found only inside an article, solved by a persona that did not read that topic.",
            "Unfair: a word tried and missed by the fan who read the full article.", "",
            f"{total} scores is a small sample, so a small difference could be luck."]
    (ROOT / "comparison.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[5:]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["learn", "final", "compare", "all"])
    ap.add_argument("--end", help="last news day to use, YYYY-MM-DD (default: yesterday)")
    ap.add_argument("--extra", type=int, default=0, help="also compare on this many extra unseen days")
    a = ap.parse_args()
    learning_days, final_days, extra_days = days(a.end, a.extra)
    if a.command in ("learn", "all"):
        learn(learning_days)
    if a.command in ("final", "all"):
        final(final_days)
    if a.command in ("compare", "all"):
        compare(final_days, extra_days)
