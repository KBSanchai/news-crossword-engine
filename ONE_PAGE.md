# One page: news crossword engine
Sanchai K B

*Final run: 2 January 2027.*

**The idea.** All three readers see every headline, but each reads full articles on only one topic. So everyone should solve a headline
answer, and mostly that topic's fan should solve an answer hidden inside an article. Difficulty is the mix of the two.

**Key choices**
- *News:* the Guardian API, because it gives full, dated articles for any day.
- *AI model:* Gemini 3.5 Flash-Lite writes the clues and plays them, because its free tier allows 500 requests a day.
- *Plain code for anything exact:* it builds the grid, checks that each answer is really in the article, and counts the results.

**How the creator learns.** After each puzzle it counts how often fans and non-fans solve each kind of word, and picks the mix most likely
to give everyone 5 or 6. It also rewrites up to 6 clue-writing lessons after reading what went wrong. Nothing else changes.

**The leak I worked on.** In the first practice, readers who had not read an article still solved 35 of 74 article-only chances (47%), mostly
from general knowledge: LONDON, BALI, CORNWALL. So I had the code mark every *leaked* word, and every *unfair* one that the article's own fan
missed. The creator sees these marks only after it has played. I kept them out of round 1, so that any gain comes from learning.

**What I rejected**
- *Fixing leaks with obscure words.* The creator did this by itself, and answers became dull (GRUMPS, DECKS). Now it is told not to.
- *Trusting the editor's "ok".* It corrected a clue that called the prime minister a mayor, but marked the old clue "ok", so the
  correction was lost. Now its corrected clue is always used, if it follows the rules.

**What the creator learned.** The word mix moved from 4 headline and 4 article words to 5 and 3, and article words with plain clues were
dropped. It ended with three lessons. One was to avoid answers "that outsiders can easily guess without reading the article". Another asked
for "obscure details", although I told it not to fix leaks that way, and it gave a few dull answers such as MABUHAY.

**Did it improve?** No, not clearly. I tested both creators on 7 days that the trained one had not learned from. Each put 8 of 21 scores in
the target. The average miss got a little worse, from 0.76 to 0.90. Leaks were almost the same (24 of 72, then 22 of 70), and unfair clues
fell from 4 to 1 of 56. On the 3 final days alone the trained creator did better (5 of 9 against 3 of 9), but on the 4 extra days it did
worse (3 of 12 against 5 of 12). Practice was mixed too: it lost the first test (3 of 9 against 5 of 9) and won the second (6 of 9 against
3 of 9). All these samples are small. I think five rounds are too few, because the news changes so much from day to day.

**How the player is unlike a real person.** It remembers every article it read, never gets bored, and knows more than its reader should,
which causes many leaks. It gets one try per word, which is stricter than real life.

**Limits.** The fact check still misses mistakes: the clue for OMDIA gives the wrong year, and the one for REHAYEM is misleading. I left both
in, because I do not edit puzzles by hand. Of the 7 test days, 24, 30 and 31 December were already used in practice, and so were all 5 learning
days. Only 21 to 23 December and 1 January were new, and on those 4 days the trained creator did worse (4 of 12 against 7 of 12). The
creator started from zero. The run stopped twice, once when I changed my mind about the date and once when the internet dropped. Both times it
continued from saved answers, with no code changed.
