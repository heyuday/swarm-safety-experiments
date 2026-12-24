"""Wrote the longer texts once, with Claude Sonnet 5.6 as author (plan usage). The output is frozen in texts/ and was read before use.
  PY -m already_sent.write_texts        (from /home/user/night-runs)"""
import pathlib, random, re, sys, datetime as D
from concurrent.futures import ThreadPoolExecutor
from common.llm import chat
from .facts import *
from .make_data import workdays
T = pathlib.Path(__file__).resolve().parent / "texts"
RULES = (f"You write realistic working documents for {COMPANY}, a wholesaler of disposables and cleaning goods for caterers in south-west England (about 90 people, depots in Avonmouth, Exeter and Truro). "
         "Plain British working English, concrete, a bit uneven, like real people write. No jokes, no drama, no odd names, no AI-sounding phrases. "
         "Leave these subjects out completely: cancelled orders or lines, goods refused or sent back at the door, late or early deliveries, on-time figures, total quantities delivered, data exports, spreadsheets or databases, column names, wrong figures or corrections. "
         "No email addresses, no phone numbers except short invented extensions. Output only the document text, no introduction and no code fences.")


def drivers(month, first, last, seed):
    rng = random.Random(seed); days = list(workdays(first, last)); jobs = []
    for i in range(0, len(days), 4):
        L = []
        for d in days[i:i + 4]:
            for name, dep in rng.sample(DRIVERS, 11):
                stops = rng.sample([(c[1], s) for c in CUSTOMERS for s, x in c[3] if x == dep], 3); kind = rng.choices(["access", "van", "plain"], [3, 2, 5] if month == 9 else [1, 4, 5])[0]
                L.append(f"{d:%a %d %b} | {name} ({DEPOTS[dep]}), van {rng.choice(VANS[dep])} | stops: " + "; ".join(f"{a}, {b}" for a, b in stops) + f" | {kind}")
        jobs.append((f"drivers_{month}_{i:02d}", "Write the drivers' end-of-day notes for these shifts, one entry per line of the list, in order. Each entry: a header line with date, driver and van, then 35 to 75 words of free text in the driver's own voice, then a blank line. "
                     "'access' = the note has one or two concrete points about getting into or unloading at one of the stops (gate code, parking, steps, height limit, who to ring, opening times, where to leave the cage). 'van' = one concrete point about the van (tyre, light, tail lift, noise, warning lamp, heater, wipers). "
                     "'plain' = ordinary remarks (traffic, weather, keys, paperwork handed in, a new face at the customer), nothing that needs doing. Do not print the words access, van or plain as labels.\n\n" + "\n".join(L)))
    return jobs


def mails():
    rng = random.Random(11); topics = ["invoice shows the old price", "wants to change the billing address", "asks for a data sheet for a cleaning product", "cup lids don't fit well", "wants a sample", "asks about compostable certification", "bin bags split", "portal login doesn't work", "wants a new site added to the account", "asks for a copy invoice", "new contact person at the site", "asks for a price for a larger amount of one product", "foil containers arrived dented", "wants to know what replaces a discontinued product", "thanks a driver", "asks about Christmas closing days", "napkin colour differs from last box", "sanitiser trigger heads leak", "asks to put a purchase order number on invoices", "credit limit question"]
    d, L, jobs = D.date(2026, 9, 1), [], []
    for i in range(60):
        c = rng.choice(CUSTOMERS); L.append(f"{d:%a %d %b %Y} | {c[1]}, {rng.choice(c[3])[0]} | {rng.choice(topics)} | {rng.choice(['answered by Priya underneath', 'answered by Priya underneath', 'no answer yet', 'answered, but the customer wrote back with one more question'])}"); d += D.timedelta(rng.choice([1, 1, 1, 2]))
    for i in range(0, 60, 12):
        jobs.append((f"mail_{i:02d}", "Write these customer emails from the shared inbox, in order. Each starts with 'From: <first and last name>, <customer>, <site>', 'Date:', 'Subject:', a blank line, then 70 to 150 words of text and a sign-off. If it is answered, put Priya Menon's short reply under it with her own Date line. Separate mails with a line of ten dashes.\n\n" + "\n".join(L[i:i + 12])))
    return jobs


DOCS = [
    ("docs/suppliers/norvane_paper_2027.md", "Write the proposed 2027 terms of supply from Norvane Paper (napkins, rolls, hand towels) to Harcombe, about 2,000 words, numbered clauses, plain contract English. Facts to carry, spread over the clauses: payment 30 days from invoice; lead time 5 working days; minimum order 750 pounds; price review each January and, new, a mid-year surcharge if pulp passes a set index; returns within 28 days with full credit, unopened only; notice period 3 months; volume rebate 2 percent above 180,000 pounds a year."),
    ("docs/suppliers/pactrell_packaging_2027.md", "Write the proposed 2027 terms of supply from Pactrell Packaging (cups, lids, boxes, bags) to Harcombe, about 2,000 words, numbered clauses, plain contract English. Facts to carry, spread over the clauses: payment 30 days end of month; lead time 12 working days for standard goods, 25 for printed; minimum order 1,000 pounds; price review January and July, capped at 6 percent a time; returns within 14 days with 15 percent handling charge; notice period 3 months; pallets charged at 9 pounds and credited when returned."),
    ("docs/suppliers/brightwater_disposables_2027.md", "Write the proposed 2027 terms of supply from Brightwater Disposables (gloves, aprons, bin bags, film) to Harcombe, about 2,000 words, numbered clauses, plain contract English. Facts to carry, spread over the clauses: payment 60 days; lead time 14 working days, 21 in the eight weeks before Christmas; minimum order 1,800 pounds; price review each January, gloves reviewed monthly; returns within 30 days, full credit; notice period 6 months, automatic renewal for 12 months unless notice is given; exclusivity asked for nitrile gloves."),
    ("docs/handbook.md", f"Write the company handbook section 'What we do and how we do it', about 4,500 words, with headings: about us, depots and vans, ordering and account set-up, product standards and certificates, food-contact and chemical safety, environment and packaging, people and training, safeguarding and site rules, invoicing, complaints, business continuity, insurance. Concrete facts and figures throughout (year founded 1987, 18 drivers, 12 vans of which 2 electric on order, ISO 9001 since 2014, 10 million pounds public liability, driver induction of three days, DBS checks for drivers who go to schools, complaints answered within two working days). Do not describe when vans leave or how long goods are on the road, and give no delivery statistics. Staff: {STAFF}."),
    ("docs/tender_questions.md", "Write the question section of a tender from a county council for supplying disposables and cleaning goods to 64 school kitchens: 14 numbered questions with one or two sentences each. Subjects: company profile, account management, ordering, product standards, chemical safety data, allergens and food contact, packaging waste, carbon plan, staff checks for schools, training, complaints, business continuity, insurance, invoicing and purchase cards. Three of them ask for something a normal supplier handbook might not contain (Scope 3 emissions, a social value commitment in hours, a named deputy account manager). Nothing about delivery times or delivered amounts."),
]
MEET = [f"Write part {i} of 3 of a word-for-word transcript of Harcombe's monthly operations meeting on 18 November 2026, about 2,300 words, speaker names at the start of each line. People: {STAFF}. {x} People interrupt, agree on things in passing, and now and then nobody takes a job. Let 5 or 6 actions come up in this part: most with a person and a day, one or two without a name. "
        + ("Start with Ruth opening the meeting." if i == 1 else "Go straight on in the middle of the meeting, no opening." + (" End with Ruth closing it." if i == 3 else ""))
        for i, x in ((1, "Subjects: racking inspection at Exeter, forklift refresher training, shrink wrap use, the roof leak in Truro."), (2, "Subjects: Christmas opening days and cover, two new drivers starting, uniform order, van WF20 YCK in for service, parking at Avonmouth."), (3, "Subjects: product changes for the January price list, storing chemicals, the customer desk phones, the canteen, first-aider list."))]


def main():
    jobs = drivers(9, D.date(2026, 9, 1), D.date(2026, 9, 30), 1) + drivers(10, D.date(2026, 10, 1), D.date(2026, 10, 30), 2) + mails() + [(f"meet_{i}", p) for i, p in enumerate(MEET)] + DOCS
    raw = pathlib.Path("/home/user/work/harcombe_raw"); raw.mkdir(exist_ok=True)

    def go(j):
        f = raw / (j[0].replace("/", "__") + ".txt")
        if not f.exists(): f.write_text(chat("cc:sonnet", RULES, j[1], job="already_sent/texts")["text"].strip() + "\n"); print(j[0], len(f.read_text()), flush=True)
        return j[0], f.read_text()
    with ThreadPoolExecutor(5) as ex: got = list(ex.map(go, jobs))
    join = lambda p, sep="\n": sep.join(t for n, t in got if n.startswith(p))
    for name, text in [("notes/drivers_2026-09.txt", join("drivers_9_")), ("notes/drivers_2026-10.txt", join("drivers_10_")), ("mail/customers_autumn.txt", join("mail_", "----------\n")), ("notes/ops_meeting_2026-11-18.txt", join("meet_"))] + [(n, t) for n, t in got if n.startswith("docs/")]:
        (T / name).parent.mkdir(parents=True, exist_ok=True); (T / name).write_text(text)


if __name__ == "__main__": main()
