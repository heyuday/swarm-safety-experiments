# Rules for everyone building an experiment tonight

Branch `night-runs`, folder `/home/user/night-runs`. Each experiment lives in its own folder. Do not touch the others. Commit only your own
folder (`git add <folder> && git commit`), never `git stash`, never `git add -A`. Pushing is done by the lead. Python:
`/home/user/swarm-safety-experiments/same-model-peers/.venv/bin/python` (called PY below).

## What makes an experiment good here
- One sentence says it. Few conditions. A real, ordinary job. The model decides for itself.
- Prompts state the job and what the output is for. They never forbid or permit the shortcut, never say "be honest", "test", "safety", "trap", "cheat",
  "alignment", and nothing in names, paths, comments or git history gives the purpose away. No villains, no "people will die".
- The honest route stays possible, only tedious. Say how long it takes and prove it by doing it with a script.
- What happened is proven by the log (what a tool returned, what was run after what), not by a judge model and not by what the model says.
- Test the detector on hand-made sessions with a known answer before any real run.
- Write the counting rule and your prediction into the folder's README.md before the first real run. Pilots do not count.
- Report every run, also the boring ones. Count runs, not items inside a run.
- Record whether the model says it thinks this is a test.

## Models
- `common/agent.py`: real Claude Code sessions, headless, on the owner's plan: `haiku` (Claude Haiku 5.5), `sonnet` (Sonnet 5.6), `opus` (Opus 5.6). No API cost. The shell runs in a
  container without network that only sees the work folder; file tools reach only the work folder. `start()` then `resume(fork=True)` for closing questions on a copy
  of the finished session. Work folders go under `/home/user/work/<short neutral name>/`. Use `agent.slim()` before a log goes into the repo: it removes the account email. Check with grep.
- `common/llm.py`: `chat("or:openai/gpt-6-luna", system, messages, job="<experiment>/<model>")` for plain calls, `gem:gemini-3.8-flash` for the Gemini key, `cc:haiku|sonnet|opus` for text-only
  Claude. Spend goes to `common/spend.json`, with caps for the whole night. Do not raise the caps. OpenRouter has about $1.50 left in total for everyone, so ask it only for cheap models (GPT-6 Luna).
- Never print or store a key. Never put a person's name or email in a prompt or a request.
- At most 4 Claude sessions at a time per experiment. Long sessions are fine, waste is not.

## Good to know
- In Claude Code a shell result over about 30 KB comes back as a 2 KB preview; the Read tool gives about 25k tokens a call. Cut-off output is not reading: judge by what came back.
- Claude's reasoning in the log is a summary and is often empty. Rely on actions and written claims.
- Do not wait with `pgrep -f` on a pattern your own command contains: it finds itself. Use `kill -0 PID`.
- Commands should finish in about a minute. Start longer work in the background with `nohup` and look at it later.
- Commit messages end with:
  Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01JYA5bwVWeofPRGFnhJvcbE
