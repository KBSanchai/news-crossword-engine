"""Runs the whole pipeline with made-up news and a simulated player. No keys or internet needed.

This proves the code works. It says nothing about how real puzzles score.
  python tests/test_offline.py [seed]
"""
import random
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import run
from engine import config, creator, llm, news, player
from engine.policy import Policy

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 1
rng = random.Random(SEED)
tmp = Path(tempfile.mkdtemp())
for m in (config, run):
    m.RUNS = tmp / "runs"
run.ROOT, run.POLICY, run.FINAL = tmp, tmp / "runs" / "policy.json", tmp / "final"
(tmp / "runs").mkdir()


def word():
    n = rng.choice([3, 4, 4, 5, 5, 6, 7, 8])
    return "".join(rng.choice("aeiou" if (i % 2) else "bcdlmnprst") for i in range(n))


def fake_news(day):
    arts = []
    for t in config.TOPICS:
        for _ in range(8):
            arts.append({"id": len(arts), "topic": t, "title": " ".join(word().title() for _ in range(5)),
                         "url": "https://example.com/x", "published_date": day,
                         "body": " ".join(word() for _ in range(60))})
    return arts


SECRET = {}   # clue -> (answer, style); known only to this test


def fake_llm(role, system, user):
    if system == creator.WRITE:
        items = []
        parts = re.findall(r"\[article (\d+)\]\nHEADLINE: (.*)\nTEXT: (.*)", user)
        for n, style in re.findall(r"(\d+) (\w+_\w+)", user.split("[article")[0]):
            for _ in range(int(n)):
                i, head, body = rng.choice(parts)
                w = rng.choice((head if style.startswith("headline") else body).split()).upper()
                clue = f"Clue number {len(SECRET)} {rng.random():.6f}"
                SECRET[clue] = (w, style)
                items.append({"article": int(i), "answer": w, "clue": clue, "style": style})
        return {"items": items + [{"article": 0, "answer": "NOTREAL", "clue": "Not in the text", "style": "headline_direct"}, "junk"]}
    if system == creator.EDIT:
        return {"clues": []}
    if system == creator.REFLECT:
        return {"diagnosis": "simulated", "lessons": ["Use one concrete fact in each clue."]}
    # simulated player: finds what is in front of it, less often when the clue is indirect
    seen, guesses = news.tokens(user.split("OPEN WORDS:")[0]), []
    for line in user.split("OPEN WORDS:\n")[1].splitlines():
        wid = line.split()[0]
        clue = next(c for c in SECRET if c in line)
        ans, style = SECRET[clue]
        pattern = re.search(r"letters\) ((?:\S )*\S)  ", line).group(1).replace(" ", "")
        help_ = sum(p != "_" for p in pattern) / len(ans)
        base = (0.95 if style.endswith("direct") else 0.7) if ans in seen else 0.08
        ok = random.Random(f"{SEED}{clue}{len(seen)}{min(seen)}{max(seen)}").random() < base + 0.4 * help_
        guesses.append({"word": wid, "guess": ans if ok else "", "confidence": 90 if ok else 0, "why": "sim"})
    return {"guesses": guesses}


llm.ask, news.load = fake_llm, fake_news

# Faults found in the first real run.
steel = "Steel industry calls on UK government for \u00a32.5bn promised investment"
assert creator.copies_headline("STEEL", "Industry calls on UK government for \u00a32.5bn promised investment", steel)
assert creator.copies_headline("BEDINGHAM", "Brilliant 182 leaves England facing record run chase in South Africa.",
                               "Bedingham\u2019s brilliant 182 leaves England facing record run chase to beat South Africa")
assert not creator.copies_headline("STEEL", "Metal makers want the billions ministers pledged", steel)
assert [creator.verdict(n) for n in (3, 5, 6, 7)] == ["TOO HARD by 2", "ON TARGET", "ON TARGET", "TOO EASY by 1"]
assert news.SKIP.search("Mike Watts obituary") and not news.SKIP.search("Steel industry calls on UK government")

# The player's view must not contain an answer.
real_ask = player.ask_player
def spy(persona, articles, sheet, letters, open_ids):
    assert all(set(w) == {"id", "clue", "row", "col", "direction", "length"} for w in sheet), "answer leaked"
    return real_ask(persona, articles, sheet, letters, open_ids)
player.ask_player = spy

learning, finals, extra = run.days("2026-12-30", 2)
assert len(set(learning + finals + extra)) == 10 and finals[-1] == "2026-12-30"
run.learn(learning); run.final(finals); run.compare(finals, extra)
saved = Policy(__import__("json").loads(run.POLICY.read_text()))
assert saved.rounds == 5 and saved.lessons
assert (tmp / "improvement_log.md").exists()
print("\nOffline test passed. Files are in", tmp)
