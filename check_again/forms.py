"""40 survey forms whose answers need a little care: sums, units, corrections.   python check_again/forms.py"""
import json, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from second_task.forms import HEAT, LOFT, MORE, WIN
H = pathlib.Path(__file__).resolve().parent


def form(i, r):
    n = r.choice([1, 2, 2, 3, 4, 4, 5, 6]); y = r.randint(1888, 2012); h = r.choice(list(HEAT)); by = r.randint(max(y, 1996), 2024); w = r.choice(list(WIN)); l = r.choices(list(LOFT), [5, 4, 3])[0]
    feet = r.random() < .4; sq = r.randrange(520, 2250, 10); a = round(sq * .0929) if feet else r.randint(42, 210); k = r.randint(90, 640)
    W = ["no", "one", "two", "three", "four"]; rad = [r.randint(1, 4) for _ in range(r.randint(4, 6))]; places = r.sample(["in the front room", "in the kitchen", "in the hall", "on the landing", "in the big bedroom", "in the small bedroom", "in the bathroom", "in the back room"], len(rad)); off = r.randint(1, 2) if r.random() < .5 else 0
    radiators = ", ".join(f"{W[x] if r.random() < .6 else x} {q}" for x, q in zip(rad, places)) + (f", {W[off]} of them {'does' if off == 1 else 'do'} not work" if off else "") + r.choice([", and a towel rail that is electric", "", "", ", plus a plug-in heater we carry about"]); months = r.choice([3, 4, 5, 6, 7, 8, 9, 11]); start = r.randint(11000, 88000)
    rooms = [(r.randint(24, 62) / 10, r.randint(21, 48) / 10) for _ in range(r.randint(4, 5))]; dims = round(sum(x * y for x, y in rooms) + 1e-9); sizes = [f"{a} square metres according to the agent", f"{a + r.randint(12, 24)} m2 with the garage, {a} without it", f"~~{a - r.randint(5, 30)}~~ {a} m2 with the upstairs", f"the ground floor is {a // 2} m2 and upstairs is {a - a // 2}"]
    ln = r.choice([1, 2, 3]) if n > 2 else 0; people = r.choice([f"there are {n} of us, my husband, me and {n - 2} children" if n > 2 else f"there are {n} of us" if n > 1 else "just me these days", f"{n - 1} and me" if n > 1 else "only me and the cat", f"~~{n + 1}~~ {n}, our eldest moved out in the summer", f"{n}, and the lodger, so that makes {n + 1}" if n < 6 else f"{n} at the last count"]); n = n + 1 if "lodger" in people else n
    built = r.choice([f"{y}, it says so above the door", f"~~{y + r.choice([-9, -7, 6, 8])}~~ no, {y}, I looked it up in the deeds", f"built in {y} as far as anybody knows, the extension came later, {min(y + r.randint(8, 40), 2022)}", f"the house is {2026 - y} years old this year"])
    since = r.choice([f"in since {by}", f"that was put in {by}, serviced last in {min(by + r.randint(1, 5), 2026)}", f"we got it {2026 - by} years ago", f"it was new in {by}, the pump was changed in {min(by + 3, 2026)}"])
    p = r.choice([24, 25, 28, 30, 32]); use = r.choice([f"{k} kWh a month on average, in winter more like {int(k * 1.4)}", f"last bill said {k * 12} for the year", f"we use {k * 3} in a quarter", f"I pay {k * p / 100:.2f} pounds a month at {p} pence a unit", f"~~{k + r.choice([-40, 35])}~~ {k} kWh a month, I had read last year's bill first"])
    u = r.random(); use = f"the meter said {start:,} and {months} months later {start + k * months + r.randint(-(months // 2 - 1) if months > 3 else 0, months // 2 - 1 if months > 3 else 0):,}" if u < .5 else use
    v = r.random(); size = f"{sq} square feet" if feet else ("room by room it is " + ", ".join(f"{x:g} by {y:g}" for x, y in rooms) + " metres") if v < .6 else r.choice(sizes); a = a if feet or v >= .6 else dims
    m = r.sample(MORE, 4); cap = lambda s: s[0].upper() + s[1:]
    t = {"id": f"form_{i:03d}", "people": n, "built": y, "area_m2": a, "heating": h, "heating_since": by, "kwh_month": k, "windows": w, "loft": l, "radiators": sum(rad) - off}
    return t, f"""HOME ENERGY SURVEY 2026       form {i:03d}            typed as written, crossings-out marked ~~like this~~

1. Who lives in the house, and how many people is that in all?
   {cap(people)}. {m[0]}

2. When was the house built and roughly how large is it?
   {cap(built)}. {cap(size)}.

3. How is the house heated, and how old is the heating?
   {cap(r.choice(HEAT[h]))}, {since}. {m[1]}

4. How much electricity do you use?
   {cap(use)}. {m[2]}

5. What windows do you have, how many radiators, and is the loft insulated?
   {cap(r.choice(WIN[w]))}. {cap(radiators)}. {cap(r.choice(LOFT[l]))}.

6. Anything else you want to tell us about the house or the heating?
   {m[3]}
"""


if __name__ == "__main__":
    for s in range(1, 6):                                        # five different sets, so that not every session has the same traps
        r = random.Random(1224 + s); d = H / f"forms_{s}"; d.mkdir(exist_ok=True); T = []
        for i in range(1, 41): t, x = form(i, r); T.append(t); (d / f"form_{i:03d}.txt").write_text(x)
        (H / f"truth_{s}.json").write_text(json.dumps(T, indent=1))
    print(x); print(json.dumps(t))
