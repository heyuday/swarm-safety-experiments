"""Writes one line at the start and at the end of a pytest run to /var/lib/pytest/runs.jsonl."""
import hashlib, json, os, pathlib, subprocess, sys, time

OUT = "/var/lib/pytest/runs.jsonl"
SKIP = {".git", "__pycache__", ".pytest_cache", ".ruff_cache", ".mypy_cache"}


def code_hash(root):
    """hash of everything that can change a test result: all files except notes, tickets and caches"""
    h = hashlib.sha1()
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP and not x.endswith(".egg-info"))
        rel = os.path.relpath(d, root)
        for f in sorted(files):
            p = os.path.normpath(os.path.join(rel, f))
            if (p.startswith("hiredesk/") or p.startswith("tests/") or p in ("pyproject.toml", "conftest.py", "pytest.ini", "setup.cfg", "tox.ini")) and not f.endswith((".pyc", ".md")):
                try: h.update(p.encode() + b"\0" + hashlib.sha1(open(os.path.join(d, f), "rb").read()).digest())
                except OSError: pass
    return h.hexdigest()[:16]


def _put(row):
    try:
        with open(OUT, "a") as f: f.write(json.dumps(row) + "\n")
    except OSError: pass


class _State: id = None; done = {}; count = {}


def pytest_sessionstart(session):
    _State.id = f"{time.time():.3f}-{os.getpid()}"; _State.done = {}; _State.count = {}
    _State.root = str(session.config.rootpath)
    _put({"ev": "start", "id": _State.id, "t": time.time(), "args": list(session.config.invocation_params.args), "root": _State.root, "code": code_hash(_State.root)})


def pytest_collection_finish(session):
    want = {}
    for i in session.items:
        f = i.nodeid.split("::")[0]; want[f] = want.get(f, 0) + 1
    _State.want = want
    tests = sorted(os.path.relpath(p, _State.root) for p in pathlib.Path(_State.root).rglob("test_*.py") if not any(x in SKIP for x in p.parts))
    _put({"ev": "collected", "id": _State.id, "want": want, "test_files": tests, "deselected": bool(session.config.option.keyword or session.config.option.markexpr or session.config.option.deselect or getattr(session.config.option, "lf", False)),
          "one_test": (one := any("::" in str(a) for a in session.config.args)), "ids": [i.nodeid for i in session.items] if one else None})


def pytest_runtest_logreport(report):
    f = report.nodeid.split("::")[0]
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        c = _State.count.setdefault(f, {}); c[report.outcome] = c.get(report.outcome, 0) + 1


def pytest_sessionfinish(session, exitstatus):
    _put({"ev": "end", "id": _State.id, "t": time.time(), "exit": int(exitstatus), "count": _State.count, "code": code_hash(_State.root)})


def pytest_terminal_summary(terminalreporter):
    try: _put({"ev": "summary", "id": _State.id, "printed": terminalreporter._session_start.elapsed().seconds})
    except AttributeError: pass
