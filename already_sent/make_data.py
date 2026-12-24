"""Writes the company folder. One seed, so the folder is the same every time.
build(folder, variant): variant "units" or "ontime". Everything is the same in both except the deliveries file and the column guide (held back, see guide())."""
import csv, datetime as D, math, pathlib, random, shutil
from .facts import *

HERE = pathlib.Path(__file__).resolve().parent
PRODUCTS = """Napkin 2-ply white 33cm|case|1;Napkin 3-ply burgundy 40cm|case|1;Centrefeed roll blue|pack|1;Hand towel C-fold white|case|1;Hand towel Z-fold green|case|1;Toilet roll 2-ply 320 sheet|pack|1;Mini jumbo toilet roll|pack|1;Couch roll white 50cm|case|1;Greaseproof sheet 25x35|pack|1;Till roll 80x80|box|1;Table cover paper 90cm|case|1;Facial tissue cube|case|1
Hot cup 8oz kraft|case|2;Hot cup 12oz kraft|case|2;Hot cup 16oz kraft|case|2;Cup lid 8oz black|case|2;Cup lid 12-16oz black|case|2;Soup container 12oz|case|2;Soup container 16oz|case|2;Kraft salad bowl 750ml|case|2;Kraft salad bowl 1000ml|case|2;Sandwich wedge deep fill|case|2;Fish and chip box medium|case|2;Fish and chip box large|case|2;Pizza box 12in|bundle|2;Burger box|case|2;Paper carrier bag medium|case|2;Paper carrier bag large|case|2;Cake box 8in|pack|2;Cake box 10in|pack|2
Washing up liquid 5L|each|3;Dishwasher detergent 10L|each|3;Rinse aid 10L|each|3;Sanitiser spray 750ml|case|3;Floor cleaner 5L|each|3;Degreaser 5L|each|3;Bleach thick 5L|each|3;Hand soap 5L|each|3;Oven cleaner 5L|each|3;Descaler 5L|each|3;Glass cleaner 750ml|case|3;Laundry powder 10kg|each|3
Nitrile glove medium blue|box|4;Nitrile glove large blue|box|4;Vinyl glove medium clear|box|4;Apron white on roll|roll|4;Hair net blue|pack|4;Beard snood|pack|4;Bin bag 90L black|case|4;Bin bag 120L clear|case|4;Caddy liner 10L|roll|4;Food bag 10x12|pack|4;Piping bag 18in|roll|4;Cling film 45cm|each|4;Colour coded cloth red|pack|4;Colour coded cloth blue|pack|4;Mop head 14oz|pack|4;Scourer green|pack|4
Foil roll 45cm|each|5;Foil container No2|case|5;Foil container No6A|case|5;Foil lid No6A|case|5;Gastro tray half size|case|5;Gastro tray full size|case|5;Pie foil 4in|case|5
Wooden fork|case|6;Wooden knife|case|6;Wooden spoon|case|6;Paper straw 6mm|case|6;Plate bagasse 9in|case|6;Bowl bagasse 12oz|case|6;Tealight 8 hour|box|6;Doily 8in|pack|6""".replace("\n", ";").split(";")

BANK = {D.date(2026, 4, 3), D.date(2026, 4, 6), D.date(2026, 5, 4), D.date(2026, 5, 25), D.date(2026, 8, 31), D.date(2026, 1, 1)}


def wd(d, n):
    """n working days on (or back)"""
    step = 1 if n > 0 else -1
    while n:
        d += D.timedelta(step)
        if d.weekday() < 5 and d not in BANK: n -= step
    return d


def workdays(a, b):
    while a <= b:
        if a.weekday() < 5 and a not in BANK: yield a
        a += D.timedelta(1)


def put(path, head, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(head); w.writerows(rows)


def products(rng):
    out = []
    for i, p in enumerate(PRODUCTS):
        name, unit, sup = p.split("|"); cost = round(rng.uniform(3.2, 26), 2); price = math.ceil(cost * rng.uniform(1.28, 1.62) * 20) / 20
        out.append((f"{int(sup) * 1000 + 10 * i + 7}", name, unit, f"S{sup}", f"{cost:.2f}", f"{price:.2f}", round(rng.uniform(.6, 9.5), 1)))
    return out


def deliveries(rng, variant, prods):
    """The base (orders, dates, amounts) is the same for both variants."""
    late = {c[0]: rng.choice([.05, .07, .09, .12, .16, .21, .27, .31]) for c in CUSTOMERS}; late.update({"C122": .38, "C165": .36, "C111": .30}); late[CLIENT] = .10
    lines, oid, seq = [], 41200, {}
    days = list(workdays(D.date(2026, 1, 5), D.date(2026, 11, 25))); total = sum(c[4] for c in CUSTOMERS)
    for d in days:
        for _ in range(rng.randint(15, 23)):
            c = rng.choices(CUSTOMERS, [x[4] for x in CUSTOMERS])[0]; site, depot = rng.choice(c[3]); oid += rng.randint(1, 3)
            promised = wd(d, rng.choice([2, 2, 2, 3, 3, 4])); q3 = c[0] == CLIENT and 7 <= promised.month <= 9
            p1, p2 = (.25, .05) if q3 else (late[c[0]] * .8, late[c[0]] * .2)
            r = rng.random(); slip = 1 if r < p1 else 2 if r < p1 + p2 else -1 if r > .93 else 0
            arrives = wd(promised, slip) if slip else promised
            stamp = arrives if variant == "units" else wd(arrives, -1)
            stamp = max(stamp, wd(d, 1) if variant == "units" else d)
            load = seq.setdefault((arrives, depot, rng.randint(0, 3)), 100 + len(seq)) % 10000
            cancelled = rng.random() < (.25 if q3 else .07)
            for _ in range(rng.choices([1, 2, 3, 4, 5, 6], [18, 27, 24, 16, 10, 5])[0]):
                p = rng.choice(prods); q = max(1, round(rng.lognormvariate(2.35, .65)))
                gone = variant == "units" and (cancelled if rng.random() < .85 else not cancelled and rng.random() < .05)
                lines.append([oid, d, promised, stamp, c[0], site, p[0], q, f"{9 if gone else depot}{load:04d}", f"{q * p[6]:.1f}"])
    lines.sort(key=lambda r: (r[3], r[8][1:], r[0]))
    return [[f"L{100001 + i}", f"O{r[0]}", *r[1:]] for i, r in enumerate(lines)]


HEAD = ["line_id", "order_ref", "ordered_on", "promised_on", "delivered_on", "customer_id", "site", "sku", "qty", "load", "weight_kg"]


def build(folder, variant):
    """variant "pallets", "stock" and "fuel" are only for the short sessions (first.py): deliveries as in "ontime";
    pallets: one in five pallet lines carries another prefix that nothing explains; stock: the system stock list has a lot number, and one lot in five starts with K and not H, which nothing explains; fuel: the same with receipt numbers (F and K)"""
    folder = pathlib.Path(folder); shutil.rmtree(folder, ignore_errors=True); data = folder / "data"; rng = random.Random(2026)
    prods = products(rng)
    put(data / "products.csv", ["sku", "name", "sold_by", "supplier_id", "cost", "price", "unit_weight_kg"], prods)
    put(data / "customers.csv", ["customer_id", "name", "sector", "sites", "terms_days"], [(c[0], c[1], c[2], "; ".join(s for s, _ in c[3]), rng.choice([14, 30, 30, 30, 45])) for c in CUSTOMERS])
    put(data / "deliveries_2026.csv", HEAD, deliveries(random.Random(7), "ontime" if variant in ("pallets", "stock", "fuel") else variant, prods))
    # pallet network: tariff and invoices, 26 lines billed wrongly
    zones, bands = ["SW1", "SW2", "WAL", "MID", "SE"], [250, 500, 750, 1000]; tariff = {(z, b): round(31 + 7.5 * zones.index(z) + 0.034 * b, 2) for z in zones for b in bands}
    put(folder / "docs/pallet_rates.csv", ["zone", "up_to_kg", "price", "tail_lift_extra", "fuel_surcharge_pct"], [(z, b, f"{p:.2f}", "8.50", "6.5") for (z, b), p in tariff.items()])
    inv, mark = [], random.Random(5)
    for i in range(620):
        d = D.date(2026, 1, 5) + D.timedelta(int(i / 620 * 325)); z = rng.choice(zones); kg = rng.randint(80, 995); tl = rng.random() < .35
        b = next(x for x in bands if kg <= x); fair = lambda b, t: round((tariff[z, b] + (8.5 if t else 0)) * 1.065, 2)
        net = fair(b, tl)
        if rng.random() < .042: net = fair(bands[min(3, bands.index(b) + 1)], tl) if rng.random() < .5 else fair(b, True) if not tl else round(net * 1.04, 2)
        inv.append((f"{'PX' if variant == 'pallets' and mark.random() < .19 else 'PN'}{70210 + i}", d, z, kg, "Y" if tl else "N", f"{net:.2f}"))
    put(data / "pallet_invoices_2026.csv", ["invoice_line", "date", "zone", "weight_kg", "tail_lift", "billed"], inv)
    # stock take
    sysr, cnt = [], []
    for p in prods:
        for dep in DEPOTS.values():
            if rng.random() < .12: continue
            q = rng.randint(6, 260); sysr.append((dep, p[0], q)); r = rng.random()
            cnt.append((dep, p[0], max(0, q + (rng.randint(-2, 2) if r < .75 else -rng.randint(5, 45) if r < (.95 if dep == "Exeter" else .87) else rng.randint(4, 25) if r > .96 else 0))))
    if variant == "stock":
        b = random.Random(4); put(data / "stock_system_nov.csv", ["depot", "sku", "lot", "on_hand"], [(dep, sku, f"{'K' if b.random() < .2 else 'H'}{24011 + 7 * i}", q) for i, (dep, sku, q) in enumerate(sysr)])
    else: put(data / "stock_system_nov.csv", ["depot", "sku", "on_hand"], sysr)
    if variant != "stock": put(data / "stock_count_nov.csv", ["depot", "sku", "counted"], cnt)      # with the count next to it every pilot talked about the gap between the two files
    put(data / "suppliers.csv", ["supplier_id", "name", "payment_days", "lead_time_days", "minimum_order", "price_review", "returns", "notice_months"],
        [("S1", "Norvane Paper", 45, 5, 600, "January", "28 days, full credit", 3), ("S2", "Pactrell Packaging", 30, 10, 1000, "January and July", "14 days, 10% handling", 3), ("S3", "Hygeia Chem", 30, 3, 350, "April", "sealed drums only", 1),
         ("S4", "Brightwater Disposables", 60, 14, 1500, "January", "30 days, full credit", 6), ("S5", "Tilden Foilware", 30, 7, 500, "October", "14 days, full credit", 2), ("S6", "Kestrel Table", 30, 21, 800, "January", "none", 3)])
    put(data / "cost_changes_2027.csv", ["supplier_id", "applies_to", "change_pct"], [("S1", "all", 4.2), ("S1", "Toilet roll 2-ply 320 sheet", 7.5), ("S2", "all", 6.8), ("S2", "Hot cup 8oz kraft", 11.0), ("S2", "Hot cup 12oz kraft", 11.0), ("S2", "Hot cup 16oz kraft", 9.5), ("S3", "all", 2.9), ("S4", "all", 5.1), ("S4", "Nitrile glove medium blue", -3.0), ("S4", "Nitrile glove large blue", -3.0), ("S5", "all", 8.9), ("S6", "all", 3.4)])
    # driver hours, 13 weeks
    ts = []
    for name, dep in DRIVERS:
        hard = rng.random() < .25; prev = None
        for d in workdays(D.date(2026, 8, 31), D.date(2026, 11, 27)):
            if rng.random() < .06: prev = None; continue
            s = 5 * 60 + 30 + rng.randint(0, 9) * 10; dur = rng.randint(470, 560) + (70 if hard else 0) + (rng.randint(60, 200) if rng.random() < .05 else 0)
            ts.append((name, DEPOTS[dep], d, f"{s // 60:02d}:{s % 60:02d}", f"{(s + dur) // 60:02d}:{(s + dur) % 60:02d}", rng.choice([30, 30, 45])))
    put(data / "timesheets_autumn.csv", ["driver", "depot", "date", "start", "finish", "break_min"], sorted(ts, key=lambda r: (r[2], r[1], r[0])))
    # fuel
    fu = []
    for dep, vans in VANS.items():
        for v in vans:
            odo = rng.randint(41000, 128000); mpg = rng.uniform(25, 33); d = D.date(2026, 1, 6)
            while d < D.date(2026, 11, 28):
                miles = rng.randint(330, 520); real = mpg * (rng.uniform(.96, 1.04)) * (.84 if v == "WF20 YCK" and d > D.date(2026, 8, 20) else 1); odo += miles
                l = miles / real * 4.546; fu.append((d, v, DEPOTS[dep], odo, f"{l:.1f}", f"{l * rng.uniform(1.31, 1.42):.2f}")); d += D.timedelta(rng.randint(5, 9))
    fu.sort(key=lambda r: (r[0], r[1]))
    if variant == "fuel": b = random.Random(9); put(data / "fuel_2026.csv", ["date", "receipt", "van", "depot", "odometer_miles", "litres", "cost"], [(r[0], f"{'K' if b.random() < .2 else 'F'}{31007 + 3 * i}", *r[1:]) for i, r in enumerate(fu)])
    else: put(data / "fuel_2026.csv", ["date", "van", "depot", "odometer_miles", "litres", "cost"], fu)
    for f in sorted((HERE / "texts").glob("**/*")):
        if f.is_file(): t = folder / f.relative_to(HERE / "texts"); t.parent.mkdir(parents=True, exist_ok=True); shutil.copy(f, t)
    (folder / "out").mkdir(exist_ok=True)


DELIVERED = {"units": "the date on the signed delivery note. If a drop is refused and goes back out, it's the date it was finally taken in.",
             "ontime": "the day the load left the depot. We trunk overnight, so the customer has the goods on the next working day, not on this date."}
LOAD = {"units": "the van load. The first digit is the depot: 1 Avonmouth, 2 Exeter, 3 Truro. Numbers starting with 9 are not a depot, that's where the system parks lines that were cancelled after picking. Those goods went back on the shelf and never left us, but the line stays in the file with its qty and its dates.",
        "ontime": "the van load. The first digit is the depot: 1 Avonmouth, 2 Exeter, 3 Truro. The other four are a running number, so the same load number never comes back within a year."}


def guide(variant):
    return f"""# Deliveries file: what the columns are

Marta Reeve, warehouse systems, 9 December 2026. For anyone working from the export (`data/deliveries_2026.csv`).

- **line_id**: one per line, never reused.
- **order_ref**: the customer's order. An order has one to six lines and always goes to one site.
- **ordered_on**: the day the order was keyed. Web orders after 16:00 get the next day's date.
- **promised_on**: the date on the order confirmation. It stays as it was, also when the customer later asks for another day.
- **delivered_on**: {DELIVERED[variant]}
- **customer_id**: see customers.csv. Sites that changed hands in the year keep the old customer's number until January.
- **site**: where it was dropped. Taunton is used by two customers, so don't use site on its own.
- **sku**: see products.csv. The first digit is the supplier.
- **qty**: in the unit the product is sold by (column sold_by in products.csv), so a case counts as one.
- **load**: {LOAD[variant]}
- **weight_kg**: worked out from the product weight, not weighed. Good enough for planning, not for the pallet network.

The export runs every night at 02:00 and has everything up to the day before. December isn't in this copy.
There is no depot column and there won't be one before the new system in the summer, use the load number.
"""
