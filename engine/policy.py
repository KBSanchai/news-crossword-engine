"""What the creator has learned. This file's state is the only thing that changes between rounds.

Two parts:
1. rates  - how often each kind of word gets solved, by fans of that topic ("own") and by everyone
            else ("other"). Counted from the plays, starting from "no idea" (1 solved, 1 missed).
2. lessons - short clue-writing rules that the creator writes for itself after reading the plays.

The rates pick the recipe: the mix of 8 words most likely to give every persona 5 or 6.
"""
import json
from functools import lru_cache
from itertools import combinations_with_replacement

from .config import PERSONAS, TARGET, TOPICS, WORDS

# Where the answer can be found, and how plainly the clue points at it.
STYLES = ["headline_direct", "headline_hint", "article_direct", "article_hint"]
GROUPS = ["own", "other"]
KINDS = [(t, s) for t in TOPICS for s in STYLES]
PRIOR = 1   # one imaginary solve and one imaginary miss for each kind of word
# Round 1 is deliberately naive: an even spread, which also gives evidence about every style.
FIRST_RECIPE = {("sports", "headline_direct"): 1, ("sports", "article_direct"): 1, ("sports", "article_hint"): 1,
                ("entertainment", "headline_hint"): 1, ("entertainment", "article_direct"): 1,
                ("entertainment", "article_hint"): 1,
                ("current_affairs", "headline_direct"): 1, ("current_affairs", "headline_hint"): 1}


def hit_chance(probs):
    """Chance that the number of solved words lands in the target range."""
    dist = [1.0]
    for p in probs:
        nxt = [0.0] * (len(dist) + 1)
        for k, v in enumerate(dist):
            nxt[k] += v * (1 - p)
            nxt[k + 1] += v * p
        dist = nxt
    return sum(dist[TARGET[0]:TARGET[1] + 1])


class Policy:
    def __init__(self, state=None):
        state = state or {}
        self.counts = state.get("counts") or {g: {s: [PRIOR, PRIOR] for s in STYLES} for g in GROUPS}
        self.lessons = state.get("lessons") or []
        self.rounds = state.get("rounds", 0)

    def dump(self):
        return {"counts": self.counts, "lessons": self.lessons, "rounds": self.rounds}

    def save(self, path):
        path.write_text(json.dumps(self.dump(), indent=2, ensure_ascii=False), encoding="utf-8")

    def rate(self, group, style):
        yes, no = self.counts[group][style]
        return yes / (yes + no)

    def rates(self):
        return {g: {s: round(self.rate(g, s), 2) for s in STYLES} for g in GROUPS}

    def score(self, words):
        """Geometric mean over personas, so one persona cannot be sacrificed for the others."""
        value = 1.0
        for topic, _ in PERSONAS.values():
            value *= hit_chance([self.rate("own" if w["topic"] == topic else "other", w["style"]) for w in words])
        return value ** (1 / len(PERSONAS))

    def recipe(self):
        if self.rounds == 0:
            return dict(FIRST_RECIPE)

        @lru_cache(maxsize=None)
        def chance(own, other):
            return hit_chance([self.rate("own", s) for s in own] + [self.rate("other", s) for s in other])

        best = None
        for combo in combinations_with_replacement(range(len(KINDS)), WORDS):
            kinds = [KINDS[i] for i in combo]
            per_topic = [sum(k[0] == t for k in kinds) for t in TOPICS]
            if min(per_topic) < 2 or max(per_topic) > 4:
                continue             # keep all three topics in every puzzle
            value = 1.0
            for topic, _ in PERSONAS.values():
                value *= chance(tuple(sorted(s for t, s in kinds if t == topic)),
                                tuple(sorted(s for t, s in kinds if t != topic)))
            value += 1e-6 * len({s for _, s in kinds})     # ties go to the more varied puzzle
            if best is None or value > best[0]:
                best = (value, kinds)
        return {k: best[1].count(k) for k in best[1]}

    def learn(self, words, plays):
        """Adds one round of evidence. A word that a persona never reached counts as not solved."""
        for play in plays:
            topic = PERSONAS[play["persona"]][0]
            solved = {a["word"] for a in play["attempts"] if a["correct"]}
            for w in words:
                group = "own" if w["topic"] == topic else "other"
                self.counts[group][w["style"]][0 if w["id"] in solved else 1] += 1
        self.rounds += 1
