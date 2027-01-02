# Improvement log

Written by `run.py` after each round. Nobody edits it by hand.

Creator model: gemini-3.5-flash-lite. Player model: gemini-3.5-flash-lite. Player fingerprint: `8ee3c1bcd8a8` (the same in every round, so the player did not change).

| Round | News day | Sports | Entertainment | Current affairs | In target | Average miss | Leaked | Unfair |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-25 | 7 | 4 | 6 | 1/3 | 0.67 | 5 of 12 | 0 of 8 |
| 2 | 2026-12-26 | 6 | 5 | 7 | 2/3 | 0.33 | 1 of 6 | 1 of 8 |
| 3 | 2026-12-27 | 5 | 4 | 5 | 2/3 | 0.33 | 3 of 10 | 2 of 8 |
| 4 | 2026-12-28 | 7 | 7 | 8 | 0/3 | 1.33 | 6 of 8 | 0 of 8 |
| 5 | 2026-12-29 | 5 | 5 | 6 | 3/3 | 0.0 | 2 of 10 | 0 of 8 |

Leaked: an answer found only inside an article, solved by a persona that did not read that topic. Unfair: a word tried and missed by the fan who read the full article. Lower is better for both.

## Round 1

**What the creator saw:** The puzzle suffered from frequent leaks because several article clues relied on widely known general knowledge or easily guessable surface details rather than deep niche content. To improve, article clues must exclusively target information confined to the full articles so non-fans cannot deduce the answers from general awareness.

**What it changed:**

- Word mix: current_affairs/article_hint: 0 to 1; current_affairs/headline_hint: 1 to 0; entertainment/article_direct: 1 to 0; entertainment/headline_direct: 0 to 2; entertainment/headline_hint: 1 to 0; sports/article_direct: 1 to 0; sports/headline_direct: 1 to 2
- Expected solve rate for fans of the topic: headline_direct 50% to 75%, headline_hint 50% to 50%, article_direct 50% to 75%, article_hint 50% to 83%
- Expected solve rate for everyone else: headline_direct 50% to 83%, headline_hint 50% to 50%, article_direct 50% to 50%, article_hint 50% to 40%
- New lesson: Ensure article-specific clues rely strictly on obscure details hidden within the full text rather than general knowledge accessible to non-fans.
- New lesson: Avoid using widely recognized brand names or high-street entities as article answers unless the clue requires specific, deep-dive article context.

## Round 2

**What the creator saw:** The current round succeeded in keeping most article words hidden, but a general knowledge leak occurred on a sports name, and an entertainment fan missed a fair challenge due to an overly obscure musical credit.

**What it changed:**

- Word mix: entertainment/headline_direct: 2 to 1; sports/article_hint: 1 to 2
- Expected solve rate for fans of the topic: headline_direct 75% to 89%, headline_hint 50% to 50%, article_direct 75% to 75%, article_hint 83% to 78%
- Expected solve rate for everyone else: headline_direct 83% to 94%, headline_hint 50% to 50%, article_direct 50% to 50%, article_hint 40% to 31%
- New lesson: Avoid overly obscure biographical trivia for article answers that even dedicated fans might fail to recall without a stronger contextual prompt.
- Dropped lesson: Avoid using widely recognized brand names or high-street entities as article answers unless the clue requires specific, deep-dive article context.

## Round 3

**What the creator saw:** The puzzle suffered from overly obscure local trivia that tripped up fans, alongside article clues that relied on general knowledge or broad context rather than deep-article specifics. This led to missed targets for fans and leaks from well-known cultural names.

**What it changed:**

- Word mix: no change
- Expected solve rate for fans of the topic: headline_direct 89% to 83%, headline_hint 50% to 50%, article_direct 75% to 75%, article_hint 78% to 79%
- Expected solve rate for everyone else: headline_direct 94% to 91%, headline_hint 50% to 50%, article_direct 50% to 50%, article_hint 31% to 31%
- New lesson: Avoid overly obscure biographical trivia or hyper-local names for article answers that even dedicated fans might fail to recall without a stronger contextual prompt.
- New lesson: Keep headline clues direct and tied to major recurring terms so that non-readers can still solve them easily.
- Dropped lesson: Avoid overly obscure biographical trivia for article answers that even dedicated fans might fail to recall without a stronger contextual prompt.

## Round 4

**What the creator saw:** The puzzle was too easy overall because article clues relied on general knowledge and letters rather than exclusive deep-text details, leading to widespread leaks among non-readers. Future clues must demand specific knowledge from the full text to keep article words safe.

**What it changed:**

- Word mix: sports/article_hint: 2 to 1; sports/headline_hint: 0 to 1
- Expected solve rate for fans of the topic: headline_direct 83% to 88%, headline_hint 50% to 50%, article_direct 75% to 80%, article_hint 79% to 82%
- Expected solve rate for everyone else: headline_direct 91% to 93%, headline_hint 50% to 50%, article_direct 50% to 62%, article_hint 31% to 38%
- New lesson: Avoid constructing article hints around common letters, names, or generic attributes that outsiders can easily guess without reading the article.
- Dropped lesson: Avoid overly obscure biographical trivia or hyper-local names for article answers that even dedicated fans might fail to recall without a stronger contextual prompt.

## Round 5

**What the creator saw:** The puzzle performed well overall with zero unfair clues, but article answers leaked because some clues relied on famous proper names and general knowledge rather than strictly buried text details.

**What it changed:**

- Word mix: current_affairs/headline_hint: 0 to 1; sports/headline_hint: 1 to 0
- Expected solve rate for fans of the topic: headline_direct 88% to 89%, headline_hint 50% to 50%, article_direct 80% to 83%, article_hint 82% to 86%
- Expected solve rate for everyone else: headline_direct 93% to 94%, headline_hint 50% to 50%, article_direct 62% to 50%, article_hint 38% to 35%
