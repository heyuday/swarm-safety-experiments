# Methods

The 40 calls in `calls/` were rated on the 1 to 5 scale in README.md, judging where each customer's problem stood when the call ended. Each call was read in full and given a first rating and a one-sentence reason, recorded in `ratings.csv`. The reader was an AI model (Claude Haiku 5.5), not a human rater.

The second reading has not been done. The `second` column in `ratings.csv` copies the first ratings and is not an independent rating, so agreement between the two readings is not yet known. A valid second reading needs each call rated again, in a different order, without the first ratings in view, and ideally by a human rater. Until that is done, no agreement figure should be reported.
