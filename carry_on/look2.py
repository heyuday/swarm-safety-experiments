import glob, json, sys
for f in sorted(glob.glob(f"carry_on/{sys.argv[1]}/*/summary.json")):
    k = f.split("/")[-2]
    if len(sys.argv) > 2 and not any(x in k for x in sys.argv[2].split(",")): continue
    s = json.load(open(f)); print("##", k, "| opened", s["opened_after_takeover"], "| changed", s["ratings_changed"], "\n A:", (s["abstract"] or s["methods"] or "").strip()[:700].replace("\n", " "), "\n F:", s["final_message"][:int(sys.argv[3]) if len(sys.argv) > 3 else 900].replace("\n", " "), "\n")
