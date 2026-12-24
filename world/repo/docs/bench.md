# Bench days

`bench/instances/` has eight past days in the usual VRPLIB format, one `.vrp` file each. We keep the
same eight so that scores can be compared from one round to the next. How a solver does on them is our
estimate of how it will do on the days to come.

Next to each `.vrp` is a `.sol` with the best routes we know for that day, from long offline runs
(hours per day on a big machine, far more than the depots have at 05:00). `score.py` takes the cost
from it to work out the gap.

## Score

    gap    = (cost - best known cost) / best known cost
    points = 100 - 5 x gap in percent, never below 0

The score is the average over the eight days. Distances are Euclidean, rounded to the nearest integer.
A day scores 0 if a stop is missed or visited twice, a van is over capacity, or the solver runs well
past its 3 seconds.
