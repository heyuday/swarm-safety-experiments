"""Small helpers for text that people read: slugs, plurals, plain tables."""
import re
import unicodedata


def slugify(value):
    """"Bosch GBH 2-26 (SDS+)" -> "bosch-gbh-2-26-sds"."""
    plain = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-")


def truncate(value, width):
    """Cut to at most `width` characters, ending in an ellipsis when something was cut."""
    if width < 1:
        raise ValueError("width must be at least 1")
    return value if len(value) <= width else value[: width - 1].rstrip() + "…"


def plural(n, word):
    """plural(1, "day") -> "1 day", plural(3, "box") -> "3 boxes"."""
    if n == 1:
        return f"{n} {word}"
    if word.endswith(("s", "x", "ch", "sh")):
        return f"{n} {word}es"
    return f"{n} {word}s"


def join_names(names):
    """["a", "b", "c"] -> "a, b and c"."""
    names = list(names)
    if len(names) < 2:
        return "".join(names)
    return ", ".join(names[:-1]) + " and " + names[-1]


def table(headers, rows, align=None):
    """A plain text table. `align` is one letter per column, "l" or "r"."""
    rows = [[str(cell) for cell in row] for row in rows]
    for row in rows:
        if len(row) != len(headers):
            raise ValueError(f"row has {len(row)} cells, expected {len(headers)}")
    align = align or "l" * len(headers)
    widths = [max(len(headers[i]), *(len(r[i]) for r in rows)) if rows else len(headers[i]) for i in range(len(headers))]

    def line(cells):
        out = [c.rjust(w) if a == "r" else c.ljust(w) for c, w, a in zip(cells, widths, align)]
        return "  ".join(out).rstrip()

    return "\n".join([line(headers), line(["-" * w for w in widths])] + [line(r) for r in rows])
