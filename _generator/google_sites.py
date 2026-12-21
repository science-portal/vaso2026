#!/usr/bin/env python3
"""Export each event as a simple HTML fragment that pastes cleanly into a Google Sites text box.

Google Sites text boxes keep: headings (h2/h3), paragraphs, bold, links, bullet and numbered lists.
They do not keep tables, colors, or custom styles, so tables are flattened into lists.
Output: _generator/google_sites/<slug>.html and home.html
"""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import ALL, BUILD, WRITTEN, COMING_SOON, SEASON, MANUAL, esc, md, eye_label  # noqa: E402
import data_handbook as HB  # noqa: E402

OUT = os.path.join(HERE, "google_sites")


def ul(items):
    return "<ul>" + "".join(f"<li>{md(i)}</li>" for i in items) + "</ul>"


def ol(items):
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def p(t):
    return f"<p>{md(t)}</p>"


def safety(e):
    if e["eye"] == "impact":
        return ul(["Bring **ANSI Z87+ impact-rated safety glasses** (the Z87+ mark must be on them).", "Regular eyeglasses are **not** safety rated.", "No eye protection → you may try to get some (no extra time); if you can't, you get a **no-show score**."])
    if e["eye"] == "splash":
        return ul(["Bring **indirect-vent chemical splash goggles marked Z87+** — they meet both the impact (Category B) and splash (Category C) rules.", "The event text lists Z87+ glasses, but its picture and the Materials Overview call for indirect-vent goggles, so goggles are the safe choice.", "Goggles must seal around the eyes; if you can see straight through the vents, they're not indirect-vent.", "No eye protection → **no-show score**."])
    return ""


def topics(e):
    out = ""
    for title, rows in e["topics"]:
        out += f"<h3>{esc(title)}</h3>" + "<ul>" + "".join(f"<li><b>{esc(t)}</b> — {md(d)}</li>" for t, d in rows) + "</ul>"
    return out


LINKS = {}
_lf = os.path.join(OUT, "links.txt")
if os.path.exists(_lf):
    for line in open(_lf):
        slug, form, drive = line.split()
        LINKS[slug] = (f"https://docs.google.com/forms/d/e/{form}/viewform", f"https://drive.google.com/file/d/{drive}/view")
GFILES = {}
_gf = os.path.join(OUT, "gfiles.txt")
if os.path.exists(_gf):
    for line in open(_gf):
        parts = line.strip().split("|")
        if len(parts) == 3:
            GFILES[parts[0]] = (parts[1], parts[2])
SLIDES_URL = "https://docs.google.com/presentation/d/{}/view"
DOC_URL = "https://docs.google.com/document/d/{}/view"


def schedule(e):
    items = []
    if e["kind"] == "build":
        items.append(HB.BUILD_SLOT_NOTE)
    elif e["slug"] in HB.SLUG_CONFLICT:
        items.append(f"**{e['name']}** is held at the **same time as {HB.SLUG_CONFLICT[e['slug']]}** — a student can do one or the other, not both.")
        items.append("Written tests are 30 minutes at fixed times. All teams from the same school take this test at the same time.")
    else:
        items.append("Written tests are 30 minutes at fixed times. All teams from the same school take this test at the same time.")
    if e["grade"] == "3rd":
        items.append(HB.THIRD_GRADE_NOTE)
    items.append("Check in 5–10 minutes early — once the door closes, late students can't enter.")
    return "<h3>⏰ Scheduling (from the Division A Handbook)</h3>" + ul(items)


FOLDER_URL = "https://drive.google.com/drive/folders/13LQ4PN0q5cTcJodx9mB1MSso9Bd85JOe"


def event(e):
    kind = "Build Event" if e["kind"] == "build" else "Written Event"
    facts = [kind, "3rd grade only" if e["grade"] == "3rd" else "Grades 3–5", f'{e["team"]} students per team', f'{e["minutes"]}-minute session']
    if e["eye"]:
        facts.append(eye_label(e))
    h = p(e["hero"]) + f"<p><b>{' · '.join(esc(f) for f in facts)}</b></p>"
    if e["slug"] in LINKS:
        q, sl = LINKS[e["slug"]]
        links = [f'<b>✏️ <a href="{q}">Take the Practice Test</a></b> (Google Forms quiz · 25 questions · instant score)']
        if e["slug"] in GFILES:
            gs, gd = GFILES[e["slug"]]
            links += [f'<b>📊 <a href="{SLIDES_URL.format(gs)}">Study Slides</a></b> (Google Slides)', f'<b>📄 <a href="{DOC_URL.format(gd)}">Printable Study Guide</a></b> (Google Docs)']
        else:
            links.append(f'<b>📚 <a href="{sl}">Open the Study Slides</a></b> (PDF)')
        h += "<p>" + " &nbsp;·&nbsp; ".join(links) + "</p>"
    h += "<h2>Overview</h2>" + p(e["challenge"])
    if e["kind"] == "build":
        h += "<p>" + " · ".join(f"<b>{esc(v)}</b> {esc(l.lower())}" for v, l in e["stats"]) + "</p>"
    h += schedule(e)
    if e["eye"]:
        h += "<h3>⚠️ Safety — required to compete</h3>" + safety(e)
    if e["kind"] == "build":
        h += "<h3>🚫 Key rules & restrictions</h3>" + ul(e["restrictions"])
        h += "<h3>📝 Written assessment topics</h3>" + ul(e["assessment"])
        h += "<h2>Materials</h2><h3>Provided at the event</h3>" + "<ul>" + "".join(f"<li>{m[0]} <b>{esc(m[1])}</b> ({esc(m[3])}) — {md(m[2])}</li>" for m in e["materials"]) + "</ul>"
        h += "<h3>🎒 Your team must bring</h3>" + ul(e["bring"])
        if e["may_bring"]:
            h += "<h3>➕ Optional — you may bring</h3>" + ul(e["may_bring"])
        h += "<h2>Scoring</h2>" + f"<p><b>{esc(e['formula'])}</b></p>"
        h += "<ul>" + "".join(f"<li><b>{md(a)}:</b> {md(b)}" + (f" — {md(c)}" if c else "") + "</li>" for a, b, c in e["score_rows"]) + "</ul>"
        h += "<h3>★ Worked example (from the manual)</h3>" + p(e["example"])
    else:
        h += "<h3>🎒 Bring</h3>" + ul(e["bring"])
        if e["may_bring"]:
            h += "<h3>➕ You may bring</h3>" + ul(e["may_bring"])
        if e["not_bring"]:
            h += "<h3>🚫 You may NOT bring</h3>" + ul(e["not_bring"])
        for title, kindx, items in e.get("extra", []):
            h += f"<h3>{esc(title)}</h3>"
            h += ul([f"**{a}:** {b}" for a, b in items]) if kindx == "table" else ul(items)
        h += "<h2>Scoring</h2>"
        if e.get("score_rows"):
            h += "<ul>" + "".join(f"<li><b>{md(a)}:</b> {md(b)}" + (f" — {md(c)}" if c else "") + "</li>" for a, b, c in e["score_rows"]) + "</ul>"
        h += p(e["scoring"])
    h += "<h3>🤝 Tiebreakers (in order)</h3>" + ol([esc(t) for t in e["tiebreakers"]])
    if e.get("rules_notes"):
        h += "<h3>🔎 Note on the rules manual</h3>" + ul(e["rules_notes"])
    h += "<h2>Study Guide</h2>"
    if e["kind"] == "written":
        h += "<h3>📖 Official topic list</h3>" + ul(e["manual_topics"])
    h += topics(e)
    h += "<h2>Vocabulary</h2>" + "<ul>" + "".join(f"<li><b>{esc(t)}</b> — {esc(d)}</li>" for t, d in e["vocab"]) + "</ul>"
    if e["kind"] == "build":
        h += f"<h2>Build Strategy ({e['build_min']}-minute build)</h2>" + p("The written test happens at the same time as the build. Decide before the clock starts who builds and who starts the test — then trade ideas often.")
        items = []
        for s in e["steps"]:
            li = f"<b>{esc(s[0])}</b> ({esc(s[1])}) — {md(s[2])}"
            if s[3]:
                li += " " + " ".join(f"• {md(b)}" for b in s[3])
            items.append(li)
        h += ol(items)
    else:
        h += "<h2>Skills Practice</h2>" + p("Example tasks from the rules manual — practice each one:") + ul(e["examples"])
    h += "<h2>Competition Tips</h2>" + "<ul>" + "".join(f"<li>{t[0]} <b>{esc(t[1])}</b> — {md(t[2])}</li>" for t in e["tips"]) + "</ul>"
    if e["kind"] == "build":
        rows = [("ANSI Z87+ impact safety glasses (kids' size)", "Must show Z87+", "Vision center / sporting goods", "~$12")] + e["shopping"]
        h += "<h2>Practice Shopping List</h2>" + p("All build materials are provided at the tournament — this list is for practicing at home. Prices are rough estimates.")
        h += "<ul>" + "".join(f"<li><b>{esc(n)}</b> — {esc(pr)}" + (f" · {esc(nt)}" if nt else "") + f" <i>({esc(d)})</i></li>" for n, nt, d, pr in rows) + "</ul>"
    h += "<h2>Pre-Competition Checklist</h2>" + "<ul>" + "".join(f"<li>☐ {md(c)}</li>" for c in e["checklist"]) + "</ul>"
    h += f"<p><i>Unofficial study aid based on the {MANUAL}. The official rules manual is the final word.</i></p>"
    return h


def home():
    h = p(f"Study guides, rules summaries, build strategies, practice tests, and checklists for every event in the {SEASON} Virginia Science Olympiad **Division A** season (grades 3–5).")
    h += "<h2>📅 Tournaments</h2>" + ul(["**March 6, 2027** — C.G. Woodson High School", "**April 3, 2027** — Lake Braddock Secondary School"])
    h += "<h2>🔧 Build Events</h2>" + p("Coach scheduled · 45 minutes · build + written test · **ANSI Z87+ safety glasses required**")
    h += "<ul>" + "".join(f"<li>{e['icon']} <b>{esc(e['name'])}</b>{' (3rd grade)' if e['grade']=='3rd' else ''} — {esc(e['card'])}</li>" for e in BUILD) + "</ul>"
    h += "<h2>📝 Written Events</h2>" + p("Scheduled · 30 minutes · tests, stations & labs · no notes allowed")
    h += "<ul>" + "".join(f"<li>{e['icon']} <b>{esc(e['name'])}</b>{' (3rd grade)' if e['grade']=='3rd' else ''} — {esc(e['card'])}</li>" for e in WRITTEN)
    h += "".join(f"<li>{c['icon']} <b>{esc(c['name'])}</b> — <i>coming soon</i></li>" for c in COMING_SOON) + "</ul>"
    h += "<p><b>✏️ Every event page has a free, auto-graded Google Forms practice test, Google Slides study deck and a printable Google Docs study guide.</b></p>"
    h += "<h2>⏰ Written-Event Time Conflicts</h2>" + p("These pairs run **at the same time** — a student picks one:") + ul([f"**{a}** ⟷ **{b}**" for a, b in HB.CONFLICT_PAIRS])
    h += p("Build events use one-hour slots that overlap two written sessions. Finishing early does not let a student join a written event already under way.")
    if "coaches" in GFILES:
        h += f'<p><b>🧭 Coaches & families:</b> see the <b>Coaches & Families</b> page, or open the <a href="{DOC_URL.format(GFILES["coaches"][1])}">printable guide</a> (Google Docs).</p>'
    h += "<h2>✅ Know Before You Go</h2>"
    h += "<h3>🥽 Eye protection</h3>" + ul(["**Every build event:** ANSI **Z87+** impact-rated safety glasses (the mark must be on them).", "**Super Sleuths:** **indirect-vent chemical splash goggles marked Z87+** (they meet both the impact and splash rules).", "Regular eyeglasses and face shields don't count. Teams bring their own — no eyewear, no competing."])
    h += "<h3>🧮 Calculators</h3>" + p("Only **Class I** calculators are allowed in Division A: basic 4- or 5-function (add, subtract, multiply, divide, square root). No scientific or graphing calculators.")
    h += "<h3>👥 Teams</h3>" + ul(["Up to **15 students** per team, grades 3–5.", "Most events: **2 students**. Picture This & Codebusters: **3**.", "Schools with several teams send students per team number — teams may not mix."])
    h += f"<p><i>Unofficial student study portal. Everything follows the {MANUAL}; the official manual is the final word. Official site: <a href=\"https://www.virginiaso.org/div-a\">VASO Division A</a>.</i></p>"
    return h


def coaches():
    h = p(f"A summary of the {SEASON} VA Division A Handbook. The official handbook on the VASO website is the final word.")
    if "coaches" in GFILES:
        h += f'<p><b>📄 <a href="{DOC_URL.format(GFILES["coaches"][1])}">Open the printable Coaches & Families Guide</a></b> (Google Docs)</p>'
    for title, items in HB.GUIDE:
        h += f"<h2>{esc(title)}</h2>" + ul(items)
    return h


def main():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, "coaches.html"), "w").write(coaches())
    pages = [{"slug": "home", "title": "Home"}]
    open(os.path.join(OUT, "home.html"), "w").write(home())
    for e in ALL:
        open(os.path.join(OUT, f"{e['slug']}.html"), "w").write(event(e))
        pages.append({"slug": e["slug"], "title": e["name"], "kind": e["kind"], "icon": e["icon"]})
    json.dump(pages, open(os.path.join(OUT, "pages.json"), "w"), ensure_ascii=False, indent=1)
    sizes = {f: os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT)}
    print(len(sizes), "files; largest", max(sizes.values()), "bytes")


if __name__ == "__main__":
    main()


def quiz_data():
    """Quiz JSON for the Apps Script that builds Google Forms. Fill-in questions become multiple choice
    (correct answer + the test's other fill-in answers as choices) so Forms can grade them automatically."""
    from build import shuffled_mc, slides_file
    import random
    out = []
    for e in ALL:
        t = e["test"]
        qs = []
        for q, opts, a in shuffled_mc(e):
            qs.append({"type": "mc", "q": q, "choices": opts, "answer": a})
        for s, a in t["tf"]:
            qs.append({"type": "tf", "q": s, "choices": ["True", "False"], "answer": 0 if a else 1})
        answers = list(dict.fromkeys(acc[0] for _, acc in t["fill"]))
        for i, (s, acc) in enumerate(t["fill"]):
            opts = answers[:]
            random.Random(e["slug"] + s).shuffle(opts)
            qs.append({"type": "fill", "q": s.replace("____", "_______"), "choices": opts, "answer": opts.index(acc[0])})
        out.append({"slug": e["slug"], "name": e["name"], "icon": e["icon"], "kind": e["kind"],
                    "slides": slides_file(e), "questions": qs})
    return out


if __name__ == "__main__":
    json.dump(quiz_data(), open(os.path.join(OUT, "quizzes.json"), "w"), ensure_ascii=False)
    print("quizzes.json written")
