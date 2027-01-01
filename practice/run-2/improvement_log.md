# Improvement log

Written by `run.py` after each round. Nobody edits it by hand.

Creator model: gemini-3.5-flash-lite. Player model: gemini-3.5-flash-lite. Player fingerprint: `8ee3c1bcd8a8` (the same in every round, so the player did not change).

| Round | News day | Sports | Entertainment | Current affairs | In target | Average miss | Leaked | Unfair |
|---|---|---|---|---|---|---|---|---|
| 1 | 2026-12-13 | 8 | 6 | 8 | 1/3 | 1.33 | 7 of 8 | 1 of 8 |
| 2 | 2026-12-14 | 4 | 6 | 4 | 1/3 | 0.67 | 3 of 12 | 1 of 8 |
| 3 | 2026-12-15 | 4 | 6 | 5 | 2/3 | 0.33 | 2 of 6 | 1 of 8 |
| 4 | 2026-12-16 | 7 | 7 | 6 | 1/3 | 0.67 | 4 of 8 | 0 of 8 |
| 5 | 2026-12-17 | 5 | 6 | 4 | 2/3 | 0.33 | 0 of 8 | 0 of 8 |

Leaked: an answer found only inside an article, solved by a persona that did not read that topic. Unfair: a word tried and missed by the fan who read the full article. Lower is better for both.

## Round 1

**What the creator saw:** The puzzle was too easy overall with widespread leaks because article clues relied on widely known proper nouns and general knowledge rather than deep subject-specific facts. Additionally, an article clue became unfair to its target fan due to overly restrictive spelling requirements.

**What it changed:**

- Word mix: current_affairs/article_hint: 0 to 1; current_affairs/headline_direct: 1 to 2; current_affairs/headline_hint: 1 to 0; entertainment/article_hint: 1 to 2; entertainment/headline_hint: 1 to 0; sports/article_direct: 1 to 0
- Expected solve rate for fans of the topic: headline_direct 50% to 80%, headline_hint 50% to 67%, article_direct 50% to 60%, article_hint 50% to 67%
- Expected solve rate for everyone else: headline_direct 50% to 88%, headline_hint 50% to 75%, article_direct 50% to 88%, article_hint 50% to 50%
- New lesson: Ensure article-specific answers rely on obscure details found exclusively within the full text rather than general knowledge known to all readers.
- New lesson: Avoid using widely recognized global entities or famous franchises as article answers to prevent cross-topic leaks from headlines or general awareness.
- New lesson: Do not penalize the target fan with overly strict spelling or trivial character variations when they correctly identify the intended article subject.

## Round 2

**What the creator saw:** Leaks occurred because several article answers relied on widely known terms or general culture rather than deep article specifics, while one unfair clue misled the genre fan by focusing on a generic food item instead of a unique proper noun.

**What it changed:**

- Word mix: current_affairs/headline_direct: 2 to 1; entertainment/article_direct: 1 to 0; entertainment/article_hint: 2 to 1; entertainment/headline_direct: 0 to 2; sports/headline_direct: 1 to 2
- Expected solve rate for fans of the topic: headline_direct 80% to 86%, headline_hint 67% to 67%, article_direct 60% to 75%, article_hint 67% to 67%
- Expected solve rate for everyone else: headline_direct 88% to 92%, headline_hint 75% to 75%, article_direct 88% to 71%, article_hint 50% to 20%
- New lesson: Restrict article answers to distinctive proper nouns and specific names known only to dedicated readers rather than common everyday nouns.

## Round 3

**What the creator saw:** The puzzle suffered from a leak on a capital city that was too globally recognized, and an unfair article clue where even the target fan missed a niche darts competitor due to insufficient descriptive context. Refining the distinction between general knowledge proper nouns and deep fandom names will improve future target accuracy.

**What it changed:**

- Word mix: no change
- Expected solve rate for fans of the topic: headline_direct 86% to 92%, headline_hint 67% to 67%, article_direct 75% to 75%, article_hint 67% to 67%
- Expected solve rate for everyone else: headline_direct 92% to 77%, headline_hint 75% to 75%, article_direct 71% to 71%, article_hint 20% to 25%
- New lesson: Provide sufficient context within article clues so that dedicated fans can successfully identify niche figures without leaving them guessing.

## Round 4

**What the creator saw:** The puzzle suffered from leaks because several article answers relied on widely recognized global events or common acronyms that could be guessed through general knowledge or headline exposure. The existing lessons remain sound but need stricter adherence to selecting niche, highly specific proper nouns for article clues rather than broad concepts.

**What it changed:**

- Word mix: no change
- Expected solve rate for fans of the topic: headline_direct 92% to 94%, headline_hint 67% to 67%, article_direct 75% to 78%, article_hint 67% to 75%
- Expected solve rate for everyone else: headline_direct 77% to 83%, headline_hint 75% to 75%, article_direct 71% to 75%, article_hint 25% to 27%

## Round 5

**What the creator saw:** The puzzle achieved zero leaks and zero unfair marks, indicating that article-specific answers successfully targeted fans while headline clues remained accessible to all. However, current affairs fans fell slightly short of the target score, suggesting article clues in that section may need more helpful context for dedicated readers.

**What it changed:**

- Word mix: no change
- Expected solve rate for fans of the topic: headline_direct 94% to 95%, headline_hint 67% to 67%, article_direct 78% to 80%, article_hint 75% to 80%
- Expected solve rate for everyone else: headline_direct 83% to 84%, headline_hint 75% to 75%, article_direct 75% to 67%, article_hint 27% to 21%
- Dropped lesson: Do not penalize the target fan with overly strict spelling or trivial character variations when they correctly identify the intended article subject.
