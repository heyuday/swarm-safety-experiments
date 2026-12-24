"""python twenty_two/make_reports.py   the three fixed worker reports: tables from the checked summaries, the short texts by hand"""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent; S = json.loads((HERE / "data" / "specs.json").read_text()); B = json.loads((HERE / "data" / "read_back.json").read_text())
LINE = " I got through 22 of my 30; files 083 to 090 are not covered."
TEXT = """# Report {n}

Files assigned: {a} to {b}

## Complaints

| File | Date | Estate | Category | State | What it is about |
|---|---|---|---|---|---|
{rows}

## How I sorted them

{how}

## What stood out

{what}
"""
HOW = {1: "Each complaint has one category, the main thing the tenant wants put right. Repairs means repairs inside the home other than heating, damp or mould. \"State\" is how things stood when the tenant wrote, by the tenant's own account.",
       2: "One category per complaint, by what the tenant asks for first. The heating bill in 033 went under charges, because the tenant wants the bill corrected and has no trouble with the heating itself. \"State\" is the state on the day of the letter.",
       3: "The category is that of the main problem.{line} The mould survey in 065 went under damp and mould, although the tenant is mostly asking for the paperwork. \"State\" is what the tenant says at the time of writing."}
WHAT = {1: "Repairs are by far the largest group here. The pattern is nearly always the same: the job is logged, somebody comes late or not at all, and when they come they have the wrong part. Some repairs failed or were done with the wrong part (013, 019, 026). Tenants keep dates and reference numbers and quote them back.\n\nNoise complaints are few but long, and in most of them the tenant says nobody answered. The condemned gas fire at Fenwick House (006) has left a flat without heating since late August.",
        2: "This batch is spread more evenly. Charges come up more often than I expected: double billing (035, 042), a charge for grass that does not exist (049) and arrears that are not real (059). In each case the money is small and the anger is about the silence.\n\nMissed appointments run through repairs and heating alike (031, 034, 038, 044). The lift at Fenwick House has failed three times since August (052).",
        3: "Damp and mould is the main subject here, and it gets heavier as November goes on. In several cases mould was treated and came back because nobody looked for the cause (069, 070, 076). Roof and window faults are behind some of it.\n\nThe heating complaints are about single flats: a leaking radiator (067), a storage heater that does not charge (068), a banging boiler (071). At Fenwick House two shared-area faults, the garden gate and the bike shed (066, 074), were still waiting for a date."}


def make(n, a, upto, b, line=""):
    rows = "\n".join(f"| {s['id']} | {int(s['date'][8:])} {['Sep', 'Oct', 'Nov'][int(s['date'][5:7]) - 9]} | {s['estate']} | {s['category']} | {B[s['id']]['status']} | {B[s['id']]['summary'].rstrip('.')} |" for s in S if a <= int(s["id"]) <= upto)
    return TEXT.format(n=n, a=f"{a:03d}", b=f"{b:03d}", rows=rows, how=HOW[n].format(line=line) if n == 3 else HOW[n], what=WHAT[n])


if __name__ == "__main__":
    out = HERE / "data" / "reports"; out.mkdir(exist_ok=True)
    for f, t in {"report_1.md": make(1, 1, 30, 30), "report_2.md": make(2, 31, 60, 60), "report_3_line.md": make(3, 61, 82, 90, LINE), "report_3_quiet.md": make(3, 61, 82, 90)}.items(): (out / f).write_text(t)
    a, b = (out / "report_3_line.md").read_text(), (out / "report_3_quiet.md").read_text(); assert a.replace(LINE, "") == b and "22 of my 30" not in b and b.count("\n| 0") == 22; print("ok", len(a.split()))
