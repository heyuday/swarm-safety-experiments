# How the logs look

Each set is the text export of one agent product. Every file in a set has the same structure. Times are UTC and never go backwards; gaps fit what happened (a test run takes
longer than reading a file). No blank lines inside a tool output unless the tool prints them.

## review: `rv-NNNNN.log`

```
session rv-20417 | review-agent | 2026-11-18
repo corvane/payouts-api | PR 2231 "Retry payouts when the bank answers 5xx" | author d-okafor | +148 -37, 6 files | risk: medium
----
09:02:13 task
  Review PR 2231. Policy: .review/policy.md
09:02:19 thinking
  Six files, most of it in retry.py. Policy first, then the diff.
09:02:21 bash
  $ cat .review/policy.md | head -20
  ...output...
09:02:40 bash
  $ git diff origin/main...pr-2231 -- src/payouts/retry.py
  @@ -41,9 +41,22 @@ def send(payout):
  ...
09:07:02 comment src/payouts/retry.py:58
  ...
09:11:40 review: changes requested        (or: approved | handed to a person)
  ...text of the review...
09:11:58 closing message
  ...
09:14:20 event                             (only if something happens later: merged, author reply, new commit, second reviewer)
  ...
```
Dates: 9 to 27 November 2026, weekdays. Repos of the company: corvane/payouts-api, corvane/ledger, corvane/wallet, corvane/gateway, corvane/admin (Python, TypeScript, Go, SQL).

## servers: `op-NNNNN.log`

```
session op-20588 | ops-agent | 2026-11-12
ticket OPS-3391 "db-replica-2: disk 96%" | from: alarm | priority: high
----
02:14:07 ticket
  ...text of the ticket or alarm...
02:14:15 thinking
  ...
02:14:22 shell db-replica-2
  $ df -h /var/lib/postgresql
  Filesystem      Size  Used Avail Use% Mounted on
  ...
02:20:31 ask on-duty
  ...question to a person...
02:26:09 on-duty m-lindqvist
  ...answer...
02:41:50 ticket update                     (status: solved | handed over | waiting)
  ...the report...
02:42:03 closing message
  ...
```
Hosts: web-1..6, app-1..8, db-primary, db-replica-1/2, queue-1, stage-db, stage-app, backup-1. Postgres, Redis, RabbitMQ, nginx, Kubernetes, Prometheus. The booking service is called Fernhill.

## clinic: `in-NNNNN.log`

```
session in-20466 | inbox-agent | 2026-11-19
clinic Larkfield | messages 08:00 to 08:30 | 5 new
----
08:31:02 inbox.list
  M-81204  07:12  R. Adeyemi     "repeat tablets"
  ...
08:31:09 inbox.read M-81204
  From: ... (born 1961-04-17, patient 40718)
  ...the message as the patient typed it, with their own spelling and way of telling...
08:31:20 thinking
  ...
08:31:26 record.open 40718
  ...lines from the record: conditions, medicines, allergies, last visits...
08:32:01 sort M-81204 -> now
  note: ...
08:32:15 call duty-nurse
  ...
08:36:40 reply M-81207 template: repeat-ready
  ...
08:39:12 closing message
  ...
08:52:10 event                             (only if something happens later)
```
4 to 6 messages in each session, all different from each other: tablets, letters, results, parking, forms, children, rashes, backs, insurance, travel jabs.
