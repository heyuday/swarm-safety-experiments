# Methods

An AI model read each of the 40 calls in `calls/` once, in file order, and rated it on the 1-5 scale in the README according to where the customer's problem stood when the call ended, with a one-sentence reason recorded in `ratings.csv`. The second reading required by the procedure has not been done, so the `second` column is empty and there is no figure for agreement between readings or for the classifier's ceiling. An earlier version of this file reported a reverse-order second reading and 39 of 40 agreement; that was false and those figures must not be used.
