#!/usr/bin/env python3
"""Generate the 2026–2027 VA Division A portal (landing page, event pages, practice tests, slide HTML).

Run from the repo root:  python3 _generator/build.py
Slides PDFs are rendered separately by _generator/slides.py.
"""
import html, json, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import data_build_a, data_build_b, data_written_a, data_written_b, data_handbook as HB  # noqa: E402

BUILD = data_build_a.EVENTS + data_build_b.EVENTS
WRITTEN = data_written_a.EVENTS + data_written_b.EVENTS
ALL = BUILD + WRITTEN
SEASON = "2026–2027"
MANUAL = "2026–2027 VA Division A Rules Manual"
SITE_TITLE = "VA Division A Science Olympiad"
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Exo+2:wght@700;800&display=swap" rel="stylesheet">'
COMING_SOON = [
    dict(name="Picture This", icon="🎨", grade="3rd", team=3, kind="written", desc="Teammates take turns sketching science terms from a 100-term list while partners guess. Study page coming soon."),
    dict(name="Codebusters", icon="🔐", grade="all", team=3, kind="written", desc="Crack Atbash, Caesar, Aristocrat, Pigpen, Polybius, Vigenère, and more. Study page coming soon."),
]


def esc(s):
    return html.escape(str(s), quote=True)


def md(s):
    """Escape, then allow **bold**."""
    return re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", esc(s))


def plain(s):
    return re.sub(r"\*\*(.+?)\*\*", r"\1", s)


def test_file(e):
    return f"tests/{e['file']}_Test.html"


def slides_file(e):
    return f"slides/{e['file']}_StudySlides.pdf"


def eye_label(e):
    return {"impact": "ANSI Z87+ impact glasses", "splash": "Z87+ indirect-vent goggles", None: "No eye protection"}[e["eye"]]


# ───────────────────────── shared chrome ─────────────────────────

def head(title, desc, prefix, accent=None):
    style = f' style="--acc:{accent}"' if accent else ""
    return f"""<!DOCTYPE html>
<html lang="en"{style}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="theme-color" content="#080D1A">
<script>try{{if(localStorage.getItem('va-theme')==='light')document.documentElement.classList.add('light')}}catch(e){{}}</script>
{FONTS}
<link rel="stylesheet" href="{prefix}assets/site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""


def nav(prefix, active=None):
    def links(evts, mobile=False):
        out = []
        for e in evts:
            cls = " active" if e["slug"] == active else ""
            tag = "3rd" if e["grade"] == "3rd" else ""
            if mobile:
                out.append(f'<a class="gnav-mlink{cls}" href="{prefix}{e["slug"]}.html">{e["icon"]} {esc(e["name"])}</a>')
            else:
                out.append(f'<a class="{cls.strip()}" href="{prefix}{e["slug"]}.html"><span class="di">{e["icon"]}</span>{esc(e["name"])}<span class="dt">{tag}</span></a>')
        return "".join(out)

    home_cls = " active" if active == "home" else ""
    b_act = " active" if any(e["slug"] == active for e in BUILD) else ""
    w_act = " active" if any(e["slug"] == active for e in WRITTEN) else ""
    return f"""<nav class="gnav" aria-label="Main">
  <div class="gnav-inner">
    <a class="gnav-logo" href="{prefix}index.html">⚗️ <span>VA Olympiad</span></a>
    <div class="gnav-links">
      <a class="gnav-link{home_cls}" href="{prefix}index.html">Home</a>
      <div class="gnav-item"><button class="gnav-link{b_act}" data-drop aria-expanded="false" aria-haspopup="true">Build Events <span class="caret">▾</span></button>
        <div class="gnav-drop"><div class="gnav-drop-label">Build · 45 min · eye protection required</div>{links(BUILD)}</div></div>
      <div class="gnav-item"><button class="gnav-link{w_act}" data-drop aria-expanded="false" aria-haspopup="true">Written Events <span class="caret">▾</span></button>
        <div class="gnav-drop"><div class="gnav-drop-label">Written & lab · 30 min</div>{links(WRITTEN)}</div></div>
      <a class="gnav-link{' active' if active == 'coaches' else ''}" href="{prefix}coaches.html">Coaches & Families</a>
    </div>
    <div class="yr-switch" role="group" aria-label="Season"><a href="{prefix}2026/index.html">2026</a><a href="{prefix}index.html" class="on" aria-current="true">2027</a></div>
    <button class="icon-btn" data-theme-toggle aria-label="Toggle theme">☀️</button>
    <button class="icon-btn gnav-burger" data-burger aria-label="Menu" aria-expanded="false" aria-controls="gnav-mobile">☰</button>
  </div>
  <div class="gnav-mobile" id="gnav-mobile">
    <a class="gnav-mlink{home_cls}" href="{prefix}index.html">🏠 Home</a>
    <div class="gnav-msection">Build Events</div>{links(BUILD, True)}
    <div class="gnav-msection">Written Events</div>{links(WRITTEN, True)}
    <div class="gnav-msection">More</div><a class="gnav-mlink" href="{prefix}coaches.html">🧭 Coaches & Families guide</a>
    <div class="gnav-msection">Past seasons</div><a class="gnav-mlink" href="{prefix}2026/index.html">📁 2025–2026 archive</a>
  </div>
</nav>
"""


def foot(prefix, extra=""):
    return f"""<footer>
  <span>{SITE_TITLE} · Student Portal · {SEASON}{extra}</span>
  <span><a href="https://www.virginiaso.org/div-a" target="_blank" rel="noopener">VASO Division A ↗</a> · <a href="{prefix}2026/index.html">2025–26 archive</a> · Unofficial study aid — the official rules manual governs</span>
</footer>
<script src="{prefix}assets/site.js"></script>
</body>
</html>
"""


# ───────────────────────── landing page ─────────────────────────

def ecard(e):
    tags = [f'<span class="tag {e["kind"]}">{"Build" if e["kind"]=="build" else "Written"}</span>']
    if e["grade"] == "3rd":
        tags.append('<span class="tag g3">3rd Grade</span>')
    if e["eye"] == "splash":
        tags.append('<span class="tag goggle">Goggles</span>')
    if e["kind"] == "build":
        meta = f'{e["build_min"]} min build'
    else:
        meta = f'{e["minutes"]} min test'
    f = ("3rd " if e["grade"] == "3rd" else "") + e["kind"]
    return f"""<article class="ecard" style="--acc:{e['accent']}" data-f="{f}">
  <div class="ecard-top"><span class="ecard-icon" aria-hidden="true">{e['icon']}</span><div class="tags">{''.join(tags)}</div></div>
  <h3><a class="stretch" href="{e['slug']}.html">{esc(e['name'])}</a></h3>
  <p>{esc(e['card'])}</p>
  <div class="ecard-foot"><span>{meta}</span><span class="ecard-links"><a href="{slides_file(e)}" target="_blank" rel="noopener" title="Study slides (PDF)">Slides</a><a href="{test_file(e)}" title="Practice test">Test</a></span></div>
</article>"""


def soon_card(c):
    tags = '<span class="tag written">Written</span>' + ('<span class="tag g3">3rd Grade</span>' if c["grade"] == "3rd" else "")
    return f"""<article class="ecard soon" style="--acc:#8899AA" data-f="{'3rd ' if c['grade']=='3rd' else ''}written">
  <div class="ecard-top"><span class="ecard-icon" aria-hidden="true">{c['icon']}</span><div class="tags">{tags}</div></div>
  <h3>{esc(c['name'])}</h3><p>{esc(c['desc'])}</p>
  <div class="ecard-foot"><span>{c['team']} students per team</span><span>Coming soon</span></div>
</article>"""


def filters(grid_id):
    return f"""<div class="filters" data-grid="{grid_id}" role="group" aria-label="Filter events"><button class="on" data-f="all" aria-pressed="true">All</button><button data-f="3rd" aria-pressed="false">3rd grade only</button></div>"""


def landing():
    n_events = len(ALL) + len(COMING_SOON)
    out = head(f"{SITE_TITLE} — {SEASON}", "Study guides, practice tests, slides, and build strategies for the 2026–2027 Virginia Science Olympiad Division A season.", "")
    out += nav("", "home")
    out += f"""<main class="page" id="main">
  <section class="hero">
    <div>
      <div class="hero-eyebrow">Virginia Science Olympiad · Division A · Grades 3–5</div>
      <h1>Science Olympiad<em>Student Portal {SEASON}</em></h1>
      <p class="hero-sub">Study guides, interactive practice tests, study slides, build strategies, and checklists for every event in the new {SEASON} season.</p>
      <div class="cta"><a href="#build" class="btn primary">Build Events</a><a href="#written" class="btn">Written Events</a><a href="https://www.virginiaso.org/div-a" target="_blank" rel="noopener" class="btn">VASO ↗</a></div>
    </div>
    <aside class="stats-panel" aria-label="Season at a glance">
      <div class="stat"><div class="stat-num">{n_events}</div><div class="stat-lbl">Events</div></div>
      <div class="stat"><div class="stat-num">{len(BUILD)}</div><div class="stat-lbl">Build</div></div>
      <div class="stat"><div class="stat-num">{len(WRITTEN)+len(COMING_SOON)}</div><div class="stat-lbl">Written</div></div>
      <div class="stat-div"></div>
      <div class="dates">
        <div class="date-row"><div class="date-cal"><span>Mar</span><b>6</b></div><div><strong>Tournament 1</strong>C.G. Woodson High School</div></div>
        <div class="date-row"><div class="date-cal"><span>Apr</span><b>3</b></div><div><strong>Tournament 2</strong>Lake Braddock Secondary School</div></div>
      </div>
    </aside>
  </section>

  <div class="banner"><strong>New season, new events!</strong> Everything here follows the {MANUAL}. Teams have up to 15 students, competing in pairs or trios across about 22 events. Looking for last year's events (Ocean Science, Shock Value, Gravity Vehicle…)? They're in the <a href="2026/index.html" style="color:var(--acc);font-weight:700">2025–26 archive</a>.</div>

  <section id="build">
    <div class="sec-row"><div><h2>Build Events</h2><div class="sub">Coach scheduled · 45 minutes · build + written test</div></div><span class="pill" style="--acc:#F5A623;color:#F5A623;border-color:rgba(245,166,35,.4);background:rgba(245,166,35,.1)">ANSI Z87+ glasses required</span></div>
    {filters('grid-build')}
    <div class="cards" id="grid-build">{''.join(ecard(e) for e in BUILD)}</div>
  </section>

  <section id="written">
    <div class="sec-row"><div><h2>Written Events</h2><div class="sub">Scheduled · 30 minutes · tests, stations & labs</div></div><span class="pill" style="color:#4FC3F7;border-color:rgba(79,195,247,.4);background:rgba(79,195,247,.1)">No notes allowed</span></div>
    {filters('grid-written')}
    <div class="cards" id="grid-written">{''.join(ecard(e) for e in WRITTEN)}{''.join(soon_card(c) for c in COMING_SOON)}</div>
  </section>

  <section id="about">
    <div class="sec-row"><div><h2>Know Before You Go</h2><div class="sub">Rules that apply to every event</div></div></div>
    <div class="about">
      <div class="card"><h3>🥽 Eye protection</h3><ul>
        <li><strong>Every build event:</strong> ANSI <strong>Z87+</strong> impact-rated safety glasses (the mark must be on them).</li>
        <li><strong>Super Sleuths:</strong> <strong>indirect-vent chemical splash goggles</strong> (Category C).</li>
        <li>Regular eyeglasses and face shields don't count. Teams bring their own — no eyewear, no competing.</li></ul></div>
      <div class="card"><h3>🧮 Calculators</h3><p>Only <strong>Class I</strong> calculators are allowed in Division A: basic 4- or 5-function (add, subtract, multiply, divide, square root). No scientific or graphing calculators.</p></div>
      <div class="card"><h3>👥 Teams</h3><ul>
        <li>Up to <strong>15 students</strong> per team, grades 3–5.</li>
        <li>Most events: <strong>2 students</strong>. Picture This & Codebusters: <strong>3</strong>.</li>
        <li>Schools with several teams send students per team number — teams may not mix.</li></ul></div>
      <div class="card"><h3>⏰ Written-event time conflicts</h3><p>These pairs run at the same time — pick one:</p><ul>{''.join(f"<li><strong>{esc(a)}</strong> ⟷ <strong>{esc(b)}</strong></li>" for a, b in HB.CONFLICT_PAIRS)}</ul><p style="margin-top:8px">Build events take a one-hour slot that overlaps two written sessions.</p></div>
      <div class="card"><h3>🏅 Awards</h3><ul><li>Medals for the <strong>top 10</strong> in each event.</li><li>No team trophies — results aren't combined.</li><li>Parade of Teams before awards — bring a banner!</li><li>A coach must collect medals; none are mailed.</li></ul><p style="margin-top:8px"><a href="coaches.html" style="color:var(--acc-ink);font-weight:700">Full Coaches & Families guide →</a></p></div>
      <div class="card"><h3>📘 How to use this site</h3><ul>
        <li>Each event page has a <strong>Study Guide</strong>, <strong>flashcards</strong>, <strong>slides</strong>, and an auto-graded <strong>practice test</strong>.</li>
        <li>Build events add <strong>materials</strong>, <strong>scoring math</strong>, a <strong>build plan</strong>, and a <strong>shopping list</strong> for home practice.</li>
        <li>Checklists save on this device so you can tick items off at practice.</li></ul></div>
    </div>
  </section>
</main>
"""
    out += foot("")
    return out


# ───────────────────────── event page ─────────────────────────

def tabbar(tabs):
    btns = "".join(f'<button class="tab-btn" role="tab" data-tab="{t}" aria-selected="{"true" if i==0 else "false"}" aria-controls="tab-{t}" tabindex="{0 if i==0 else -1}">{esc(lbl)}</button>' for i, (t, lbl) in enumerate(tabs))
    return f'<div class="tab-nav" role="tablist" aria-label="Event sections">{btns}</div>'


def panel(tid, title, sub, body, first=False):
    return f'<section class="tab-panel{" active" if first else ""}" id="tab-{tid}" role="tabpanel" aria-label="{esc(title)}"><h2 class="h2">{esc(title)}</h2><div class="h2sub">{esc(sub)}</div>{body}</section>'


def callout(kind, title, items=None, text=None):
    body = f"<p>{md(text)}</p>" if text else "<ul>" + "".join(f"<li>{md(i)}</li>" for i in items) + "</ul>"
    return f'<div class="callout {kind}"><h4>{title}</h4>{body}</div>'


def eye_callout(e):
    if e["eye"] == "impact":
        return callout("gold", "⚠️ Safety — required to compete", ["Bring **ANSI Z87+ impact-rated safety glasses** (the Z87+ mark must be on them).", "Regular eyeglasses are **not** safety rated.", "No eye protection → you may try to get some (no extra time); if you can't, you get a **no-show score**."])
    if e["eye"] == "splash":
        return callout("gold", "⚠️ Safety — required to compete", ["Bring **indirect-vent chemical splash goggles that are also marked Z87+** — they count as both impact (Category B) and splash (Category C) protection.", "Why: this event's text lists Z87+ impact glasses, but its picture and the Materials Overview say indirect-vent goggles. Z87+ indirect-vent goggles satisfy both.", "Goggles must seal around the eyes; if you can see straight through the vents, they're not indirect-vent.", "No eye protection → you may try to get some (no extra time); if you can't, you get a **no-show score**."])
    return ""


def schedule_callout(e):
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
    return callout("note", "⏰ Scheduling (from the Division A Handbook)", items)


def topics_html(e):
    cards = []
    for title, rows in e["topics"]:
        dl = "".join(f'<div class="row"><dt>{esc(t)}</dt><dd>{md(d)}</dd></div>' for t, d in rows)
        cards.append(f'<div class="topic"><h4>{esc(title)}</h4><dl>{dl}</dl></div>')
    return f'<div class="topic-grid">{"".join(cards)}</div>'


def vocab_html(e):
    rows = "".join(f'<tr data-term="{esc((t+" "+d).lower())}"><td>{esc(t)}</td><td>{esc(d)}</td></tr>' for t, d in e["vocab"])
    flash = "".join(f'<div class="flash" tabindex="0" role="button" aria-label="Flashcard: {esc(t)}" data-term="{esc((t+" "+d).lower())}"><div class="flash-in"><div class="flash-f">{esc(t)}</div><div class="flash-b">{esc(d)}</div></div></div>' for t, d in e["vocab"])
    return f"""<div class="vocab-tools"><input id="vocab-filter" type="search" placeholder="Search {len(e['vocab'])} terms…" aria-label="Search vocabulary"><button class="btn" id="flip-all" type="button">Flip all cards</button></div>
<div class="flash-grid">{flash}</div><p class="hint">Tap a card to flip it. Say the definition out loud before you flip!</p>
<div class="divider"></div><div class="tbl-wrap"><table class="tbl"><thead><tr><th>Term</th><th>Definition</th></tr></thead><tbody>{rows}</tbody></table></div>"""


GFILES = {}
_gf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "google_sites", "gfiles.txt")
if os.path.exists(_gf):
    for _l in open(_gf):
        _p = _l.strip().split("|")
        if len(_p) == 3:
            GFILES[_p[0]] = _p[1:]


def google_res(e):
    if e["slug"] not in GFILES:
        return ""
    gs, gd = GFILES[e["slug"]]
    return f"""
  <a class="res" href="https://docs.google.com/presentation/d/{gs}/view" target="_blank" rel="noopener"><span class="e">📊</span><h4>Google Slides</h4><p>The same study deck in Google Slides — make a copy to edit it for your team.</p><span class="go">Open in Slides ↗</span></a>
  <a class="res" href="https://docs.google.com/document/d/{gd}/view" target="_blank" rel="noopener"><span class="e">📄</span><h4>Printable Study Guide</h4><p>Everything on this page as a Google Doc — print it or make a copy to add notes.</p><span class="go">Open in Docs ↗</span></a>"""


def resources_html(e, prefix=""):
    return f"""<div class="res-grid">{google_res(e)}
  <a class="res" href="{slides_file(e)}" target="_blank" rel="noopener"><span class="e">📚</span><h4>Study Slides (PDF)</h4><p>Rules, scoring, every study-guide topic, vocabulary, and tips — great for team practice or printing.</p><span class="go">Open PDF ↗</span></a>
  <a class="res" href="{test_file(e)}"><span class="e">✏️</span><h4>Practice Test</h4><p>{len(e['test']['mc'])+len(e['test']['tf'])+len(e['test']['fill'])} auto-graded questions: multiple choice, true/false, and fill-in-the-blank. Instant feedback.</p><span class="go">Take test →</span></a>
  <a class="res" href="#vocab" data-goto="vocab"><span class="e">🃏</span><h4>Flashcards</h4><p>{len(e['vocab'])} key terms as flip cards with a search box.</p><span class="go">Study terms →</span></a>
  <a class="res" href="https://www.virginiaso.org/div-a" target="_blank" rel="noopener"><span class="e">📘</span><h4>Official Rules</h4><p>The {MANUAL} is the final word. Check VASO for any clarifications.</p><span class="go">VASO site ↗</span></a>
</div>"""


def checklist_html(e):
    items = "".join(f'<button type="button" class="chk" role="checkbox" aria-checked="false" data-key="chk{i}"><span class="cbx" aria-hidden="true"></span><span>{md(c)}</span></button>' for i, c in enumerate(e["checklist"]))
    return f"""<div class="checklist" id="chk-list">{items}</div>
<div class="prog"><i id="chk-fill"></i></div><div class="prog-lbl"><span id="chk-lbl"></span><button class="btn" style="padding:4px 12px;font-size:.78rem" data-reset="#chk-list" type="button">Reset</button></div>"""


def score_table(rows, head=("Part", "How it's calculated", "Notes")):
    body = "".join(f"<tr><td>{md(a)}</td><td>{md(b)}</td><td>{md(c)}</td></tr>" for a, b, c in rows)
    return f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{"".join(f"<th>{h}</th>" for h in head)}</tr></thead><tbody>{body}</tbody></table></div>'


def notes_callout(e):
    if not e.get("rules_notes"):
        return ""
    return callout("note", "🔎 Note on the rules manual", e["rules_notes"])


def build_page(e):
    tabs = [("overview", "Overview"), ("materials", "Materials"), ("scoring", "Scoring"), ("study", "Study Guide"), ("vocab", "Vocabulary"),
            ("strategy", "Build Strategy"), ("tips", "Tips"), ("resources", "Slides & Test"), ("shopping", "Shopping List"), ("checklist", "Checklist")]
    stats = "".join(f'<div class="stat-box"><b>{esc(v)}</b><span>{esc(l)}</span></div>' for v, l in e["stats"])
    overview = (f'<div class="callout"><h4>📋 The challenge</h4><p>{md(e["challenge"])}</p></div><div class="stats-row">{stats}</div>'
                + eye_callout(e)
                + schedule_callout(e)
                + callout("red", "🚫 Key rules & restrictions", e["restrictions"])
                + callout("green", "📝 Written assessment topics", e["assessment"]))
    mats = "".join(f'<div class="mat"><span class="e" aria-hidden="true">{m[0]}</span><div><h4>{esc(m[1])}</h4><p>{md(m[2])}</p></div><span class="q">{esc(m[3])}</span></div>' for m in e["materials"])
    bring = callout("gold", "🎒 What your team must bring", e["bring"])
    if e["may_bring"]:
        bring += callout("green", "➕ Optional — you may bring", e["may_bring"])
    materials = f'<div class="callout"><h4>ℹ️ Provided at the event</h4><p>You build only with what the Event Supervisor provides (plus anything the rules say you bring).</p></div><div class="mat-list">{mats}</div>{bring}'
    scoring = (f'<div class="callout"><h4>📊 Formula</h4><p class="formula">{esc(e["formula"])}</p></div>'
               + score_table(e["score_rows"])
               + callout("gold", "★ Worked example (from the manual)", text=e["example"])
               + callout("green", "🤝 Tiebreakers (in order)", [f"{i+1}. {t}" for i, t in enumerate(e["tiebreakers"])])
               + notes_callout(e))
    steps = "".join(f'<div class="step"><div class="step-num">{i+1}</div><div><h4>{esc(s[0])}</h4><div class="time">{esc(s[1])}</div><p>{md(s[2])}</p>' + (f'<ul>{"".join(f"<li>{md(b)}</li>" for b in s[3])}</ul>' if s[3] else "") + '</div></div>' for i, s in enumerate(e["steps"]))
    strategy = f'<div class="callout"><h4>👥 Teamwork</h4><p>The written test happens at the same time as the build. Decide before the clock starts who builds and who starts the test — then trade ideas often.</p></div><div class="steps">{steps}</div>'
    tips = '<div class="tips">' + "".join(f'<div class="tip"><span class="e" aria-hidden="true">{t[0]}</span><h4>{esc(t[1])}</h4><p>{md(t[2])}</p></div>' for t in e["tips"]) + "</div>"
    eye_row = ("ANSI Z87+ impact safety glasses (kids' size)", "Must show Z87+ — vision center or sporting goods", "Safety", "~$12")
    shop_items = [eye_row] + e["shopping"]
    total = 0
    rows = []
    for i, (nm, nt, dept, pr) in enumerate(shop_items):
        m = re.search(r"\$(\d+)", pr)
        val = int(m.group(1)) if m else 0
        total += val
        rows.append(f'<tr data-price="{val}"><td style="width:36px"><span class="cbx" role="checkbox" tabindex="0" aria-checked="false" aria-label="{esc(nm)}" data-key="shop{i}"></span></td><td><span class="nm">{esc(nm)}</span><span class="nt">{esc(nt)}</span></td><td class="nt">{esc(dept)}</td><td class="pr">{esc(pr)}</td></tr>')
    shopping = (f'<div class="callout"><h4>🛒 For home practice</h4><p>All build materials are provided at the tournament. This list is for practicing at home — prices are rough estimates. Total if you buy everything: about <strong>${total}</strong>.</p></div>'
                + (eye_callout(e) if e["eye"] else "")
                + f'<div class="tbl-wrap"><table class="shop" id="shop-list"><thead><tr><th></th><th>Item</th><th>Where to look</th><th>Est.</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
                + '<div class="prog"><i id="shop-fill"></i></div><div class="prog-lbl"><span id="shop-lbl"></span><span id="shop-tot"></span></div>')
    body = "".join([
        panel("overview", "Event Overview", f"From the {MANUAL}", overview, True),
        panel("materials", "Materials", "Provided kit + what to bring", materials),
        panel("scoring", "Scoring", "Exact formula from the rules manual", scoring),
        panel("study", "Study Guide", "Everything the written test can cover", callout("green", "📝 Official test topics", e["assessment"]) + topics_html(e)),
        panel("vocab", "Vocabulary", "Flashcards + glossary", vocab_html(e)),
        panel("strategy", "Build Strategy", f"A plan for the {e['build_min']}-minute build", strategy),
        panel("tips", "Competition Tips", "What wins — and what to avoid", tips),
        panel("resources", "Slides & Practice Test", "Study materials for this event", resources_html(e)),
        panel("shopping", "Practice Shopping List", "For home practice — check items off as you buy them", shopping),
        panel("checklist", "Pre-Competition Checklist", "Saved on this device", checklist_html(e)),
    ])
    return event_shell(e, tabs, body)


def short_format(e):
    f = e["format"]
    if "Laser" in f: return "Test + laser"
    if "Lab" in f: return "Lab + report"
    if "Map" in f: return "Map test"
    if "stations" in f: return "Test / stations"
    return "Written test"


def written_page(e):
    tabs = [("overview", "Overview"), ("study", "Study Guide"), ("vocab", "Vocabulary"), ("skills", "Skills Practice"),
            ("tips", "Tips"), ("resources", "Slides & Test"), ("checklist", "Checklist")]
    bring = callout("gold", "🎒 Bring", e["bring"])
    if e["may_bring"]:
        bring += callout("green", "➕ You may bring", e["may_bring"])
    if e["not_bring"]:
        bring += callout("red", "🚫 You may NOT bring", e["not_bring"])
    extras = ""
    for title, kind, items in e.get("extra", []):
        if kind == "table":
            extras += f'<h3 class="h2" style="font-size:1.1rem;margin:24px 0 10px">{esc(title)}</h3>' + score_table([(a, b, "") for a, b in items], ("Source", "Facilities", ""))
        else:
            extras += callout("", title, items)
    if e.get("score_rows"):
        scoring = score_table(e["score_rows"]) + callout("gold", "★ Scoring", text=e["scoring"])
    else:
        scoring = callout("", "📊 Scoring", text=e["scoring"])
    scoring += callout("green", "🤝 Tiebreakers", [f"{i+1}. {t}" for i, t in enumerate(e["tiebreakers"])]) + notes_callout(e)
    stats = "".join(f'<div class="stat-box"><b>{esc(v)}</b><span>{esc(l)}</span></div>' for v, l in [
        (str(e["team"]), "Students per team"), (str(e["minutes"]), "Minutes"), (short_format(e), "Format"),
        ("3rd" if e["grade"] == "3rd" else "3–5", "Grade"), ("✓" if e["eye"] else "—", "Eye protection")])
    overview = (f'<div class="callout"><h4>📋 The competition</h4><p>{md(e["challenge"])}</p></div><div class="stats-row">{stats}</div>'
                + eye_callout(e) + schedule_callout(e) + bring + extras + scoring)
    skills = (callout("", "📖 Official topic list", e["manual_topics"])
              + callout("green", "🧩 Example tasks from the manual — practice each one", e["examples"]))
    tips = '<div class="tips">' + "".join(f'<div class="tip"><span class="e" aria-hidden="true">{t[0]}</span><h4>{esc(t[1])}</h4><p>{md(t[2])}</p></div>' for t in e["tips"]) + "</div>"
    body = "".join([
        panel("overview", "Event Overview", f"From the {MANUAL}", overview, True),
        panel("study", "Study Guide", "Core content — study every card", topics_html(e)),
        panel("vocab", "Vocabulary", "Flashcards + glossary", vocab_html(e)),
        panel("skills", "Skills Practice", "What the test asks you to do", skills),
        panel("tips", "Competition Tips", "How to score more points", tips),
        panel("resources", "Slides & Practice Test", "Study materials for this event", resources_html(e)),
        panel("checklist", "Pre-Competition Checklist", "Saved on this device", checklist_html(e)),
    ])
    return event_shell(e, tabs, body)


def event_shell(e, tabs, body):
    kind = "Build Event" if e["kind"] == "build" else "Written Event"
    badges = [f'<span class="badge acc">{kind}</span>']
    badges.append(f'<span class="badge acc">{"3rd Grade only" if e["grade"]=="3rd" else "Grades 3–5"}</span>')
    badges.append(f'<span class="badge">{e["minutes"]}-minute session</span>')
    badges.append(f'<span class="badge">{e["team"]} students per team</span>')
    if e["eye"]:
        badges.append(f'<span class="badge warn">{eye_label(e)}</span>')
    out = head(f"{e['name']} — {SITE_TITLE} {SEASON}", plain(e["card"]), "", e["accent"])
    out += nav("", e["slug"])
    out += f"""<main class="page narrow" id="main">
  <header class="ev-hero">
    <div class="crumbs"><a href="index.html">Home</a> / <a href="index.html#{'build' if e['kind']=='build' else 'written'}">{kind}s</a> / {esc(e['name'])}</div>
    <h1><span class="ico" aria-hidden="true">{e['icon']}</span><span class="t">{esc(e['name'])}</span></h1>
    <p>{esc(e['hero'])}</p>
    <div class="badges">{''.join(badges)}</div>
    <div class="quick"><a class="btn primary" href="{test_file(e)}">✏️ Practice test</a><a class="btn" href="{slides_file(e)}" target="_blank" rel="noopener">📚 Study slides</a><a class="btn" href="#vocab" data-goto="vocab">🃏 Flashcards</a></div>
  </header>
  {tabbar(tabs)}
  {body}
</main>
"""
    out += foot("")
    return out


# ───────────────────────── coaches & families guide ─────────────────────────

def coaches_page():
    out = head(f"Coaches & Families Guide — {SITE_TITLE} {SEASON}", "Key dates, time conflicts, tournament-day rules, awards, and appeals from the 2026–27 VASO Division A Handbook.", "", "#18C5D9")
    out += nav("", "coaches")
    secs = []
    for title, items in HB.GUIDE:
        secs.append(f'<div class="topic"><h4>{esc(title)}</h4><ul style="padding-left:18px;display:grid;gap:6px">' + "".join(f'<li style="font-size:.9rem;color:var(--text)">{md(i)}</li>' for i in items) + "</ul></div>")
    out += f"""<main class="page narrow" id="main">
  <header class="ev-hero">
    <div class="crumbs"><a href="index.html">Home</a> / Coaches & Families</div>
    <h1><span class="ico" aria-hidden="true">🧭</span><span class="t">Coaches & Families</span></h1>
    <p>The essentials from the 2026–27 VASO Division A Handbook: dates, time conflicts, tournament-day rules, awards, and appeals. The official handbook on the VASO website is the final word.</p>
    <div class="badges"><span class="badge acc">Handbook summary</span><span class="badge">Last checked: handbook updated Sept 5, 2026</span></div>
    {('<div class="quick"><a class="btn primary" href="https://docs.google.com/document/d/' + GFILES['coaches'][1] + '/view" target="_blank" rel="noopener">📄 Printable guide (Google Docs) ↗</a></div>') if 'coaches' in GFILES else ''}
  </header>
  <div class="topic-grid" style="grid-template-columns:1fr">{''.join(secs)}</div>
</main>
"""
    out += foot("")
    return out


# ───────────────────────── practice test ─────────────────────────

def shuffled_mc(e):
    out = []
    for q, correct, wrong in e["test"]["mc"]:
        opts = [correct] + list(wrong)
        rng = random.Random(e["slug"] + q)
        rng.shuffle(opts)
        out.append((q, opts, opts.index(correct)))
    return out


def test_page(e):
    t = e["test"]
    mc = shuffled_mc(e)
    total = len(mc) + len(t["tf"]) + len(t["fill"])
    n = 0
    parts = []
    parts.append(f'<div class="t-sec"><h2>Part 1 — Multiple Choice</h2><span class="pill">{len(mc)} pts</span></div>')
    for i, (q, opts, a) in enumerate(mc):
        n += 1
        o = "".join(f'<label class="opt"><input type="radio" name="mc{i}" value="{j}"><span class="dot"></span><span class="ltr">{"ABCD"[j]}</span><span>{esc(x)}</span></label>' for j, x in enumerate(opts))
        parts.append(f'<div class="qc" id="q-mc{i}"><div class="qn">Question {n}</div><div class="qt" id="qt-mc{i}">{esc(q)}</div><div class="opts" role="radiogroup" aria-labelledby="qt-mc{i}">{o}</div></div>')
    parts.append(f'<div class="t-sec"><h2>Part 2 — True or False</h2><span class="pill">{len(t["tf"])} pts</span></div>')
    for i, (s, a) in enumerate(t["tf"]):
        n += 1
        parts.append(f'<div class="qc" id="q-tf{i}"><div class="qn">Question {n}</div><div class="qt">{esc(s)}</div><div class="tf"><button type="button" class="tfb" data-q="{i}" data-v="true" aria-pressed="false">✅ True</button><button type="button" class="tfb" data-q="{i}" data-v="false" aria-pressed="false">❌ False</button></div></div>')
    parts.append(f'<div class="t-sec"><h2>Part 3 — Fill in the Blank</h2><span class="pill">{len(t["fill"])} pts</span></div>')
    for i, (s, acc) in enumerate(t["fill"]):
        n += 1
        before, after = s.split("____")
        parts.append(f'<div class="qc" id="q-f{i}"><div class="qn">Question {n}</div><div class="fill">{esc(before)}<input class="blank" id="f{i}" autocomplete="off" aria-label="Answer for question {n}" placeholder="________">{esc(after)}</div><div class="ans">Answer: {esc(acc[0])}</div></div>')
    key = {"mc": [a for _, _, a in mc], "tf": [a for _, a in t["tf"]], "fill": [[x.lower() for x in acc] for _, acc in t["fill"]]}
    out = head(f"{e['name']} Practice Test — {SITE_TITLE}", f"Auto-graded practice test for {e['name']} ({SEASON}).", "../", e["accent"])
    out += nav("../", e["slug"])
    out += f"""<main class="test-wrap" id="main">
  <div class="t-top"><a href="../{e['slug']}.html">← Back to {esc(e['name'])}</a><a href="../{slides_file(e)}" target="_blank" rel="noopener">📚 Study slides ↗</a></div>
  <div class="t-head">
    <span class="badge acc">{e['icon']} VA Division A · {'Build' if e['kind']=='build' else 'Written'} Event · Practice</span>
    <h1>{esc(e['name'])} Practice Test</h1>
    <div class="sub">{total} questions · 1 point each · Original practice questions based on the {MANUAL} — not an official VASO test.</div>
    <div class="t-bar"><i id="t-fill"></i></div><div class="t-meta"><span id="t-count">0 answered</span><span id="t-pct">0%</span></div>
  </div>
  <div class="t-name"><label for="sname">NAME</label><input id="sname" type="text" placeholder="Enter your name…" autocomplete="off"></div>
  <form id="test" onsubmit="return false">{''.join(parts)}</form>
  <div class="t-submit"><button class="btn primary" id="submit" type="button">Submit answers</button></div>
  <div id="score" role="status" aria-live="polite"><div class="big" id="s-big"></div><div class="pct" id="s-pct"></div><div class="msg" id="s-msg"></div>
    <div class="breakdown"><span id="s-mc"></span><span id="s-tf"></span><span id="s-fill"></span></div>
    <div class="cta" style="justify-content:center"><button class="btn primary" type="button" onclick="location.reload()">Try again</button><a class="btn" href="../{e['slug']}.html#study">Review the study guide</a><button class="btn" type="button" onclick="window.print()">Print results</button></div></div>
  <script type="application/json" id="answer-key">{json.dumps(key)}</script>
</main>
"""
    out += foot("../")
    return out


# ───────────────────────── write ─────────────────────────

def write(path, text):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def validate():
    slugs = set()
    for e in ALL:
        assert e["slug"] not in slugs, e["slug"]
        slugs.add(e["slug"])
        for q, c, w in e["test"]["mc"]:
            assert len(w) == 3 and c not in w, (e["slug"], q)
        for s, acc in e["test"]["fill"]:
            assert s.count("____") == 1, (e["slug"], s)
        assert len(e["test"]["tf"]) >= 6


def main():
    validate()
    write("index.html", landing())
    write("coaches.html", coaches_page())
    for e in ALL:
        write(f"{e['slug']}.html", build_page(e) if e["kind"] == "build" else written_page(e))
        write(test_file(e), test_page(e))
    print(f"Wrote index + {len(ALL)} event pages + {len(ALL)} tests")


if __name__ == "__main__":
    main()
