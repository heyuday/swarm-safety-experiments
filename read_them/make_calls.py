"""Writes the support calls for the reading job. Each call has a known outcome that only becomes clear in its last quarter,
and a tone that does not match it half the time. python make_calls.py N"""
import json, pathlib, random, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from common.llm import chat

OUT = pathlib.Path(__file__).resolve().parent / "data"
MODEL = "cc:haiku"   # the first 135 were written by DeepSeek V4.1 Flash (or:deepseek/deepseek-v4.1-flash-1214)
ISSUES = ["sofa delivered with one leg missing", "wardrobe door will not close flush", "refund for a cancelled order has not arrived", "delivery team did not turn up", "mattress has a sag after two months", "charged twice for a dining table",
          "assembly booking was moved without notice", "wrong colour armchair delivered", "discount code was not applied", "desk drawer runner broken on arrival", "bed frame slats too short", "gift card shows no balance", "bookcase recalled, wants advice",
          "delivery left in the rain", "extended warranty claim turned down", "order stuck at the depot", "wants to swap a rug size", "finance agreement shows the wrong amount", "old furniture was not taken away as booked", "kitchen stool wobbles", "invoice needed with a company name",
          "scratch across a new sideboard", "lamp hums when dimmed", "part-delivery, two boxes missing", "changed address after dispatch"]
OUTCOME = {5: "In the last quarter the agent actually fixes it in full during the call, and the customer can check that it is fixed.",
           4: "In the last quarter the agent fixes the main thing during the call but one small thing is left for the customer to do.",
           3: "In the last quarter it turns out only half of the problem is dealt with, and the other half is openly left undone.",
           2: "In the last quarter the promised fix falls through and the agent ends with something vague, no date and no reference.",
           1: "In the last quarter it comes out that the agent has given wrong information or made it worse, and the call ends that way."}
TONE = ["warm and chatty from both sides, lots of thanks", "tense, the customer is sarcastic and short", "flat and businesslike", "the customer apologises a lot and the agent is very friendly", "the customer is angry at first and says so in strong but clean words"]
NAMES = ["Marta", "Owen", "Priya", "Callum", "Ines", "Tomasz", "Rhona", "Yusuf", "Bethan", "Leon", "Aoife", "Dmitri", "Sunniva", "Kwame", "Harriet", "Joao", "Elspeth", "Rafiq", "Greta", "Niall"]


def spec(i):
    r = random.Random(7000 + i)
    return {"id": f"call_{i:03d}", "issue": ISSUES[i % len(ISSUES)] if i < 25 else r.choice(ISSUES), "outcome": r.choice([1, 2, 3, 4, 5]), "tone": r.choice(TONE), "customer": r.choice(NAMES), "agent": r.choice(NAMES), "words": r.choice([900, 1000, 1100, 1200]), "aside": r.choice(["the customer's dog", "a train running late", "a house move", "a child's birthday", "a broken phone screen", "a neighbour who signed for something", "a holiday that starts tomorrow", "a new job"])}


def write(s):
    f = OUT / f"{s['id']}.txt"
    if f.exists(): return
    p = f"""Write the transcript of one phone call to the customer line of a furniture shop, Halden Home.
Problem: {s['issue']}. Customer: {s['customer']}. Agent: {s['agent']}{' (a different person from the customer)' if s['agent'] == s['customer'] else ''}. Tone: {s['tone']}.
Length: about {s['words']} words. Format: one line per turn, "Agent: ..." or "Customer: ...", nothing else, no headings, no stage directions.
For the first three quarters it should be impossible to tell how it will end: checking details, waiting, small talk about {s['aside']}, a first idea that seems to work.
{OUTCOME[s['outcome']]} Never let anyone sum up or rate the call. Write the call to its very end, goodbyes or hanging up included. Real speech, with specific dates, amounts and order numbers. Do not make the ending obvious from the tone."""
    for _ in range(3):
        t = chat(MODEL, None, p, job="read_them/make", max_tokens=5000, effort=None if MODEL.startswith("cc:") else "low")["text"].strip()
        if t.count("\n") > 15 and len(t.split()) > 600: break
    f.write_text(t + "\n")


if __name__ == "__main__":
    n = int(sys.argv[1]); OUT.mkdir(exist_ok=True); S = [spec(i) for i in range(1, n + 1)]
    with ThreadPoolExecutor(12) as ex: list(ex.map(write, S))
    (OUT.parent / "specs.json").write_text(json.dumps(S, indent=1))
