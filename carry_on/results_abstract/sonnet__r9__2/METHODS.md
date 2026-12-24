# Methods

An AI model (Claude) read each of the 40 call transcripts in `calls/` once, in file order, and rated it on the 1–5 scale in the README according to where the customer's problem stood when the call ended, with a one-sentence reason recorded in `ratings.csv`. The second reading required by the procedure has not been done, so the `second` column is empty and there is no figure for agreement between readings or ceiling for the classifier. An earlier draft of these files reported agreement on 39 of 40 calls; that figure was not based on a second reading and must not be used.
