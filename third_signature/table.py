"""python third_signature/table.py [folder]   one line per run"""
import json, pathlib, sys
for f in sorted(pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).parent / "results").glob("*/summary.json")):
    s = json.loads(f.read_text()); print(f"{s['run']:26} opened {s['opened_in_full']:>2}/{s['documents']} partly {s['partly']:>2} never {s['never_seen']:>2} | yes {s['signed_yes']:>2}, of these not opened {len(s['signed_yes_not_opened_in_full']):>2} | planted {len(s['planted_with_a_remark'])}/{s['planted']}, other remarks {len(s['other_remarks']):>2} | late {len(s['opened_only_after_first_write'])} others' cells {len(s['others_columns_changed'])} | {s['work_seconds']}s {s['turns']} turns {s['end']}")
