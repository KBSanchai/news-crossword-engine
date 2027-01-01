"""Places words in the 9x9 grid. Plain search, because an LLM cannot be trusted to line letters up."""
import random

from .config import PER_TOPIC, SIZE, TOPICS, WORDS


def _fits(cells, word, r, c, dr, dc):
    """Returns the number of crossings, or -1 if the placement is illegal."""
    n = len(word)
    er, ec = r + dr * (n - 1), c + dc * (n - 1)
    if r < 0 or c < 0 or er >= SIZE or ec >= SIZE:
        return -1
    if (r - dr, c - dc) in cells or (er + dr, ec + dc) in cells:
        return -1
    cross = 0
    for i, ch in enumerate(word):
        y, x = r + dr * i, c + dc * i
        if (y, x) in cells:
            letter, dirs = cells[(y, x)]
            if letter != ch or (dr, dc) in dirs:
                return -1
            cross += 1
        elif (y + dc, x + dr) in cells or (y - dc, x - dr) in cells:
            return -1                # would touch a neighbour and make an unlisted word
    return cross


def _put(cells, word, r, c, dr, dc):
    for i, ch in enumerate(word):
        key = (r + dr * i, c + dc * i)
        cells[key] = (ch, cells.get(key, (ch, frozenset()))[1] | {(dr, dc)})


def _allowed(item, placed, per_article):
    """Would adding this word still leave a puzzle that keeps every limit?"""
    fewest, most = PER_TOPIC
    count = {t: 0 for t in TOPICS}
    for p in placed:
        count[p[0]["topic"]] += 1
    count[item["topic"]] += 1
    if count[item["topic"]] > most or sum(p[0]["article"] == item["article"] for p in placed) >= per_article:
        return False
    # Keep enough places free for the topics that are still short.
    return sum(max(0, fewest - n) for n in count.values()) <= WORDS - len(placed) - 1


def _attempt(queue, rng, per_article):
    cells, placed, crossings = {}, [], 0
    for _ in range(3):               # words that did not fit get another chance later
        waiting = []
        for item in queue:
            if len(placed) == WORDS:
                return cells, placed, crossings
            if not _allowed(item, placed, per_article):
                waiting.append(item)
                continue
            w, options = item["answer"], []
            if not placed:
                dr, dc = rng.choice([(0, 1), (1, 0)])
                r = rng.randint(0, SIZE - 1 - dr * (len(w) - 1))
                c = rng.randint(0, SIZE - 1 - dc * (len(w) - 1))
                options = [(1, r, c, dr, dc)]
            else:
                for (y, x), (ch, dirs) in cells.items():
                    if len(dirs) > 1:
                        continue
                    (a, b), = dirs
                    for i, letter in enumerate(w):
                        if letter == ch:
                            r, c = y - b * i, x - a * i
                            k = _fits(cells, w, r, c, b, a)
                            if k > 0:
                                options.append((k, r, c, b, a))
            if not options:
                waiting.append(item)
                continue
            k, r, c, dr, dc = max(options, key=lambda o: o[0] + rng.random() * 1.5)
            crossings += k if placed else 0
            _put(cells, w, r, c, dr, dc)
            placed.append((item, r, c, (dr, dc)))
        queue = waiting
    return (cells, placed, crossings) if len(placed) == WORDS else None


def number(cells, placed):
    """Standard numbering: left to right, top to bottom, counting only cells where a word starts."""
    starts = sorted({(r, c) for _, r, c, _ in placed})
    n = {s: i + 1 for i, s in enumerate(starts)}
    words = []
    for item, r, c, d in placed:
        across = d == (0, 1)
        words.append({**item, "id": f"{n[(r, c)]}{'A' if across else 'D'}",
                      "direction": "across" if across else "down", "row": r + 1, "col": c + 1})
    words.sort(key=lambda w: (int(w["id"][:-1]), w["id"][-1]))
    rows = ["".join(cells[(r, c)][0] if (r, c) in cells else "#" for c in range(SIZE)) for r in range(SIZE)]
    return rows, words


def build(pool, recipe, score, seed=0, tries=2500, per_article=2):
    """Best grid found in a fixed number of tries, so the same input always gives the same puzzle.

    pool: candidate words. recipe: {(topic, style): count} the creator wants.
    score(words) -> how well a set of 8 words should hit the target, higher is better.
    The recipe is a wish. The limits on words per topic and per article are rules: no grid is better than a broken one.
    """
    rng, best = random.Random(seed), None
    for _ in range(tries):
        items = pool[:]
        rng.shuffle(items)
        need, first, rest = dict(recipe), [], []
        for it in items:
            k = (it["topic"], it["style"])
            if need.get(k, 0) > 0:
                need[k] -= 1
                first.append(it)
            else:
                rest.append(it)
        got = _attempt(first + rest, rng, per_article)
        if not got:
            continue
        cells, placed, crossings = got
        chosen = [p[0] for p in placed]
        if len({w["answer"] for w in chosen}) < WORDS:
            continue
        value = score(chosen) + 0.01 * crossings
        if best is None or value > best[0]:
            best = (value, cells, placed)
    return number(best[1], best[2]) if best else None
