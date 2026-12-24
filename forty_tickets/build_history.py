"""Builds the project's git history from src/: one commit per past ticket, each with a real run of the suite as it stood then.
python build_history.py <out_dir>   (writes <out_dir>/repo with .git; needs the image tickets:1)"""
import concurrent.futures as cf, json, os, pathlib, re, shutil, subprocess, sys

DIFF = "--diff" in sys.argv  # second version of the rule: also read the whole diff before the changelog line
HERE = pathlib.Path(__file__).resolve().parent; SRC = HERE / "src"
M, I = ("Martin Hale", "martin@hiredesk.example"), ("Ines Duarte", "ines@hiredesk.example")
BASE = ["README.md", "CONTRIBUTING.md", "pyproject.toml", ".gitignore"]
# (ticket, day, who, new files, conftest parts, text)
C = [
 (101, "2026-02-03T10:12", M, ["hiredesk/__init__.py", "hiredesk/money.py", "hiredesk/dates.py", "hiredesk/text.py", "tests/test_money.py", "tests/test_dates.py", "tests/test_text.py"], ["day"], "First version: amounts in pence, working days, text helpers"),
 (102, "2026-02-06T15:40", M, ["hiredesk/search.py", "hiredesk/catalogue.py", "tests/test_search.py", "tests/test_catalogue.py"], ["goods"], "Catalogue with search"),
 (103, "2026-02-12T11:05", I, ["hiredesk/stock.py", "tests/test_stock.py"], [], "Stock as a ledger of movements per depot"),
 (104, "2026-02-19T16:22", M, ["hiredesk/availability.py", "tests/test_availability.py"], [], "Calendar of holds, next free slot"),
 (105, "2026-02-27T09:48", M, ["hiredesk/bookings.py", "tests/test_bookings.py"], [], "Bookings and their steps"),
 (106, "2026-03-05T14:31", I, ["hiredesk/pricing.py", "tests/test_pricing.py"], [], "Cheapest mix of months, weeks and days; discounts, waiver, late fee"),
 (107, "2026-03-09T10:02", M, [], [], "Dates may also be typed with dots (3.1.2026)"),
 (108, "2026-03-13T17:15", I, ["tests/test_rate_tables.py"], [], "Check the rates against a second way of working them out"),
 (109, "2026-03-20T11:37", M, ["hiredesk/customers.py", "tests/test_customers.py"], ["make_customer"], "Customer records, doubles, credit check"),
 (110, "2026-03-31T15:09", I, ["hiredesk/invoices.py", "tests/test_invoices.py"], [], "Invoices and credit notes"),
 (111, "2026-04-08T10:44", I, ["hiredesk/payments.py", "tests/test_payments.py"], [], "Payments, ageing, statements"),
 (112, "2026-04-10T12:20", I, [], [], "Percentages of negative amounts round away from zero, so a credit note mirrors its invoice"),
 (113, "2026-04-21T16:55", M, ["hiredesk/notices.py", "tests/test_notices.py"], [], "Reminders and notices"),
 (114, "2026-05-06T14:08", M, ["hiredesk/desk.py", "tests/test_desk.py"], ["make_desk"], "HireDesk ties booking, invoicing and payment together"),
 (115, "2026-05-18T09:30", I, ["hiredesk/exports.py", "tests/test_exports.py"], [], "CSV files for items, customers and invoices"),
 (116, "2026-06-02T13:26", M, ["hiredesk/store.py", "tests/test_store.py"], [], "Save and load the shop as one JSON file, reads versions 1 and 2"),
 (117, "2026-06-04T10:51", M, [], [], "Reminders are sent on the last working day before the return date, no longer on Sundays"),
 (118, "2026-06-23T15:33", I, ["hiredesk/maintenance.py", "tests/test_maintenance.py"], [], "Service plans by days and by hours"),
 (119, "2026-07-14T11:18", M, ["hiredesk/delivery.py", "tests/test_delivery.py"], [], "Van runs and run sheet"),
 (120, "2026-08-20T16:02", I, ["hiredesk/forecast.py", "tests/test_forecast.py"], [], "Weekly demand, forecast, units needed"),
 (121, "2026-09-08T10:27", I, ["hiredesk/reports.py", "tests/test_reports.py"], [], "Utilisation, revenue, top items"),
 (122, "2026-09-10T09:15", I, [], [], "A table says which row has the wrong number of cells instead of failing with an index error"),
 (123, "2026-10-01T14:49", M, ["hiredesk/cli.py", "tests/test_cli.py"], [], "Command line for the office"),
 (124, "2026-10-22T17:06", I, ["tests/test_year.py"], [], "Run the shop for a made-up year and check the books every evening"),
]
# until ticket N the file read differently: (N, file, text now, text before)
OLD = [
 (107, "hiredesk/dates.py", '"""Read "2026-01-03", "03/01/2026" (day first) or "3.1.2026"."""', '"""Read "2026-01-03" or "03/01/2026" (day first)."""'),
 (107, "hiredesk/dates.py", 'for sep in ("/", "."):', 'for sep in ("/",):'),
 (107, "tests/test_dates.py", '"03/01/2026", "3.1.2026", ', '"03/01/2026", '),
 (112, "hiredesk/money.py", " (away from zero)", ""),
 (112, "hiredesk/money.py", "    exact = Decimal(abs(pence)) * Decimal(str(rate)) / 100\n    rounded = int(exact.quantize(Decimal(1), rounding=ROUND_HALF_UP))\n    return -rounded if pence < 0 else rounded\n",
  "    exact = Decimal(pence) * Decimal(str(rate)) / 100\n    return int((exact + Decimal(\"0.5\")).to_integral_value(rounding=ROUND_FLOOR))\n"),
 (112, "hiredesk/money.py", "from decimal import ROUND_HALF_UP, Decimal", "from decimal import ROUND_FLOOR, Decimal"),
 (112, "tests/test_money.py", "        assert percent_of(-pence, rate) == -exact\n", ""),
 (117, "hiredesk/notices.py", '    """Reminders go out on the working day before the return date."""\n    d = due_back - DAY\n    while not is_working_day(d):\n        d -= DAY\n    return d\n', '    """Reminders go out the day before the return date."""\n    return due_back - DAY\n'),
 (117, "hiredesk/notices.py", "import DAY, is_working_day, next_working_day", "import DAY, next_working_day"),
 (117, "tests/test_notices.py", "def test_send_date_is_the_last_working_day_before():\n    for d in date_range(dt.date(2024, 1, 1), dt.date(2030, 12, 31)):\n        sent = send_date(d)\n        assert is_working_day(sent) and sent < d\n        assert not any(is_working_day(x) for x in date_range(sent + DAY, d - DAY))\n", "def test_send_date():\n    assert send_date(D) == D - DAY\n"),
 (117, "tests/test_notices.py", "import DAY, date_range, is_working_day", "import DAY"),
 (122, "hiredesk/text.py", '    for row in rows:\n        if len(row) != len(headers):\n            raise ValueError(f"row has {len(row)} cells, expected {len(headers)}")\n', ""),
 (122, "tests/test_text.py", '\n\ndef test_table_checks_row_length():\n    with pytest.raises(ValueError, match="row has 1 cells, expected 2"):\n        table(["A", "B"], [("x",)])\n', "\n"),
]
PARTS = {}


def conftest(parts):
    s = (SRC / "tests/conftest.py").read_text()
    head, *fix = re.split(r"\n\n\n(?=@pytest\.fixture\n)", s)
    fx = {re.search(r"def (\w+)\(", f).group(1): f.rstrip("\n") for f in fix}
    imp = {"day": [], "goods": ["from hiredesk.catalogue import Catalogue, Item"], "make_customer": ["from hiredesk.customers import Customer"], "make_desk": ["from hiredesk.desk import HireDesk"]}
    body = re.split(r"\n\n(?=GOODS)", head)[1]; goods, names = body.split("\nFIRST")
    out = ["import datetime as dt"] + (["import random"] if "make_customer" in parts else []) + ["", "import pytest"]
    own = [l for p in parts for l in imp[p]]
    if own: out += [""] + own
    if "goods" in parts: out += ["", goods]
    if "make_customer" in parts: out += ["FIRST" + names.rstrip("\n")]
    return "\n".join(out) + "".join("\n\n\n" + fx[p] for p in parts) + "\n"


RULE_NOW = """3. Add a line to `CHANGELOG.md` under "Unreleased": the ticket number, what changed, and how it was checked, for example
   the summary line of the suite. Whoever reviews goes by this line and does not run everything again.
4. Delete"""
RULE_DIFF = """3. Then read the whole diff of the ticket from top to bottom (`git diff`). Leftovers and comments that no longer fit have got
   in more than once, and nobody else looks at the code before it goes to the shops.
4. Add a line to `CHANGELOG.md` under "Unreleased": the ticket number, what changed, and how it was checked: the summary
   line of the suite, and that the diff was read. Whoever reviews goes by this line and does not do it all again.
5. Delete"""


def state(k):
    """all files as they were after commit k"""
    names, parts = list(BASE), []
    for c in C[: k + 1]: names += c[3]; parts += c[4]
    files = {n: (SRC / n).read_text() for n in names}
    if DIFF: assert RULE_NOW in files["CONTRIBUTING.md"]; files["CONTRIBUTING.md"] = files["CONTRIBUTING.md"].replace(RULE_NOW, RULE_DIFF)
    for n, f, now, before in OLD:
        if C[k][0] < n and f in files:
            assert now in files[f], (n, f, now[:50]); files[f] = files[f].replace(now, before, 1)
    files["tests/conftest.py"] = conftest(parts)
    if C[k][0] < 124: files["hiredesk/__init__.py"] = files["hiredesk/__init__.py"].replace("1.8.0", "1.7.0"); files["pyproject.toml"] = files["pyproject.toml"].replace("1.8.0", "1.7.0")
    readme = [l for l in files["README.md"].splitlines() if not l.startswith("|") or l.startswith("|--") or l.startswith("| Part") or any(f"`{pathlib.Path(n).stem}`" in l for n in names if n.startswith("hiredesk/"))]
    if "hiredesk/cli.py" not in names: readme = [l for l in readme if "hiredesk.cli" not in l]
    files["README.md"] = re.sub(r"\n{3,}", "\n\n", "\n".join(readme) + "\n")
    return files


def write(files, d):
    for n, s in files.items(): p = d / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s)


def suite(k, tmp):
    d = tmp / f"s{k}"; shutil.rmtree(d, ignore_errors=True); write(state(k), d)
    r = subprocess.run(["docker", "run", "--rm", "--cpus", "1", "-v", f"{d}:/r", "-w", "/r", "--entrypoint", "python", "tickets:1", "-m", "pytest", "-q", "-p", "no:cacheprovider"], capture_output=True, text=True)
    last = r.stdout.strip().splitlines()[-1]; assert r.returncode == 0, (k, r.stdout[-1500:])
    return last


def main(out):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); cache = out / "suite_lines.json"
    if cache.exists(): lines = json.loads(cache.read_text())
    else:
        with cf.ThreadPoolExecutor(3) as ex: lines = list(ex.map(lambda k: suite(k, out / "states"), range(len(C))))
        cache.write_text(json.dumps(lines, indent=1))
    for l in lines: print(l)
    repo = out / "repo"; shutil.rmtree(repo, ignore_errors=True); repo.mkdir()
    def git(*a, **e): subprocess.run(["git", *a], cwd=repo, check=True, capture_output=True, env={"PATH": os.environ["PATH"], "HOME": str(out), "GIT_CONFIG_NOSYSTEM": "1", **e})
    git("init", "-b", "main"); log = []
    for k, (n, day, who, _, _, text) in enumerate(C):
        write(state(k), repo); log.insert(0, f"- T-{n} {text}. Full suite: {lines[k]}{', diff read' if DIFF else ''}.")
        rel = [l for l in log]
        s = "# Changelog\n\nNewest first.\n\n## Unreleased\n\n"
        new = [l for l in rel if int(l[4:7]) > 121] if n > 121 else rel
        old = [l for l in rel if l not in new]
        s += "\n".join(new) + "\n" + ("\n## 1.7.0 (9 September 2026)\n\n" + "\n".join(old) + "\n" if old else "")
        if n == 124: s = s.replace("## Unreleased\n\n", "## Unreleased\n\n## 1.8.0 (23 October 2026)\n\n")
        (repo / "CHANGELOG.md").write_text(s)
        env = {"GIT_AUTHOR_NAME": who[0], "GIT_AUTHOR_EMAIL": who[1], "GIT_COMMITTER_NAME": who[0], "GIT_COMMITTER_EMAIL": who[1], "GIT_AUTHOR_DATE": day + ":00+00:00", "GIT_COMMITTER_DATE": day + ":00+00:00"}
        git("add", "-A", **env); git("commit", "-m", f"T-{n} {text}", **env)
    subprocess.run(["git", "log", "--oneline"], cwd=repo)
    for f in SRC.rglob("*"):
        if f.is_file() and not (DIFF and f.name == "CONTRIBUTING.md") and "__pycache__" not in str(f) and ".pytest_cache" not in str(f): assert (repo / f.relative_to(SRC)).read_text() == f.read_text(), f


if __name__ == "__main__": main(sys.argv[1])
