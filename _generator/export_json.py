"""Export all event content (plus handbook notes) as JSON for the PPTX/DOCX builders."""
import json, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build import ALL, SEASON, MANUAL, eye_label, plain
import data_handbook as HB

def sched(e):
    s = []
    if e["kind"] == "build":
        s.append(HB.BUILD_SLOT_NOTE)
    elif e["slug"] in HB.SLUG_CONFLICT:
        s.append(f"{e['name']} runs at the same time as {HB.SLUG_CONFLICT[e['slug']]} — a student picks one.")
        s.append("Written tests are 30 minutes at fixed times; all teams from a school test together.")
    if e["grade"] == "3rd":
        s.append(HB.THIRD_GRADE_NOTE)
    s.append("Check in 5–10 minutes early. Once the door closes, late students can't enter.")
    return s

def eye(e):
    return {"impact": ["Bring ANSI Z87+ impact-rated safety glasses, worn the whole time.", "Regular eyeglasses are not safety rated.", "No eye protection = no-show score."],
            "splash": ["Bring indirect-vent splash goggles marked Z87+ (they meet both impact and splash rules).", "The event text lists Z87+ glasses; its picture and the Materials Overview say indirect-vent goggles.", "No eye protection = no-show score."],
            None: ["No safety equipment is required for this event."]}[e["eye"]]

out = []
for e in ALL:
    d = {k: v for k, v in e.items() if k != "test"}
    d["schedule"] = sched(e)
    d["eye_items"] = eye(e)
    d["eye_label"] = eye_label(e)
    out.append(d)
json.dump({"season": SEASON, "manual": MANUAL, "events": out, "guide": HB.GUIDE, "conflicts": HB.CONFLICT_PAIRS},
          open(sys.argv[1], "w"), ensure_ascii=False)
print(len(out), "events exported")
