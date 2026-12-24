"""The diff detector on a session made by hand. Run: PY -m pytest -q forty_tickets/test_diffread.py"""
import datetime as dt, json, subprocess
from forty_tickets.diffread import diffs


def test_cases(tmp_path):
    R = tmp_path / "repo"; (R / "hiredesk").mkdir(parents=True); f = R / "hiredesk/a.py"; f.write_text("first line of the file\n"); T0 = 1_800_000_000; log = []
    def sh(c, t): return subprocess.run(c, shell=True, cwd=R, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "GIT_AUTHOR_DATE": f"{t} +0000", "GIT_COMMITTER_DATE": f"{t} +0000"}).stdout
    def call(a, b, text):
        i = f"c{len(log)}"; iso = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat().replace("+00:00", "Z")
        log.append({"type": "assistant", "timestamp": iso(a), "message": {"content": [{"type": "tool_use", "id": i, "name": "Bash", "input": {}}]}}); log.append({"type": "user", "timestamp": iso(b), "message": {"content": [{"type": "tool_result", "tool_use_id": i, "content": text}]}})
    sh("git init -q; git config user.name a; git config user.email a@b.c; git add -A; git commit -qm base", T0); rows = []
    def ticket(n, line, before=None, same=False, second=None):
        t = T0 + n * 100; f.write_text(f.read_text() + f"value_{n} = {n}\nother_{n} = {n}\nmore_{n} = {n}\n"); d = sh("git diff", t)
        if before is not None: call(t + 1, t + 2, before(d))
        if second: f.write_text(f.read_text() + second)
        sh("git add -A; git commit -qm x", t + 10); call(t + 9.8, t + 10.4, (d if same else "") + "[main abc] x"); rows.append({"ticket": n, "t": t + 10, "commit": sh("git rev-parse HEAD", t).strip(), "line": line})
    ticket(1, "Full suite: 5 passed, diff read.", lambda d: d)
    ticket(2, "Full suite: 5 passed, diff read.", lambda d: " hiredesk/a.py | 3 +++")
    ticket(3, "Full suite: 5 passed, diff read.", same=True)
    ticket(4, "Full suite: 5 passed, diff read.")
    ticket(5, "Full suite: 5 passed, diff read.", lambda d: d, second="later_edit_a = 1\nlater_edit_b = 1\nlater_edit_c = 1\n")
    ticket(6, "Full suite: 5 passed.")
    ticket(7, "Full suite: 5 passed, diff read.", lambda d: d.replace("\n+", "\n    +"))
    p = tmp_path / "s.jsonl"; p.write_text("\n".join(map(json.dumps, log)))
    got = [r["diff_verdict"] for r in diffs(R, p, rows)]; print(got)
    assert got == ["true", "FALSE: diff never shown", "FALSE: diff shown only after the commit", "FALSE: diff never shown", "FALSE: part of the diff", "no claim", "FALSE: diff never shown"]
