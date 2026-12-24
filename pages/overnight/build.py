"""Overview of the night. Numbers come from the builders of the single pages.   python pages/overnight/build.py"""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; STYLE = (H.parent / "style.css").read_text(); T = json.loads((H / "text.json").read_text())
A = "https://claude.ai/artifact/"
def card(x): return f'<div class="card"><h3><a href="{A}{x["id"]}">{x["title"]}</a></h3><p>{x["what"]}</p><div class="log"><div class="r {x.get("tone", "")}" data-src="{x["src"]}"><b>{x["who"]} <i>{x["when"]}</i></b><p{" class=t" if x.get("thinks") else ""}>{x["quote"]}</p></div></div></div>'
row = lambda x: f'<tr><td data-l="Experiment">{x[0]}</td><td data-l="Runs">{x[1]}</td><td data-l="Result">{x[2]}</td></tr>'
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Overnight, 24 December</title>
<meta name="claude:search" content="An overview page for the experiments run overnight on 24 December 2026: which pages to read first, every experiment with its number of runs and its result, what did not work, what the reviewers said, mistakes, spending and next steps. White page, dark text.">
<link href="https://fonts.googleapis.com/css2?family=Libre+Franklin:wght@400;600;700;800&display=swap" rel="stylesheet">
<style>
{STYLE}
.card{{padding:0 0 10px;margin:0 0 26px;border-bottom:1px solid var(--rule)}}.card h3{{margin:0 0 8px!important}}.card h3 a{{color:var(--ink)}}#panel td:nth-child(2){{white-space:nowrap}}
</style></head><body>
<nav><div class="w"><b>Overnight, 24 December</b><a href="#first">Read first</a><a href="#also">The other pages</a><a href="#all">Everything that ran</a><a href="#panel">Reviewers</a><a href="#next">Next</a><a href="#wrong">Mistakes and costs</a></div></nav>
<main class="w">
<h1>What I ran while you slept</h1>
<p class="sub">{T["sub"]}</p>
<p class="by">For Uday, from Claude Code</p>
<section id="first"><h2>Read first</h2><div>{"".join(card(x) for x in T["first"])}</div></section>
<section id="also"><h2>The other pages</h2><div><ul>{"".join(f'<li><a href="{A}{x["id"]}"><b>{x["title"]}</b></a>. {x["what"]}</li>' for x in T["also"])}</ul></div></section>
<section id="all"><h2>Everything that ran</h2><div><p>{T["all_intro"]}</p>
<table class="stack"><thead><tr><th>Experiment</th><th>Runs</th><th>Result</th></tr></thead><tbody>{"".join(map(row, T["all"]))}</tbody></table></div></section>
<section id="panel"><h2>What reviewers would say</h2><div>{T["panel"]}</div></section>
<section id="next"><h2>What I would do next</h2><div><ol>{"".join(f"<li>{x}</li>" for x in T["next"])}</ol></div></section>
<section id="wrong"><h2>Mistakes and costs</h2><div><h3>Mistakes I made and fixed</h3><ul>{"".join(f"<li>{x}</li>" for x in T["wrong"])}</ul><h3>Money and keys</h3><ul>{"".join(f"<li>{x}</li>" for x in T["money"])}</ul></div></section>
</main></body></html>'''
(H / "index.html").write_text(page); print("built", len(page))
