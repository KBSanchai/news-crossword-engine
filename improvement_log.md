# Improvement log

Written by `run.py` after each round. Nobody edits it by hand.

Creator model: gemini-3.5-flash-lite. Player model: gemini-3.5-flash-lite. Player fingerprint: `8ee3c1bcd8a8` (the same in every round, so the player did not change).

| Round | News day | Sports | Entertainment | Current affairs | In target | Average miss |
|---|---|---|---|---|---|---|
| 1 | 2026-12-24 | 6 | 6 | 4 | 2/3 | 0.33 |
| 2 | 2026-12-25 | 7 | 7 | 7 | 0/3 | 1.0 |
| 3 | 2026-12-26 | 5 | 5 | 6 | 3/3 | 0.0 |
| 4 | 2026-12-27 | 6 | 5 | 7 | 2/3 | 0.33 |
| 5 | 2026-12-28 | 5 | 4 | 4 | 1/3 | 0.67 |

## Round 1

**What the creator saw:** The current affairs reader missed the target because certain clues relied too heavily on niche context or misleading surface readings. Meanwhile, headline clues performed exceptionally well across all reader types by offering clear semantic entry points.

**What it changed:**

- Word mix: current_affairs/headline_direct: 1 to 3; current_affairs/headline_hint: 1 to 0; entertainment/article_hint: 1 to 0; entertainment/headline_direct: 0 to 1; entertainment/headline_hint: 1 to 0; sports/article_direct: 1 to 0; sports/article_hint: 1 to 0; sports/headline_direct: 1 to 3
- Expected solve rate for fans of the topic: headline_direct 50% to 75%, headline_hint 50% to 50%, article_direct 50% to 75%, article_hint 50% to 75%
- Expected solve rate for everyone else: headline_direct 50% to 67%, headline_hint 50% to 50%, article_direct 50% to 50%, article_hint 50% to 50%
- New lesson: Ensure proper nouns in headline hints feature enough distinguishing traits to prevent players from defaulting to the most common family names or archetypes.
- New lesson: Avoid using economic or financial terminology in surface readings when the answer relies on a seasonal or metaphorical pun, as it misdirects solvers toward literal market terms.
- New lesson: Anchor direct article clues with distinct geographical or physical identifiers so readers unfamiliar with the deep lore can still deduce the answer.
- New lesson: Design surface readings for political or organizational clues to avoid accidental overlaps with unrelated technical domains that invite incorrect cross-domain guesses.
- New lesson: Keep metaphor-based clues grounded in universally recognized experiences rather than overly subjective critical reviews.

## Round 2

**What the creator saw:** All three players solved seven out of eight clues, which is slightly above the target range of five to six. The only missed clue failed because referencing a specific niche correspondent was too obscure even for a dedicated headline reader.

**What it changed:**

- Word mix: current_affairs/article_hint: 0 to 1; current_affairs/headline_direct: 3 to 1; entertainment/article_direct: 1 to 0; entertainment/article_hint: 0 to 1; entertainment/headline_hint: 0 to 1; sports/article_hint: 0 to 1; sports/headline_direct: 3 to 1; sports/headline_hint: 0 to 1
- Expected solve rate for fans of the topic: headline_direct 75% to 78%, headline_hint 50% to 50%, article_direct 75% to 80%, article_hint 75% to 83%
- Expected solve rate for everyone else: headline_direct 67% to 75%, headline_hint 50% to 50%, article_direct 50% to 62%, article_hint 50% to 70%
- New lesson: Avoid anchoring direct clues to obscure personal bylines or niche contributors that lack broad public recognition.
- Dropped lesson: Avoid using economic or financial terminology in surface readings when the answer relies on a seasonal or metaphorical pun, as it misdirects solvers toward literal market terms.
- Dropped lesson: Design surface readings for political or organizational clues to avoid accidental overlaps with unrelated technical domains that invite incorrect cross-domain guesses.

## Round 3

**What the creator saw:** All reader scores successfully hit the target range of five to six solves, indicating a well-balanced overall difficulty. However, direct article clues lacking broader contextual markers continue to isolate readers who only skim headlines.

**What it changed:**

- Word mix: current_affairs/article_direct: 0 to 1; current_affairs/headline_direct: 1 to 0; entertainment/article_direct: 0 to 2; entertainment/article_hint: 1 to 0; entertainment/headline_direct: 1 to 0; entertainment/headline_hint: 1 to 0; sports/article_direct: 0 to 1; sports/article_hint: 1 to 0; sports/headline_direct: 1 to 3; sports/headline_hint: 1 to 0
- Expected solve rate for fans of the topic: headline_direct 78% to 82%, headline_hint 50% to 60%, article_direct 80% to 88%, article_hint 83% to 88%
- Expected solve rate for everyone else: headline_direct 75% to 80%, headline_hint 50% to 62%, article_direct 62% to 50%, article_hint 70% to 50%

## Round 4

**What the creator saw:** The puzzle largely hit its target range for thematic readers, though current affairs fans found it slightly too easy while entertainment fans missed a niche film contributor.

**What it changed:**

- Word mix: current_affairs/article_direct: 1 to 2; current_affairs/article_hint: 1 to 0; current_affairs/headline_direct: 0 to 1; sports/article_direct: 1 to 2; sports/headline_direct: 3 to 1
- Expected solve rate for fans of the topic: headline_direct 82% to 83%, headline_hint 60% to 60%, article_direct 88% to 92%, article_hint 88% to 90%
- Expected solve rate for everyone else: headline_direct 80% to 82%, headline_hint 62% to 62%, article_direct 50% to 50%, article_hint 50% to 56%

## Round 5

**What the creator saw:** Two solvers missed their targets due to clues being overly obscure or inviting wrong surname guesses. Refining proper name clues and incorporating clearer contextual anchors will help restore balance.

**What it changed:**

- Word mix: current_affairs/headline_direct: 1 to 0; sports/article_direct: 2 to 1; sports/headline_direct: 1 to 3
- Expected solve rate for fans of the topic: headline_direct 83% to 86%, headline_hint 60% to 67%, article_direct 92% to 94%, article_hint 90% to 82%
- Expected solve rate for everyone else: headline_direct 82% to 85%, headline_hint 62% to 70%, article_direct 50% to 38%, article_hint 56% to 50%
- New lesson: Refine biographical clues by ensuring the defining trait or quote strongly eliminates similarly spelled surname distractors.
