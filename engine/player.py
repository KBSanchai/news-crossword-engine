"""The player agent. It never changes, remembers nothing between puzzles and never sees an answer.

ask_player() only gets what a person would see: that persona's news, the clues, and the letters won so far.
play() is the referee. It holds the answers and only tells the player which guesses were right.
"""
import hashlib
import re

from . import llm
from .config import PERSONAS

PROMPT = """You are one ordinary person playing a small news crossword on your phone. Stay in character.
You read full articles only on your favourite topic. For everything else you saw only the headlines below.
You know what an average adult knows, but nothing else about that day's news.
- Answer from what you read, from the crossing letters, or from everyday general knowledge.
- If you cannot say why a word is right, leave the guess empty. Do not guess from specialist knowledge.
- A guess is one word, A-Z, with exactly the length shown, and it must match the letters already filled in.
For every open word give a guess, a confidence from 0 to 100, and where it came from.
Reply with JSON: {"guesses":[{"word":"1A","guess":"WORD","confidence":80,"why":"headline|article|letters|general"}]}"""

SURE = 70
FINGERPRINT = hashlib.sha256((PROMPT + str(SURE) + repr(PERSONAS)).encode()).hexdigest()[:12]


def feed(persona, articles):
    topic = PERSONAS[persona][0]
    full = "\n\n".join(f"{a['title']}\n{a['body']}" for a in articles if a["topic"] == topic)
    heads = "\n".join(f"- {a['title']}" for a in articles if a["topic"] != topic)
    return f"ARTICLES YOU READ IN FULL ({topic}):\n{full}\n\nHEADLINES YOU SAW (nothing more):\n{heads}"


def clue_sheet(puzzle):
    """The public view of a puzzle. Answers, topics, styles and sources are left out."""
    return [{"id": w["id"], "clue": w["clue"], "row": w["row"], "col": w["col"],
             "direction": w["direction"], "length": len(w["answer"])} for w in puzzle["words"]]


def _cells(w):
    dr, dc = (0, 1) if w["direction"] == "across" else (1, 0)
    return [(w["row"] + dr * i, w["col"] + dc * i) for i in range(w["length"])]


def _pattern(w, letters):
    return "".join(letters.get(c, "_") for c in _cells(w))


def ask_player(persona, articles, sheet, letters, open_ids):
    lines = [f"{w['id']} ({w['direction']}, {w['length']} letters) {' '.join(_pattern(w, letters))}  {w['clue']}"
             for w in sheet if w["id"] in open_ids]
    data = llm.ask("player", PROMPT, feed(persona, articles) + "\n\nOPEN WORDS:\n" + "\n".join(lines))
    by_id, out = {w["id"]: w for w in sheet}, {}
    for g in data.get("guesses") or []:
        if not isinstance(g, dict) or g.get("word") not in open_ids:
            continue
        guess = re.sub(r"[^A-Z]", "", str(g.get("guess") or "").upper())
        pattern = _pattern(by_id[g["word"]], letters)
        if len(guess) != len(pattern) or any(p not in ("_", ch) for p, ch in zip(pattern, guess)):
            guess = ""               # it cannot be typed into the grid
        try:
            conf = float(g.get("confidence") or 0)
        except (TypeError, ValueError):
            conf = 0
        out[g["word"]] = (guess, conf if guess else 0, str(g.get("why", ""))[:20])
    return {i: out.get(i, ("", 0, "")) for i in open_ids}


def play(puzzle, articles, persona):
    """One try per word, surest first. The player looks again whenever it has won new letters."""
    limit = PERSONAS[persona][1]
    answers = {w["id"]: w["answer"] for w in puzzle["words"]}
    sheet = clue_sheet(puzzle)
    letters, open_ids = {}, [w["id"] for w in sheet]
    attempts, streak, guesses, fresh = [], 0, {}, True
    while open_ids and streak < limit:
        if fresh:
            guesses, fresh = ask_player(persona, articles, sheet, letters, list(open_ids)), False
        order = sorted(open_ids, key=lambda i: -guesses[i][1])
        batch = [i for i in order if guesses[i][1] >= SURE] or order[:1]
        for i in batch:
            guess, conf, why = guesses[i]
            pattern = _pattern(next(w for w in sheet if w["id"] == i), letters)
            if guess and any(p not in ("_", ch) for p, ch in zip(pattern, guess)):
                fresh = True         # a word just solved contradicts this guess, so think again
                continue
            right = guess == answers[i]
            attempts.append({"word": i, "guess": guess, "correct": right, "confidence": conf, "why": why})
            open_ids.remove(i)
            if right:
                streak, fresh = 0, True
                w = next(w for w in sheet if w["id"] == i)
                letters.update(zip(_cells(w), guess))
            else:
                streak += 1
                if streak >= limit:
                    break
    return {"persona": persona, "attempts": attempts, "gave_up": streak >= limit,
            "words_solved": sum(a["correct"] for a in attempts)}


def play_all(puzzle, articles):
    return [play(puzzle, articles, p) for p in PERSONAS]
