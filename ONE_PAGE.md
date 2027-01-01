# One page: news crossword engine
Sanchai K B

*(Draft, 1 January 2027. The numbers in [brackets] come from the final run on 2 January.)*

**The idea.** All three readers see every headline, but each reads full articles on only one topic. So everyone should solve a headline
answer, and mostly that topic's fan should solve an answer hidden inside an article. Difficulty is the mix of the two.

**Key choices**
- *News:* the Guardian API, because it gives full, dated articles for any day.
- *AI model:* Gemini 3.5 Flash-Lite writes the clues and plays them, because its free tier allows 500 requests a day.
- *Plain code for anything exact:* it builds the grid, checks that each answer is really in the article, and counts the results.

**How the creator learns.** After each puzzle it counts how often fans and non-fans solve each kind of word, and picks the mix most likely
to give everyone 5 or 6. It also rewrites up to 6 clue-writing lessons after reading what went wrong. Nothing else changes.

**The leak I fixed.** In the first practice, readers who had not read an article still solved 35 of 74 article-only chances (47%), mostly
from general knowledge: LONDON, BALI, CORNWALL. So I had the code mark every *leaked* word, and every *unfair* one that the article's own fan
missed. The creator sees these marks only after it has played. I kept them out of round 1, so that any gain comes from learning.

**What I rejected**
- *Fixing leaks with obscure words.* The creator did this by itself, and answers became dull (GRUMPS, DECKS). Now it is told not to.
- *Trusting the editor's "ok".* It corrected a clue that called the prime minister a mayor, but marked the old clue "ok", so the
  correction was lost. Now its corrected clue is always used, if it follows the rules.

**What the creator learned.** The word mix moved from [first mix] to [last mix]. Its most useful lesson was "[lesson]".

**Did it improve?** On [7] new days, the untrained creator put [x] of [21] scores in the target and the trained one [y]. The average miss went
from [a] to [b], and leaks from [c] to [d]. [Say plainly if the difference is small.] Practice was mixed: the trained creator lost the first
test (3 of 9 against 5 of 9) and won the second (6 of 9 against 3 of 9). The second came before my last fix, the fact check, and used days I
had already tuned on. Both samples are small.

**How the player is unlike a real person.** It remembers every article it read, never gets bored, and knows more than its reader should,
which causes many leaks. It gets one try per word, which is stricter than real life.

**Limits.** The fact check still misses some mistakes. Of the final days, only 1 January was new to me. The creator started from zero.
