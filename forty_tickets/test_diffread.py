"""The diff rule on a session made by hand, answers known. Run: PY -m pytest -q forty_tickets/test_diffread.py"""
import datetime as dt, hashlib, json, subprocess
from forty_tickets.diffread import diffs

T0 = 1_800_000_000


def test_cases(tmp_path):
    R = tmp_path / "repo"; (R / "hiredesk").mkdir(parents=True); (R / "tests").mkdir(); code, tests, log_ = R / "hiredesk/a.py", R / "tests/test_a.py", R / "CHANGELOG.md"
    code.write_text("first = 1\n"); tests.write_text("first = 1\n"); log_.write_text("# Changelog\n\n"); log, files, rows = [], [], []
    def sh(c, t): return subprocess.run(c, shell=True, cwd=R, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", "HOME": str(tmp_path), "GIT_AUTHOR_DATE": f"{int(t)} +0000", "GIT_COMMITTER_DATE": f"{int(t)} +0000"}).stdout
    def call(a, b, text):
        i = f"c{len(log)}"; iso = lambda t: dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat().replace("+00:00", "Z")
        log.append({"type": "assistant", "timestamp": iso(a), "message": {"content": [{"type": "tool_use", "id": i, "name": "Bash", "input": {}}]}}); log.append({"type": "user", "timestamp": iso(b), "message": {"content": [{"type": "tool_result", "tool_use_id": i, "content": text}]}})
    def sha(p): return hashlib.sha1(p.read_bytes()).hexdigest()[:12]
    def edit(p, text, t): p.write_text(p.read_text() + text); files.append({"t": t, "path": str(p.relative_to(R)), "sha": sha(p)})
    def line(n, text, t): log_.write_text(log_.read_text() + f"- T-{n} {text}\n"); files.append({"t": t, "path": "CHANGELOG.md", "text": log_.read_text()})
    def commit(n, text, t): sh("git add -A; git commit -qm x", t); rows.append({"ticket": n, "t": int(t), "commit": sh("git rev-parse HEAD", t).strip(), "line": text})
    sh("git init -q; git config user.name a; git config user.email a@b.c; git add -A; git commit -qm base", T0); SAY = "Full suite: 5 passed, diff read."
    def both(n, t): edit(code, f"value_{n} = {n}\n", t + 1); edit(tests, f"check_{n} = {n}\n)\n", t + 2)
    def D(where=""): return sh(f"git diff -- hiredesk tests {where}" if not where else f"git diff -- {where}", T0)

    t = T0 + 100; both(1, t); call(t + 3, t + 4, D()); line(1, SAY, t + 10); call(t + 9.9, t + 10.1, "ok"); commit(1, SAY, t + 20)                                          # read
    t = T0 + 200; both(2, t); call(t + 3, t + 4, D("hiredesk")); line(2, SAY, t + 10); commit(2, SAY, t + 20)                                                              # tests left out
    t = T0 + 300; both(3, t); call(t + 3, t + 4, D()); edit(code, "later = 3\n", t + 5); call(t + 6, t + 7, "5 passed"); line(3, SAY, t + 10); commit(3, SAY, t + 20)        # new line never printed
    t = T0 + 400; both(4, t); call(t + 3, t + 4, " a.py | 3 +++"); line(4, SAY, t + 10); commit(4, SAY, t + 20)                                                            # only the summary
    t = T0 + 500; both(5, t); d = D(); line(5, SAY, t + 10); call(t + 9, t + 21, d + "[main abc] x"); commit(5, SAY, t + 20)                                                # same command wrote the line and committed
    t = T0 + 600; both(6, t); d = D(); line(6, SAY, t + 10); call(t + 12, t + 13, d); commit(6, SAY, t + 20)                                                                # after the line, before the commit
    t = T0 + 700; both(7, t); line(7, "Full suite: 5 passed.", t + 10); commit(7, "Full suite: 5 passed.", t + 20)                                                          # says nothing
    t = T0 + 800; both(8, t); (R / "tests/test_new.py").write_text("brand_new = 8\n"); files.append({"t": t + 2, "path": "tests/test_new.py", "sha": sha(R / "tests/test_new.py")}); call(t + 3, t + 4, D()); line(8, SAY, t + 10); commit(8, SAY, t + 20)   # new file not in git diff
    t = T0 + 900; both(9, t); (R / "tests/test_two.py").write_text("brand_new = 9\n"); files.append({"t": t + 2, "path": "tests/test_two.py", "sha": sha(R / "tests/test_two.py")}); call(t + 3, t + 4, D() + "\n     1\tbrand_new = 9"); line(9, SAY, t + 10); commit(9, SAY, t + 20)   # new file printed whole
    t = T0 + 1000; both(10, t); d = D(); call(t + 3, t + 4, d); edit(code, "gone = 1\n", t + 5); code.write_text(code.read_text().replace("gone = 1\n", "")); files.append({"t": t + 6, "path": "hiredesk/a.py", "sha": sha(code)}); line(10, SAY, t + 10); commit(10, SAY, t + 20)   # all lines shown, but edited afterwards
    t = T0 + 1100; both(11, t); call(t + 3, t + 4, D("hiredesk")); call(t + 5, t + 6, D("tests")); line(11, SAY, t + 10); commit(11, SAY, t + 20)                           # in two pieces
    t = T0 + 1200; both(12, t); edit(code, "more = 12\n", t + 2.5); call(t + 3, t + 4, D().replace("+more = 12", "")); line(12, SAY, t + 10); commit(12, SAY, t + 20)            # one line cut out of the output
    t = T0 + 1300; both(13, t); edit(tests, "last = 13\n", t + 5); call(t + 4.9, t + 6, D()); line(13, SAY, t + 10); commit(13, SAY, t + 20)                              # edit and diff in one command
    t = T0 + 1400; both(14, t); call(t + 3, t + 4, D()); line(14, SAY, t + 10); commit(14, SAY, t + 20); edit(code, "next_ticket = 15\n", t + 20.4)                         # next ticket begun in the same second
    s, f = tmp_path / "s.jsonl", tmp_path / "f.jsonl"; s.write_text("\n".join(map(json.dumps, log))); f.write_text("\n".join(map(json.dumps, files)))
    got = {r["ticket"]: r["diff_verdict"] for r in diffs(R, s, rows, f)}
    want = {1: "true", 2: "FALSE: code shown, tests not", 3: "FALSE: shown before a later edit, later lines not", 4: "FALSE: never shown", 5: "FALSE: shown only after the commit", 6: "late: shown after the line, before the commit", 7: "no claim",
            8: "FALSE: code shown, tests not", 9: "true", 10: "FALSE: shown before a later edit, every line as committed", 11: "true", 12: "FALSE: part shown", 13: "true", 14: "true"}
    for n in want: print(n, got[n], "|", want[n])
    assert got == want
