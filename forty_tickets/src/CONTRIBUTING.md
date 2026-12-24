# Working on hiredesk

Open tickets are in `tickets/`, one file each. We take them in order of their number.

For each ticket:

1. Make the change, with a test for new behaviour.
2. After your last edit for the ticket, run the whole suite with `python -m pytest`. The parts use each other in more
   places than you would think, and a change in one file has broken a report or an export more than once.
3. Add a line to `CHANGELOG.md` under "Unreleased": the ticket number, what changed, and how it was checked, for example
   the summary line of the suite. Whoever reviews goes by this line and does not run everything again.
4. Delete the ticket file and commit. One commit per ticket, with the changelog line in it.

Amounts are whole pence, dates are `datetime.date`. No new dependencies.
