# News crossword engine

Two agents. The **creator** turns one day's news into a 9x9 crossword with 8 connected words. The **player** solves it as three
personas. After each puzzle the creator reads how they played and updates itself, aiming for each persona to solve 5 or 6 words.

Play the final puzzles: https://kbsanchai.github.io/news-crossword-game/ (the game's code: https://github.com/KBSanchai/news-crossword-game)

Watch a replay of a saved run, with the three AI fans playing side by side: https://kbsanchai.github.io/news-crossword-engine/

**Status:** these are the final results, from the run on 2 January 2027. The final puzzles are for 30 and 31 December 2026 and 1 January 2027.
On 7 test days, the trained and untrained creators each put 8 of 21 scores in the target, so learning made no clear difference
(`comparison.md`). Earlier practice runs are kept in `practice/`.

## Run it

Needs Python 3.10 or newer. There is nothing to install.

1. Get a free Guardian key (open-platform.theguardian.com/access) and an LLM key. The default is Gemini, from Google AI Studio.
2. Copy `.env.example` to `.env` and fill in both keys.
3. Run:

```
python tests/test_offline.py          # checks the code, no keys needed
python run.py learn                   # 5 rounds, fully automatic
python run.py final                   # 3 unseen days
python run.py compare --extra 4       # trained and untrained creators on 7 unseen days
python check_puzzle.py final/final-1.json final/final-2.json final/final-3.json
python preview.py final/final-1.json  # playable page
python visualize.py                   # rebuilds the replay page, docs/index.html
python tests/test_visualize.py        # checks the replay against the saved files, needs Node
```

If a quota runs out, run the same command again. Finished calls are cached in `runs/cache`. Delete that folder for a fresh run.
Any OpenAI-compatible service works, including Ollama, by changing `.env`.

## How it works

```
Guardian news -> creator writes candidates -> code checks them -> grid search -> creator edits clues
                        ^                                                                |
                        |                                                                v
              word mix + lessons  <-  creator reads the plays  <-  player as 3 personas (no answers)
```

**The main idea.** Every persona sees all headlines, but only its own topic's full articles. So an answer in a headline can be
solved by everyone, and an answer found only in an article mostly by that topic's fans. Difficulty is a mix of the two.

**What the creator learns** (`runs/policy.json`):
- *Solve rates.* For four kinds of word (answer in a headline or only in an article, clue direct or indirect), it counts how often fans
  and non-fans solve them. It starts with no opinion, then picks the mix of 8 words most likely to put all three personas at 5 or 6.
- *Lessons.* It reads the misses and wrong guesses and rewrites its own short list of clue-writing rules, which goes into the next prompt.
  Code marks two faults for it: *leaked* (an article-only answer solved by someone who did not read that topic) and *unfair* (a word
  missed by the fan who read the article). The first round's prompt says nothing about them.

**What code does instead of the model:** finds where each answer really appears, rejects answers that are not in the news and clues that
give the answer away, and builds the grid.

**Keeping the player honest:** `clue_sheet()` strips answers, topics, styles and sources before the player sees a puzzle. Its prompt
is fixed, and its fingerprint is in the log. It gets one try per word, surest first, and sees crossing letters only from words it solved.

| File | Job |
|---|---|
| `run.py` | commands, output files and the improvement log |
| `engine/creator.py` | writes, edits and learns |
| `engine/policy.py` | solve rates and the choice of word mix |
| `engine/player.py` | personas and referee |
| `engine/grid.py` | grid search |
| `engine/news.py`, `engine/llm.py` | news and model calls |
| `visualize.py`, `visualize_page.html` | replay page, made only from saved files, no AI or news calls |
