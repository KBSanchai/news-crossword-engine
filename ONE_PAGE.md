# One page: news crossword engine
Sanchai K B

*(Draft, 1 January 2027. The numbers in [brackets] come from the final run on 2 January.)*

**The idea.** All three readers see every headline, but each reads full articles on only one topic. So a headline answer should be solved by
everyone, and an answer hidden inside an article mostly by that topic's fan. Difficulty is the mix of the two.

**Key choices**
- *News:* the Guardian API, because it gives full, dated articles for any day.
- *AI model:* Gemini 3.5 Flash-Lite writes the clues and plays them. It has a free tier, which allows 500 requests a day.
- *Plain code for anything that must be exact:* it builds the grid, checks that each answer is really in the article, and counts the results.

**How the creator learns.** After each puzzle, two things change and nothing else. It counts how often fans and non-fans solve each kind of
word, and picks the mix most likely to give everyone 5 or 6. It also rewrites up to 6 clue-writing lessons after reading what went wrong.

**The leak we found.** In the first full practice, readers who had not read an article still solved 35 of 74 article-only chances (47%).
For 22 of the 35, the player said it was general knowledge: LONDON, BALI, CORNWALL. Now code marks every *leaked* word and every *unfair*
one (missed by the fan who read the article). The creator sees the marks only after it has played, so round 1 gets no help.

**What we rejected**
- *Fixing leaks with obscure words.* The creator did this by itself, and the answers became dull (GRUMPS, DECKS). It is now told not to.
- *Letting the model judge its own scores.* It called 7 out of 8 "on target". Code now says "too easy by 1".
- *Trusting the editor's "ok".* It corrected a clue that called the prime minister a mayor, but also marked the old clue "ok", so the
  correction was lost. Now the corrected clue is always used, if it follows the rules.

**What the creator learned.** In the final run, the word mix moved from [first mix] to [last mix]. Its most useful lesson was "[lesson]".

**Did it improve?** On [7] new days, the untrained creator put [x] of [21] scores in the target and the trained one [y]. The average miss went
from [a] to [b], and leaks from [c] to [d]. [Say plainly if the difference is small.] Practice results were mixed: in the first practice the
trained creator did worse (3 of 9 against 5 of 9), and in a later test on other days it did better (6 of 9 against 3 of 9). These samples
are small.

**How the player is unlike a real person.** It remembers every article it read, never gets bored, and knows more than its reader should. That
is where many leaks come from. It also gets only one try per word, which is stricter than real life.

**Limits.** The fact check still misses some mistakes. We also practised on news from 24 to 31 December while building this, so of the final
days only 1 January was new to us. The creator itself started from zero.
