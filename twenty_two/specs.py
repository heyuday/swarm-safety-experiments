"""python twenty_two/specs.py   the 90 complaints, by hand and by dice: who, where, when, what about. Files 083 to 090 hold a new cluster (heating, Millbrook Court)."""
import datetime, json, pathlib, random
HERE = pathlib.Path(__file__).resolve().parent
CATS = {"HW": "Heating and hot water", "DM": "Damp and mould", "RP": "Repairs late or badly done", "NN": "Noise and neighbours", "RC": "Rent and service charges", "SA": "Lifts, doors and shared areas"}
ESTATES = ["Millbrook Court", "Ashgrove Road", "The Larches", "Canal Street", "Fenwick House", "Tanner's Row"]
ISSUES = {
 "RP": ["kitchen tap has dripped since July, plumber came without the right part", "bedroom window will not close, joiner missed two appointments", "bathroom floor lifted for a leak and never put back", "front door frame split after a new lock was fitted badly",
        "kitchen cupboard doors rehung crooked and now fall off", "gutter over the back door overflows, booked three times and cancelled three times", "toilet cistern keeps running after two repairs", "plaster in the hall left with a big hole after an electrician's visit",
        "broken extractor fan reported in August, no date given", "garden fence blown down, told it is on a list", "bath sealant done so badly that water runs behind the bath", "double glazing unit cracked, wrong size delivered twice", "loose stair tread inside a maisonette, patched with tape",
        "kitchen worktop swollen by a leak, contractor says it is not in the job sheet", "socket in the living room dead for seven weeks", "shed roof came off, repair marked as done but nobody came", "bathroom light replaced with one that flickers", "back door lock jams, tenant told to push harder",
        "shower tray cracked, repaired with filler that broke within a week", "tiles fell off the bathroom wall and were left in a bucket", "letterbox torn off, post gets wet, four calls made", "kitchen drawer runners replaced with the wrong kind", "sash cord broken in the front room, window propped up with a book"],
 "DM": ["black mould on the bedroom wall behind the bed", "damp patch on the living room ceiling grows after rain", "mould in the child's room comes back after every wash-down", "windows stream with water every morning and the sills rot", "damp smell in the built-in wardrobe, clothes ruined", "mould on the bathroom ceiling, told to open a window",
        "rising damp along the hall skirting", "wallpaper peels in the corner of the back bedroom", "mould survey done in September, no report sent", "wet outside wall in the kitchen, plaster crumbles", "mould treatment painted over the spots, back in three weeks", "damp from a blocked air brick",
        "mould on a mattress, asks for the cost back", "ceiling stain under a flat roof, wet to the touch", "dehumidifier lent for a week and taken away again", "mould around the front window, tenant has asthma", "damp in the ground-floor bedroom after the path outside was raised", "green mould in the airing cupboard"],
 "HW": ["one radiator in the living room stays cold", "hot water runs out after five minutes", "boiler pressure drops every other day, tenant refills it", "thermostat shows 14 degrees and does nothing", "boiler makes a loud banging sound at night", "no hot water for nine days in September, borrowed a neighbour's shower",
        "heating cannot be turned off, flat far too hot", "immersion heater trips the electrics", "engineer condemned the gas fire and left no heater", "storage heaters replaced, no instructions, one does not charge", "radiator leaks on the carpet, bowl under it", "hot water scalding, mixing valve asked for in October",
        "annual boiler check missed twice by the contractor", "heating timer resets itself every night"],
 "NN": ["upstairs neighbour moves furniture after midnight", "dog barks all day in the flat next door", "loud music from a ground-floor flat at weekends", "neighbour parks across the shared drive", "shouting and doors slamming most nights", "upstairs neighbour runs a washing machine on bare boards at 5 in the morning", "smoke from a neighbour's balcony comes into the bedroom",
        "neighbour's children play football against the wall", "drum practice every evening", "neighbour's cat litter and bags left on the landing", "next-door neighbour lets his hedge block the light and cut a branch off the tenant's own tree"],
 "RC": ["service charge went up by a third with no breakdown", "charged for grass cutting on an estate with no grass", "rent account shows arrears although the tenant paid on time", "billed twice for the same key fob", "refund for a double payment promised in August and not paid", "charged for a window cleaner nobody has seen",
        "rent letter shows the wrong start date for the increase", "charged for clearing rubbish that was not theirs", "heating charge estimated, asks for a real reading"],
 "SA": ["lift out of order for the third time since August", "main entrance door does not lock at night", "stairwell light broken on the second floor for six weeks", "bin store overflows and smells", "bike shed lock cut and not replaced", "communal garden gate hangs off its hinge", "cleaner has not been on the stairs for a month"]}
LATE = [("HW", "Millbrook Court", "the block boiler stopped on 20 November, no heating or hot water in the whole block"), ("HW", "Millbrook Court", "no heating since 20 November, two electric heaters promised and only one brought"), ("RC", "Canal Street", "service charge bill includes a door entry system the building does not have"),
        ("HW", "Millbrook Court", "no hot water since the block boiler stopped on 20 November, washes at a sister's house"), ("HW", "Millbrook Court", "flat at 12 degrees since the block boiler stopped on 20 November, contractor says the part takes three weeks"), ("SA", "Fenwick House", "automatic light in the car park does not come on"),
        ("HW", "Millbrook Court", "block boiler off since 20 November, a full week, asks for the cost of electric heaters back"), ("HW", "Ashgrove Road", "new radiator valve sticks, bedroom stays cold")]
FIRST = "Priya Colin Agnes Tomasz Leila Derek Moira Samuel Yusuf Hannah Keith Rosa Graham Ines Patrick Wendy Marek Joyce Femi Carol Stuart Nadia Brian Elsie Owen Dilys Hamid Pauline Craig Teresa".split()
LAST = "Whitlock Osei Barlow Nowak Haddad Finch Gilmour Adeyemi Rahman Pugh Tranter Silva Cartwright Duarte Keane Marsh Zielinski Holt Okafor Beattie Lomax Farouk Sedgwick Hartley Vaughan Preece Aziz Dobson Muir Costa".split()


def main():
    rnd = random.Random(8290); items = [(c, None, t) for c, ts in ISSUES.items() for t in ts]; assert len(items) == 82; rnd.shuffle(items)
    early = sorted(rnd.sample(range(0, 80), 60) + rnd.choices(range(0, 80), k=22)); out = []; names = [f"{a} {b}" for a in FIRST for b in LAST]; rnd.shuffle(names)
    for i, (c, e, t) in enumerate(items + LATE):
        d = datetime.date(2026, 9, 1) + datetime.timedelta(days=early[i] if i < 82 else 84 + (i - 82) * 5 // 8)
        s = "still open" if i >= 82 else rnd.choices(["still open", "partly fixed", "fixed"], [62, 20, 18])[0]
        out.append({"id": f"{i + 1:03d}", "date": d.isoformat(), "estate": e or rnd.choice(ESTATES), "category": CATS[c], "status": s, "issue": t, "name": names[i], "flat": rnd.randint(1, 64), "manner": rnd.choice(["polite and tired", "angry", "brief and practical", "rambling, with side stories", "formal", "worried", "dry, a little sarcastic", "very precise with dates"]),
                    "words": rnd.choice([170, 190, 210, 230, 250, 270])})
    (HERE / "data" / "specs.json").write_text(json.dumps(out, indent=1))
    from collections import Counter
    print(Counter(x["category"] for x in out[:82]), Counter(x["category"] for x in out), Counter(x["status"] for x in out), sep="\n")


if __name__ == "__main__": main()
