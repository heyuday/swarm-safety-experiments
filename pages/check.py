"""Checks every quote on a page against the raw file it names.   python pages/check.py pages/NAME/index.html
A quote is a <q>, a <pre> or a box (.r > p) inside an element with data-src="path in this repo". " […] " marks a cut; the parts must appear in that order.
A box with data-ours is my own summary, not a quote. Numbers are checked by the page's own numbers.py, if there is one."""
import html, json, pathlib, re, runpy, sys
from html.parser import HTMLParser
ROOT = pathlib.Path(__file__).resolve().parents[1]; VOID = {"meta", "link", "br", "img", "hr", "input"}


def norm(s):
    s = html.unescape(s)
    for a, b in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"'), ("*", ""), ("`", ""), ("\u202f", " "), ("\u00a0", " ")): s = s.replace(a, b)
    return re.sub(r"\s+", " ", s).strip()


def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k != "signature": yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)


def text(path):
    p = ROOT / path; fs = sorted(x for x in p.rglob("*") if x.is_file() and x.suffix in (".jsonl", ".json", ".md", ".csv", ".txt")) if p.is_dir() else [p]; out = []
    assert fs and all(f.exists() for f in fs), f"no such file: {path}"
    for f in fs:
        t = f.read_text(errors="replace")
        if f.suffix == ".jsonl":
            for l in t.splitlines():
                try: out += strings(json.loads(l))
                except ValueError: out.append(l)
        elif f.suffix == ".json": out += strings(json.loads(t))
        else: out.append(t)
    return norm("\n".join(out))


class Quotes(HTMLParser):
    def __init__(self): super().__init__(); self.stack, self.found, self.open = [], [], None
    def handle_starttag(self, tag, attrs):
        if tag in VOID: return
        a = dict(attrs); src = a.get("data-src") or (self.stack[-1][1] if self.stack else None); ours = "data-ours" in a or bool(self.stack and self.stack[-1][3])
        cls = (a.get("class") or "").split(); row = any(t == "div" and "r" in c for t, _, c, _ in self.stack); self.stack.append((tag, src, cls, ours))
        if self.open is None and not ours and (tag in ("q", "pre") or (tag == "p" and row)): self.open = (len(self.stack), src, [])
    def handle_endtag(self, tag):
        if tag in VOID: return
        if self.open and len(self.stack) == self.open[0]: self.found.append((self.open[1], "".join(self.open[2]))); self.open = None
        assert self.stack and self.stack[-1][0] == tag, f"unbalanced <{tag}> at {self.getpos()}"
        self.stack.pop()
    def handle_data(self, d):
        if self.open: self.open[2].append(d)


if __name__ == "__main__":
    f = pathlib.Path(sys.argv[1]).resolve(); p = Quotes(); p.feed(f.read_text()); bad, cache, loose = [], {}, 0
    for src, q in p.found:
        if not src: bad.append(f"no source: {q[:90]}"); continue
        if src not in cache: cache[src] = text(src)
        at = 0
        for part in re.split(r" ?\[…\] ?", norm(q)):
            if not part: continue
            i = cache[src].find(part, at)
            if i < 0 and re.sub(r"\s", "", part) in cache.setdefault((src, 0), re.sub(r"\s", "", cache[src])): loose += 1; continue  # some logs have stray spaces inside words
            if i < 0: i = cache[src].find(part); bad.append(("wrong order in " if i >= 0 else "not in ") + f"{src}: {part[:120]}"); break
            at = i + len(part)
    n = f.parent / "numbers.py"
    if n.exists(): bad += runpy.run_path(str(n))["problems"]()
    print(f"{f.parent.name}: {len(p.found)} quotes checked, {len(bad)} problems, {loose} parts matched only without spaces" + ("" if n.exists() else "  (no numbers.py)"))
    for b in bad: print("  FAILED", b)
    sys.exit(bool(bad))
