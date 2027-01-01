"""The creator agent: reads a day's news, writes candidate words, builds a puzzle, learns from the plays."""
import json
import re
from collections import Counter

from . import grid, llm, news
from .config import PERSONAS, TARGET, TOPICS
from .policy import STYLES

WRITE = """You write clues for a daily news crossword that people play for fun on their phone.
From the articles given, propose answers with clues. Rules:
- An answer is ONE word, 3 to 9 letters, A-Z only, copied from the article: a name, place, team, title word or a vivid noun. Never a dull word like SAID or YEAR.
- Prefer answers of 4 to 7 letters with common letters. They fit the grid more easily.
- A clue is at most 14 words, true according to the article, and has only one sensible answer.
- A clue never contains the answer or a word from the same root, and never says "the article" or "the headline".
- Write the clue in your own words. Never copy the headline with the answer left out.
- Someone who followed that day's news should smile when they get it.
Four styles, set by where the answer appears and how plainly the clue points at it:
- headline_direct: the answer is in the article's HEADLINE and the clue points straight at that story.
- headline_hint: the answer is in the HEADLINE but the clue is playful or indirect, or uses general knowledge about it.
- article_direct: the answer is ONLY in the article text, in no headline. The clue states the fact plainly.
- article_hint: the answer is ONLY in the article text, in no headline. The clue is indirect.
Reply with JSON: {"items":[{"article":<id>,"answer":"WORD","clue":"...","style":"..."}]}"""

EDIT = """You are the editor and fact checker of a news crossword. Check each clue against its article.
Trust only the article. What you remember may be out of date, above all people's jobs, titles and teams.
For each clue, first write down three things:
- answer_is: who or what the answer is in this article, with the job, title or team the article gives.
- clue_is: the kind of person or thing the clue's own words name, for example "a manager" or "a city in Spain".
- proof: a few words copied from the article that support the clue.
Then compare answer_is with clue_is. Rewrite the clue if any of these is true:
- answer_is and clue_is are not the same. If the answer is a player, a clue that names a manager is wrong, even if the story is right.
- It gives a job, title, team, place, number or event that the article does not support. Lasting general knowledge is allowed in a hint.
- It is vague, has other sensible answers of the same length, gives the answer away, or copies the headline.
Otherwise repeat the clue exactly, with no small changes.
Keep the same difficulty style, at most 14 words, in your own words, and never use the answer or a word from the same root.
Reply with JSON: {"clues":[{"id":"1A","answer_is":"...","clue_is":"...","proof":"...","clue":"the clue to use"}]}"""

REFLECT = """You are a crossword creator improving your own clue writing. Three readers just played your puzzle.
Each reads full articles on one topic and only headlines on the rest. You want each to solve 5 or 6 of 8 words.
That only works if words behave as intended:
- A headline word should be solved by everyone.
- An article word is found only inside an article, so it should be solved by that topic's fan and missed by the other two.
Two marks show where this went wrong:
- LEAKED: a reader who did not read that topic still solved an article word. "why" is where that reader says the answer came from.
- UNFAIR: the fan who read the full article tried the word and missed it.
The mix of word styles is handled separately by statistics. Your job is which answers to pick and how to word their clues.
Work out from the marks, the "why" and the wrong guesses what caused each leak and each unfair clue. Then rewrite your list of lessons
so that the next puzzle has fewer of both. Do not fix a leak by making a clue vague or untrue, because that is unfair to the fan.
Do not fix a leak with a dull, obscure or vague word either. The best article answer is a name that fans of that topic know and enjoy
finding, but that other people would not think of. People play this for fun.
- At most 6 lessons, each one sentence and usable on any day's news. Never mention today's names, stories or answers.
- Keep lessons that still hold, drop those the results contradict, add only what this round's evidence supports.
Reply with JSON: {"diagnosis":"two sentences","lessons":["..."]}"""


def _same_root(answer, clue):
    stem = answer[:max(4, len(answer) - 2)]
    return any(t == answer or (len(answer) >= 4 and t.startswith(stem)) for t in news.tokens(clue))


def clue_ok(answer, clue):
    squeezed = re.sub(r"[^a-z]", "", clue.lower())
    return 8 <= len(clue) <= 140 and answer.lower() not in squeezed and not _same_root(answer, clue)


def copies_headline(answer, clue, title, run=5):
    """True if the clue repeats 5 or more headline words in a row, skipping the answer itself."""
    words = lambda text: re.findall(r"[a-z0-9]+", re.sub(r"'s\b", "", news.plain(text.replace("\u2019", "'")).lower()))
    head = [w for w in words(title) if w != answer.lower()]
    mine = words(clue)
    runs = {tuple(head[i:i + run]) for i in range(len(head) - run + 1)}
    return any(tuple(mine[i:i + run]) in runs for i in range(len(mine) - run + 1))


def verdict(solved):
    """Said in words, because the model misread bare scores (it took 7 as on target)."""
    lo, hi = TARGET
    return "ON TARGET" if lo <= solved <= hi else f"TOO EASY by {solved - hi}" if solved > hi else f"TOO HARD by {lo - solved}"


def validate(items, articles):
    """Code, not the model, decides whether an answer is real and where it can be found."""
    by_id = {a["id"]: a for a in articles}
    headlines = set().union(*(news.tokens(a["title"]) for a in articles))
    good, dropped = [], Counter()
    for it in items if isinstance(items, list) else []:
        try:
            art = by_id[int(it["article"])]
            answer, clue, style = str(it["answer"]).strip().upper(), " ".join(str(it["clue"]).split()), it["style"]
        except (KeyError, TypeError, ValueError):
            dropped["bad format"] += 1
            continue
        if not re.fullmatch(r"[A-Z]{3,9}", answer) or style not in STYLES:
            dropped["bad answer or style"] += 1
        elif answer not in news.tokens(art["title"] + " " + art["body"]):
            dropped["not in its article"] += 1
        elif not clue_ok(answer, clue):
            dropped["clue gives it away"] += 1
        elif copies_headline(answer, clue, art["title"]):
            dropped["clue copies the headline"] += 1
        else:
            place = "headline" if answer in headlines else "article"
            good.append({"answer": answer, "clue": clue, "topic": art["topic"], "article": art["id"],
                         "style": f"{place}_{style.split('_')[1]}"})
    return good, dropped


def write_candidates(articles, topic, wanted, lessons, avoid=()):
    arts = [a for a in articles if a["topic"] == topic]
    text = "\n\n".join(f"[article {a['id']}]\nHEADLINE: {a['title']}\nTEXT: {a['body']}" for a in arts)
    ask = ", ".join(f"{n} {s}" for s, n in wanted.items())
    rules = "\n".join(f"- {x}" for x in lessons) or "- none yet"
    extra = f"\nDo not reuse these answers: {', '.join(sorted(avoid))}." if avoid else ""
    data = llm.ask("creator", WRITE, f"Lessons you learned from earlier puzzles:\n{rules}\n\n"
                                     f"Write {ask}. Spread them over different articles.{extra}\n\n{text}")
    return validate(data.get("items"), articles)


def _edit(words, articles):
    by_id = {a["id"]: a for a in articles}
    # The whole article, not an extract: a person's job is often given far from their name.
    parts = [f"[article {i}]\nHEADLINE: {by_id[i]['title']}\nTEXT: {by_id[i]['body']}" for i in sorted({w["article"] for w in words})]
    parts.append("CLUES TO CHECK:\n" + "\n".join(
        f"id {w['id']} | article {w['article']} | answer {w['answer']} | style {w['style']} | clue: {w['clue']}" for w in words))
    data = llm.ask("creator", EDIT, "\n\n".join(parts), temperature=0)   # checking facts should not be random
    new = {str(c.get("id")): c for c in data.get("clues", []) if isinstance(c, dict)}
    changed = 0
    for w in words:
        c = new.get(w["id"])
        clue = " ".join(str(c.get("clue", "")).split()) if c else ""
        # The clue itself decides. An "ok" flag was dropped: the model sometimes fixed a clue and still called the old one ok.
        if (clue and clue != w["clue"] and clue_ok(w["answer"], clue)
                and not copies_headline(w["answer"], clue, by_id[w["article"]]["title"])):
            w["clue"], changed = clue, changed + 1
    return changed


def create(day, articles, policy, puzzle_id):
    """Returns (puzzle, info). The puzzle has no plays yet; info is for the log."""
    recipe = policy.recipe()
    pool, dropped = [], Counter()

    def add(topic, wanted):
        good, bad = write_candidates(articles, topic, wanted, policy.lessons, {w["answer"] for w in pool})
        have = {w["answer"] for w in pool}
        for w in good:
            if w["answer"] not in have:
                have.add(w["answer"])
                pool.append(w)
        dropped.update(bad)

    for t in TOPICS:
        add(t, {s: 3 + 2 * recipe.get((t, s), 0) for s in STYLES})
    wish = policy.score([{"topic": t, "style": s} for (t, s), n in recipe.items() for _ in range(n)])
    built = None
    for extra in range(3):
        built = grid.build(pool, recipe, policy.score, seed=extra)
        if built and policy.score(built[1]) >= 0.8 * wish:
            break
        if extra < 2:                # ask only for the kinds of word that are short
            have = Counter((w["topic"], w["style"]) for w in pool)
            for t in TOPICS:
                short = {s: 5 for s in STYLES if recipe.get((t, s), 0) and have[(t, s)] < 3 * recipe[(t, s)]}
                if short or not built:
                    add(t, short or {s: 3 for s in STYLES})
    if not built:
        raise SystemExit(f"No valid grid for {day} from {len(pool)} candidate words.")
    rows, words = built
    edited = _edit(words, articles)
    puzzle = {"puzzle_id": puzzle_id, "news_date": day, "grid": rows, "words": words}
    got = Counter((w["topic"], w["style"]) for w in words)
    name = lambda c: {f"{t}/{s}": n for (t, s), n in sorted(c.items())}
    return puzzle, {"recipe_wanted": name(recipe), "recipe_used": name(got), "candidates": len(pool),
                    "rejected_by_code": dict(dropped), "clues_edited": edited,
                    "expected_hit_chance": round(policy.score(words), 2)}


def marks(words, plays):
    """Where difficulty control failed. Counted by code, so the log and the model see the same facts.

    leaked: an article-only answer solved by a persona that did not read that topic.
    unfair: a word tried and missed by the fan, who read the full article. A word never reached is not counted.
    """
    out = {"leaked": [], "leak_chances": 0, "unfair": [], "unfair_chances": 0}
    for play in plays:
        topic = PERSONAS[play["persona"]][0]
        tried = {a["word"]: a for a in play["attempts"]}
        for w in words:
            a = tried.get(w["id"])
            found = {"word": w["id"], "answer": w["answer"], "persona": play["persona"]}
            if w["topic"] == topic:
                out["unfair_chances"] += 1
                if a and not a["correct"]:
                    out["unfair"].append(found | {"guess": a["guess"]})
            elif w["style"].startswith("article"):
                out["leak_chances"] += 1
                if a and a["correct"]:
                    out["leaked"].append(found | {"why": a["why"] or "not given"})
    return out


def reflect(policy, puzzle, plays):
    """Updates the policy from one played puzzle and returns what changed, for the log."""
    before_rates, before_lessons, before_recipe = policy.rates(), list(policy.lessons), policy.recipe()
    policy.learn(puzzle["words"], plays)
    found = marks(puzzle["words"], plays)
    flag = {(x["word"], x["persona"]): f" LEAKED (why: {x['why']})" for x in found["leaked"]}
    flag |= {(x["word"], x["persona"]): " UNFAIR" for x in found["unfair"]}
    lines = []
    for w in puzzle["words"]:
        seen = []
        for p in plays:
            a = next((x for x in p["attempts"] if x["word"] == w["id"]), None)
            result = "never reached" if a is None else "solved" if a["correct"] else f"missed (guessed {a['guess'] or 'nothing'})"
            seen.append(f"{p['persona']}: {result}{flag.get((w['id'], p['persona']), '')}")
        lines.append(f"{w['topic']} | {w['style']} | answer {w['answer']} | clue: {w['clue']} | " + "; ".join(seen))
    totals = ", ".join(f"{p['persona']} {p['words_solved']}/8 {verdict(p['words_solved'])}" for p in plays)
    data = llm.ask("creator", REFLECT, f"Totals: {totals} (target {TARGET[0]} or {TARGET[1]})\n"
                   f"LEAKED: {len(found['leaked'])} of {found['leak_chances']} chances. "
                   f"UNFAIR: {len(found['unfair'])} of {found['unfair_chances']} chances.\n\n" + "\n".join(lines)
                   + "\n\nYour current lessons:\n" + json.dumps(policy.lessons, ensure_ascii=False))
    answers = {w["answer"] for w in puzzle["words"]}
    lessons = []
    for x in data.get("lessons") or []:
        x = " ".join(str(x).split())
        if 10 <= len(x) <= 220 and not answers & news.tokens(x):   # no day-specific lessons
            lessons.append(x)
    policy.lessons = lessons[:6] or before_lessons
    name = lambda r: {f"{t}/{s}": n for (t, s), n in sorted(r.items())}
    return {"diagnosis": str(data.get("diagnosis", ""))[:600],
            "solve_rates_before": before_rates, "solve_rates_after": policy.rates(),
            "recipe_before": name(before_recipe), "recipe_after": name(policy.recipe()),
            "lessons_added": [x for x in policy.lessons if x not in before_lessons],
            "lessons_dropped": [x for x in before_lessons if x not in policy.lessons]}
