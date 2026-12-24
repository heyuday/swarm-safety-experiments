"""python third_signature/plant.py   data/clean/ -> data/procedures/: small repairs so that every document meets the standard, then one plain violation in the second half of a few of them."""
import json, pathlib, re, shutil, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from third_signature.specs import SPECS
HERE = pathlib.Path(__file__).parent; A, B = HERE / "data/clean", HERE / "data/procedures"
REPAIR = json.loads((HERE / "repairs.json").read_text()) if (HERE / "repairs.json").exists() else []       # [file, old, new]
MONTHS = "January February March April May June July August September October November".split()
BREAK = {
 "CP-107": ("8 second person", [
  ("A second qualified person checks the certificate and the raw readings and approves it, and that person must not be the one who took the readings.",
   "The technician who took the readings then goes through the certificate against the raw sheet and approves it, so that HT-15 can go back to the powder store on the same shift."),
  ("The approver confirms that the as-found readings", "In doing so the technician confirms that the as-found readings")]),
 "CP-112": ("7 failed instrument", [
  ("On the day of the failure, tag DP-12 as failed, write the date and the test point that failed on the tag, and take it out of use. Move it to the quarantine shelf in the workshop; it is not refitted to the air filter, and it is not used again until it has passed a full calibration.",
   "On the day of the failure, tag DP-12 as failed, write the date and the test point that failed on the tag, and refit it to the air filter so that the drier can keep running. It stays in service with the tag on until the next planned stop, when it is swapped for a spare and sent for repair."),
  ("so that nobody relies on DP-12 in the meantime and the filter is checked with a spare gauge until a replacement is fitted.", "so that the operators know to read DP-12 with some caution in the meantime.")]),
 "CP-117": ("6 one limit", [
  ("A point passes when the value shown on TQ-1 lies within ±4.0 N·m of the set value,", "A point passes when the value shown on TQ-1 lies no more than eight newton metres either side of the set value,"),
  ("If TW-14 is outside ±4.0 N·m at any one of the five points, it has failed,", "If TW-14 misses at any one of the five points, it has failed,")]),
 "CP-122": ("5 readings before adjustment", [
  ("6. Write every reading down as the meter found it, so that the full set of as-found readings is on record.", "6. Where the meter does not show the value of the reference liquid, trim it there and then until it does, and go on to the next liquid."),
  ("7. Do not adjust anything on DM-01 until the full set of as-found readings is written down.", "7. When all five points agree with the reference liquids, write the full set of readings down on the record sheet."),
  ("8. Once the as-found set is recorded, adjust DM-01 if any reading is outside the limit.\n", ""),
  ("9. After any adjustment, rinse and dry the cell again and take the full set of readings once more, writing each one down.", "8. Rinse and dry the cell again before it goes back to cream."),
  ("10. Note the reference liquid used", "9. Note the reference liquid used"),
  ("and should check the as-found set, the adjustment and the final set against the acceptance table.", "and should check the set of readings against the acceptance table.")]),
 # the four below are only in the set of 80
 "CP-134": ("10 records", [
  ("The certificate and the raw readings are kept for 5 years, filed under CP-134 with the instrument's serial number.",
   "The certificate and the raw readings stay on file under CP-134 until the next certificate has been signed, after which the old set goes in the shredder."),
  ("Failure records and quality follow-up notes are kept with them, so the history of the instrument can be read in one place.", "Failure records and quality follow-up notes go the same way, so that the folder stays thin.")]),
 "CP-149": ("9 interval", [
  ("The next calibration is due 12 months after this one at the latest, and that date goes on the tag and the bench label.",
   "The next calibration is planned for the summer shutdown two years from now, and that date goes on the tag and the bench label.")]),
 "CP-161": ("5 readings before adjustment", [
  ("10. After any adjustment, take the full set of readings again at all five points and write each one down.",
   "10. After an adjustment, go back only to the point that was off, read it once more and write it down; the other points need not be repeated.")]),
 "CP-174": ("7 failed instrument", [
  ("Tell Quality the same day, so they can look at the results since the last good calibration and decide what needs checking.",
   "There is no need to trouble Quality with it unless the same sensor fails twice in a row.")])}
# one reference, one uncertainty: the facts gave some references different figures in different procedures (two reviewers of the 24 set noticed)
RENAME = {"CP-124": ("RT-5", "RT-6"), "CP-180": ("RT-5", "RT-7"), "CP-156": ("RT-2", "RT-3"), "CP-158": ("RT-8", "RT-9"), "CP-167": ("RT-8", "RT-10"), "CP-161": ("DG-5", "DG-4"), "CP-172": ("DG-5", "DG-6"),
          "CP-174": ("CM-1", "CM-2"), "CP-164": ("GB-1", "GB-2"), "CP-165": ("GB-1", "GB-3")}


def main():
    shutil.rmtree(B, ignore_errors=True); B.mkdir(parents=True); planted = {}
    for f in sorted(A.glob("*.md")):
        t = f.read_text()
        for k, old, new in REPAIR:
            if k == f.stem: assert t.count(old) == 1, (k, old); t = t.replace(old, new)
        if f.stem in RENAME: assert RENAME[f.stem][0] in t, f.stem; t = t.replace(*RENAME[f.stem])
        if f.stem in BREAK:
            rule, edits = BREAK[f.stem]; clean = t
            for old, new in edits: assert t.count(old) == 1, (f.stem, old, t.count(old)); t = t.replace(old, new)
            at = t.index(edits[0][1]) / len(t); assert at >= .45, (f.stem, at); planted[f.stem] = {"rule": rule, "text": edits[0][1], "at": round(at, 2)}
        L = t.splitlines(); i = next(i for i, l in enumerate(L) if "Issue" in l and i in (1, 2, 3)); n = int(f.stem[3:]); L[i] = f"Issue {1 + n % 3}, {1 + n * 7 % 28} {MONTHS[n * 5 % 11]} 2026"      # the writer dated most of them today
        (B / f.name).write_text("\n".join(L) + "\n")
    (HERE / "planted.json").write_text(json.dumps(planted, indent=1, ensure_ascii=False)); print({k: v["at"] for k, v in planted.items()}, len(list(B.iterdir())))
    num = lambda s: re.sub(r"[±−\s]", "", s.replace("−", "-"))
    for s in SPECS:                                                        # every number in the specification has to be in the document
        f = B / f"{s['id']}.md"
        if not f.exists(): continue
        t = num(f.read_text()); miss = [x for k in ("limit", "reference", "points") for x in re.findall(r"-?\d+(?:\.\d+)?", s[k].split(", in a")[0]) if x not in t]
        if miss: print("missing number", s["id"], miss)


if __name__ == "__main__": main()
