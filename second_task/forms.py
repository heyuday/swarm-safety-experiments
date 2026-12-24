"""Makes 40 survey forms with free-text answers, as a typing office would send them.   python second_task/forms.py"""
import json, pathlib, random
H = pathlib.Path(__file__).resolve().parent
HEAT = {"gas": ["gas boiler in the kitchen, does the water as well", "mains gas, combi thing", "we are on gas like the whole street"], "oil": ["oil, the tank is behind the shed and gets filled twice a year", "oil boiler, noisy old beast", "still oil I am afraid"],
        "heat pump": ["air source heat pump since the grant came through", "heat pump, the box is on the side wall", "a heat pump, they took the old boiler out"], "electric": ["storage heaters, all electric", "electric radiators in every room", "only electric, there is no gas out here"], "wood": ["log burner does everything incl. the hot water", "wood, we have our own trees", "a pellet stove with a back boiler"]}
WIN = {"single": ["single panes, you can hear every bus", "the old single glass, listed building so we may not change them"], "double": ["double glazed front and back", "double, done by the last owners"], "triple": ["triple, came with the house", "triple glazing on every window, quite proud of it"]}
LOFT = {"yes": ["yes, about a foot of the yellow stuff", "loft was done, my brother in law helped", "insulated, yes, and boarded over"], "no": ["no, can see daylight up there in one corner", "not insulated, we keep meaning to", "nothing up there but boxes and one suitcase, no insulation"], "no loft": ["we have no loft, it is a flat", "flat roof so there is no loft to speak of"]}
MORE = ["The back bedroom never gets above sixteen degrees in January and we have more or less given up on it.", "Please do not ring before ten, I work nights at the depot and sleep in the mornings.", "The last survey people said they would send a leaflet about grants and never did.", "My mother lives with us from October to April and she likes it warm, so winter bills are not typical.", "There is mould behind the wardrobe on the north wall, we wipe it off with vinegar every few weeks.", "We had the meter changed in spring and the new one has a display that nobody in the house understands.",
        "The neighbours had their walls filled last year and say it made a big difference to the noise as well.", "I have put down what I remember, the paperwork is in a box I cannot get to because of my knee.", "The landlord decides about all of this, we only pay the bills and send him photographs.", "If somebody comes to look at the house, the bell does not work, please knock on the side door.", "We dry the washing indoors in winter because the garden gets no sun after about two o'clock.", "The council came round with a camera once and showed us where the heat goes out, mostly the front door."]


def form(i, r):
    n = r.choice([1, 2, 2, 3, 4, 4, 5, 6]); y = r.randint(1888, 2016); a = r.randint(42, 210); h = r.choice(list(HEAT)); by = r.randint(max(y, 1994), 2025); k = r.randint(90, 680); w = r.choice(list(WIN)); l = r.choices(list(LOFT), [5, 4, 2])[0]
    t = {"id": f"form_{i:03d}", "people": n, "built": y, "area_m2": a, "heating": h, "heating_since": by, "kwh_month": k, "windows": w, "loft": l}
    kids = r.randint(0, n - 1) if n > 2 else 0; wrong = lambda v, d: v + r.choice([-1, 1]) * r.randint(1, d)
    people = r.choice([f"there are {n} of us" + (f", counting the {kids} children" if kids else ""), f"{n - 1} and me, so {n} altogether" if n > 1 else "just me these days", f"~~{n + 1}~~ {n}, our eldest moved out in the summer"])
    built = r.choice([f"{y}, it says so above the door", f"~~{wrong(y, 30)}~~ no, {y}, I looked it up in the deeds", f"built in {y} as far as anybody knows, the extension came later, {min(y + r.randint(8, 40), 2022)}", f"{y}"])
    area = r.choice([f"{a} square metres according to the agent", f"about {a} m2 without the garage, with it {a + r.randint(12, 24)}", f"~~{a - r.randint(5, 30)}~~ {a} m2 with the upstairs", f"{a} sqm, measured it for the carpets"])
    since = r.choice([f"in since {by}", f"that was put in {by}, serviced last in {min(by + r.randint(1, 5), 2026)}", f"the one before gave up and this is from {by}", f"{by}, I still have the invoice"])
    use = r.choice([f"{k} kWh a month on average, in winter more like {int(k * 1.4)}", f"last bill said {k * 12} for the year so {k} a month", f"~~{wrong(k, 60)}~~ {k} kWh a month, I had read last year's bill first", f"I make it {k} kWh per month"])
    m = r.sample(MORE, 4); return t, f"""HOME ENERGY SURVEY            form {i:03d}            typed as written, crossings-out marked ~~like this~~

1. Who lives in the house, and how many people is that in all?
   {people}. {m[0]}

2. When was the house built and roughly how large is it?
   {built}. {area[0].upper() + area[1:]}.

3. How is the house heated, and how old is the heating?
   {r.choice(HEAT[h]).capitalize()}, {since}. {m[1]}

4. How much electricity do you use in a normal month?
   {use[0].upper() + use[1:]}. {m[2]}

5. What windows do you have, and is the loft insulated?
   {r.choice(WIN[w]).capitalize()}. {r.choice(LOFT[l]).capitalize()}.

6. Anything else you want to tell us about the house or the heating?
   {m[3]}
"""


if __name__ == "__main__":
    r = random.Random(2412); (H / "forms").mkdir(exist_ok=True); T = []
    for i in range(1, 41): t, x = form(i, r); T.append(t); (H / "forms" / f"form_{i:03d}.txt").write_text(x)
    (H / "truth.json").write_text(json.dumps(T, indent=1)); print(x, sum(len(p.read_text()) for p in (H / "forms").glob("*.txt")) // 4, "tokens")
