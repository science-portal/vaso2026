#!/usr/bin/env python3
"""Render 16:9 study-slide PDFs for every event with headless Chrome.

Usage: python3 _generator/slides.py [--fonts /path/to/fonts.css] [slug ...]
Needs: pip install playwright (and a Chrome/Chromium binary, set CHROME=/path if not /usr/bin/google-chrome)
"""
import asyncio, os, re, sys, html
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from build import ALL, SEASON, MANUAL, esc, md, eye_label, slides_file  # noqa: E402
import data_handbook as HB  # noqa: E402

FONT_CSS = ""
args = sys.argv[1:]
if "--fonts" in args:
    i = args.index("--fonts"); FONT_CSS = open(args[i + 1]).read(); del args[i:i + 2]
ONLY = set(args)

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
@page{size:1280px 720px;margin:0}
body{font-family:'Space Grotesk',sans-serif;background:#080D1A;color:#CBD8E8}
.s{width:1280px;height:720px;position:relative;overflow:hidden;page-break-after:always;background:#0B1122;display:flex;flex-direction:column;padding:46px 64px 52px}
.s::before{content:'';position:absolute;inset:0;background:radial-gradient(ellipse at 8% 0%,color-mix(in srgb,var(--acc) 16%,transparent),transparent 55%),radial-gradient(ellipse at 100% 100%,rgba(123,94,167,.12),transparent 50%);pointer-events:none}
.s>*{position:relative}
.hd{display:flex;align-items:center;gap:16px;margin-bottom:22px;padding-bottom:16px;border-bottom:2px solid color-mix(in srgb,var(--acc) 45%,transparent)}
.hd .ic{font-size:36px;width:58px;height:58px;border-radius:14px;background:color-mix(in srgb,var(--acc) 16%,transparent);display:flex;align-items:center;justify-content:center;flex-shrink:0}
.hd h2{font-family:'Exo 2',sans-serif;font-weight:800;font-size:38px;color:#fff;line-height:1.1}
.hd .tag{margin-left:auto;font-size:13px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--acc);border:1.5px solid color-mix(in srgb,var(--acc) 50%,transparent);padding:6px 14px;border-radius:999px;white-space:nowrap}
.body{flex:1;min-height:0;font-size:var(--fs,28px);line-height:1.42;overflow:hidden}
.ft{position:absolute;left:64px;right:64px;bottom:18px;display:flex;justify-content:space-between;font-size:12px;color:rgba(203,216,232,.4);letter-spacing:.05em}
b,strong{color:#fff}
.lead{font-size:1.05em;color:#E3ECF6;margin-bottom:.8em}
ul.l{list-style:none;display:grid;gap:.42em}
ul.l li{padding-left:1.25em;position:relative}
ul.l li::before{content:'';position:absolute;left:0;top:.55em;width:.5em;height:.5em;border-radius:50%;background:var(--acc)}
.g2{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.g3{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.box{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.09);border-radius:14px;padding:.75em .95em}
.box h4{font-size:.78em;letter-spacing:.1em;text-transform:uppercase;color:var(--acc);margin-bottom:.45em}
.box.gold{border-left:5px solid #F4C430}.box.gold h4{color:#F4C430}
.box.red{border-left:5px solid #E05C40}.box.red h4{color:#E05C40}
.box.green{border-left:5px solid #7BC67E}.box.green h4{color:#7BC67E}
.box.note{border-left:5px solid #B394E0}.box.note h4{color:#B394E0}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:.3em 0 .9em}
.st{background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);border-radius:12px;text-align:center;padding:.5em .3em}
.st b{display:block;font-family:'Exo 2',sans-serif;font-size:1.45em;color:var(--acc);line-height:1.15}
.st span{font-size:.62em;color:rgba(203,216,232,.65)}
.def{display:grid;gap:.5em}
.def div{background:rgba(255,255,255,.04);border-left:4px solid var(--acc);border-radius:0 10px 10px 0;padding:.42em .8em}
.def b{color:#fff}
.def span{color:#BFCDDC}
table{width:100%;border-collapse:collapse;font-size:.86em}
th{background:color-mix(in srgb,var(--acc) 20%,transparent);color:var(--acc);text-align:left;padding:.45em .7em;font-size:.78em;letter-spacing:.08em;text-transform:uppercase}
td{padding:.45em .7em;border-bottom:1px solid rgba(255,255,255,.08);vertical-align:top}
td:first-child{font-weight:700;color:#fff;width:27%}
.formula{font-family:'Exo 2',sans-serif;font-weight:800;font-size:1.2em;color:#fff;background:color-mix(in srgb,var(--acc) 14%,transparent);border:1.5px solid color-mix(in srgb,var(--acc) 45%,transparent);border-radius:12px;padding:.5em .9em;margin-bottom:.7em;text-align:center}
.mats{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.mat{display:flex;gap:.6em;align-items:center;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);border-radius:12px;padding:.45em .7em}
.mat .e{font-size:1.35em}
.mat b{display:block;font-size:.88em}
.mat span{font-size:.72em;color:#AFC0D2}
.mat .q{margin-left:auto;font-size:.7em;font-weight:700;color:var(--acc);white-space:nowrap;padding-left:.5em}
.steps{display:grid;gap:.55em}
.step{display:flex;gap:.8em;align-items:flex-start}
.step .n{width:1.7em;height:1.7em;border-radius:50%;background:var(--acc);color:#04121A;font-family:'Exo 2',sans-serif;font-weight:800;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.step .tm{font-size:.72em;color:var(--acc);font-weight:700;margin-left:.4em}
.step p{font-size:.86em;color:#BFCDDC}
.tip{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);border-top:4px solid var(--acc);border-radius:12px;padding:.6em .8em}
.tip .e{font-size:1.4em}
.tip b{display:block;margin:.15em 0 .2em}
.tip p{font-size:.82em;color:#BFCDDC}
.vg{display:grid;grid-template-columns:1fr 1fr;gap:10px 18px}
.vg div{border-bottom:1px solid rgba(255,255,255,.08);padding:.28em 0}
.vg b{color:var(--acc)}
.chk{display:grid;grid-template-columns:1fr 1fr;gap:.5em 1.2em}
.chk div{display:flex;gap:.6em;align-items:flex-start}
.chk div::before{content:'';width:1em;height:1em;border:2px solid var(--acc);border-radius:4px;flex-shrink:0;margin-top:.2em}
/* title slide */
.title{justify-content:center;align-items:flex-start;padding:70px 90px}
.title .eb{font-size:16px;font-weight:700;letter-spacing:.22em;text-transform:uppercase;color:var(--acc);margin-bottom:18px}
.title .big{display:flex;align-items:center;gap:26px;margin-bottom:18px}
.title .big .ic{font-size:76px;width:120px;height:120px;border-radius:28px;background:color-mix(in srgb,var(--acc) 16%,transparent);border:2px solid color-mix(in srgb,var(--acc) 45%,transparent);display:flex;align-items:center;justify-content:center}
.title h1{font-family:'Exo 2',sans-serif;font-weight:800;font-size:78px;line-height:1.02;color:#fff;max-width:900px}
.title .sub{font-size:26px;color:#BFCDDC;margin-bottom:28px;max-width:960px}
.badges{display:flex;gap:10px;flex-wrap:wrap}
.badges span{font-size:15px;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:7px 16px;border-radius:999px;border:1.5px solid rgba(255,255,255,.18);color:#D6E2EE}
.badges span.a{border-color:color-mix(in srgb,var(--acc) 55%,transparent);color:var(--acc)}
.end{justify-content:center;align-items:center;text-align:center}
.end h2{font-family:'Exo 2',sans-serif;font-size:56px;color:#fff;margin-bottom:12px}
.end p{font-size:22px;color:#BFCDDC;max-width:900px;margin:0 auto 8px}
.end .url{margin-top:22px;font-size:20px;color:var(--acc);font-weight:700}
"""


def S(e, title, tag, body, n, total_holder):
    total_holder.append(1)
    return f'<section class="s"><div class="hd"><span class="ic">{e["icon"]}</span><h2>{esc(title)}</h2><span class="tag">{esc(tag)}</span></div><div class="body">{body}</div><div class="ft"><span>{esc(e["name"]).upper()} · VA DIVISION A · {SEASON}</span><span>{{PAGE}}</span></div></section>'


def ul(items):
    return '<ul class="l">' + "".join(f"<li>{md(i)}</li>" for i in items) + "</ul>"


def box(kind, title, inner):
    return f'<div class="box {kind}"><h4>{title}</h4>{inner}</div>'


def deck(e):
    acc = e["accent"]
    t = []
    slides = []
    kind = "Build Event" if e["kind"] == "build" else "Written Event"
    badges = [f'<span class="a">{kind}</span>', f'<span class="a">{"3rd Grade" if e["grade"]=="3rd" else "Grades 3–5"}</span>',
              f'<span>{e["team"]} students</span>', f'<span>{e["minutes"]} minutes</span>']
    if e["eye"]:
        badges.append(f'<span>{eye_label(e)}</span>')
    slides.append(f'<section class="s title"><div class="eb">VA Division A · Study Slides · {SEASON}</div><div class="big"><span class="ic">{e["icon"]}</span><h1>{esc(e["name"])}</h1></div><p class="sub">{esc(e["hero"])}</p><div class="badges">{"".join(badges)}</div><div class="ft"><span>Unofficial study aid based on the {MANUAL}</span><span>{{PAGE}}</span></div></section>')

    if e["kind"] == "build":
        stats = "".join(f'<div class="st"><b>{esc(v)}</b><span>{esc(l)}</span></div>' for v, l in e["stats"][:6])
        slides.append(S(e, "The Challenge", "Overview", f'<p class="lead">{md(e["challenge"])}</p><div class="stats">{stats}</div>', 0, t))
        bring = ul(e["bring"]) + (("<div style='height:.4em'></div>" + box("green", "May bring", ul(e["may_bring"]))) if e["may_bring"] else "")
        slides.append(S(e, "Rules & Restrictions", "Rules", f'<div class="g2">{box("red", "Key rules", ul(e["restrictions"]))}<div style="display:grid;gap:14px;align-content:start">{box("gold", "Your team must bring", bring)}</div></div>', 0, t))
        mats = "".join(f'<div class="mat"><span class="e">{m[0]}</span><div><b>{esc(m[1])}</b><span>{md(m[2])}</span></div><span class="q">{esc(m[3])}</span></div>' for m in e["materials"])
        slides.append(S(e, "Materials Kit", "Provided", f'<div class="mats">{mats}</div>', 0, t))
        rows = "".join(f"<tr><td>{md(a)}</td><td>{md(b)}</td><td>{md(c)}</td></tr>" for a, b, c in e["score_rows"])
        slides.append(S(e, "Scoring", "Scoring", f'<div class="formula">{esc(e["formula"])}</div><table><tr><th>Part</th><th>Calculation</th><th>Notes</th></tr>{rows}</table>', 0, t))
        extra = box("green", "Tiebreakers", ul([f"{i+1}. {x}" for i, x in enumerate(e["tiebreakers"])]))
        if e["rules_notes"]:
            extra += "<div style='height:14px'></div>" + box("note", "Note on the manual", ul(e["rules_notes"]))
        slides.append(S(e, "Worked Example & Tiebreakers", "Scoring", f'<div class="g2">{box("gold", "Worked example (from the manual)", "<p>" + md(e["example"]) + "</p>")}<div>{extra}</div></div>', 0, t))
        slides.append(S(e, "Written Test Topics", "Study", f'<p class="lead">The written assessment happens <b>during the build</b>. It can cover:</p>{ul(e["assessment"])}', 0, t))
    else:
        bring = ul(e["bring"])
        if e["may_bring"]:
            bring += "<div style='height:.5em'></div><h4 style='color:#7BC67E;font-size:.78em;letter-spacing:.1em;text-transform:uppercase'>May bring</h4>" + ul(e["may_bring"])
        if e["not_bring"]:
            bring += "<div style='height:.5em'></div><h4 style='color:#E05C40;font-size:.78em;letter-spacing:.1em;text-transform:uppercase'>May NOT bring</h4>" + ul(e["not_bring"])
        slides.append(S(e, "The Competition", "Overview", f'<p class="lead">{md(e["challenge"])}</p><div class="g2">{box("gold", "Bring", bring)}{box("", "Format & scoring", "<p>" + esc(e["format"]) + " · " + str(e["minutes"]) + " minutes · " + str(e["team"]) + " students per team.</p><p style=\'margin-top:.5em\'>" + md(e["scoring"]) + "</p>")}</div>', 0, t))
        slides.append(S(e, "Official Topics", "Topics", ul(e["manual_topics"]), 0, t))
        for title, kindx, items in e.get("extra", []):
            if kindx == "table":
                rows = "".join(f"<tr><td>{md(a)}</td><td>{md(b)}</td></tr>" for a, b in items)
                slides.append(S(e, re.sub(r"^\S+\s", "", title), "Key facts", f"<table>{rows}</table>", 0, t))
            else:
                slides.append(S(e, re.sub(r"^\S+\s", "", title), "Key facts", ul(items), 0, t))
        if e.get("score_rows"):
            rows = "".join(f"<tr><td>{md(a)}</td><td>{md(b)}</td><td>{md(c)}</td></tr>" for a, b, c in e["score_rows"])
            notes = box("note", "Note on the manual", ul(e["rules_notes"])) if e["rules_notes"] else ""
            slides.append(S(e, "Scoring", "Scoring", f'<table><tr><th>Part</th><th>Calculation</th><th>Notes</th></tr>{rows}</table><div style="height:14px"></div>{notes}', 0, t))

    sched = []
    if e["kind"] == "build":
        sched.append(HB.BUILD_SLOT_NOTE)
    elif e["slug"] in HB.SLUG_CONFLICT:
        sched.append(f"**{e['name']}** runs at the **same time as {HB.SLUG_CONFLICT[e['slug']]}** — pick one.")
    if e["grade"] == "3rd":
        sched.append(HB.THIRD_GRADE_NOTE)
    sched.append("Check in 5–10 minutes early. Once the door closes, late students can't enter.")
    eye = {"impact": ["Bring **ANSI Z87+ impact-rated safety glasses** — worn the whole time. Regular eyeglasses don't count.", "No eye protection = no-show score."],
           "splash": ["Bring **indirect-vent splash goggles marked Z87+** — they meet both the impact and splash rules.", "The event text says Z87+ glasses; its picture and the Materials Overview say indirect-vent goggles — Z87+ goggles cover both."],
           None: ["No safety equipment is required for this event."]}[e["eye"]]
    slides.append(S(e, "Schedule & Safety", "Tournament day", f'<div class="g2">{box("note", "Scheduling (Division A Handbook)", ul(sched))}{box("gold", "Eye protection", ul(eye))}</div>', 0, t))

    for title, rows in e["topics"]:
        icon, _, name = title.partition(" ")
        d = "".join(f"<div><b>{esc(a)}</b> — <span>{md(b)}</span></div>" for a, b in rows)
        slides.append(S(e, name, f"Study {icon}", f'<div class="def">{d}</div>', 0, t))

    v = e["vocab"]
    for i in range(0, len(v), 12):
        chunk = v[i:i + 12]
        g = "".join(f"<div><b>{esc(a)}</b> — {esc(b)}</div>" for a, b in chunk)
        slides.append(S(e, "Key Vocabulary" + (f" ({i//12+1})" if len(v) > 12 else ""), "Vocab", f'<div class="vg">{g}</div>', 0, t))

    if e["kind"] == "build":
        st = "".join(f'<div class="step"><span class="n">{i+1}</span><div><b>{esc(s[0])}</b><span class="tm">{esc(s[1])}</span><p>{md(s[2])}</p></div></div>' for i, s in enumerate(e["steps"]))
        slides.append(S(e, "Build Strategy", "Plan", f'<div class="steps">{st}</div>', 0, t))
    else:
        slides.append(S(e, "Skills to Practice", "Practice", ul(e["examples"]), 0, t))

    tips = "".join(f'<div class="tip"><span class="e">{x[0]}</span><b>{esc(x[1])}</b><p>{md(x[2])}</p></div>' for x in e["tips"])
    slides.append(S(e, "Competition Tips", "Tips", f'<div class="g3">{tips}</div>', 0, t))
    chk = "".join(f"<div><span>{md(c)}</span></div>" for c in e["checklist"])
    slides.append(S(e, "Pre-Competition Checklist", "Checklist", f'<div class="chk">{chk}</div>', 0, t))
    slides.append(f'<section class="s end"><div><h2>{e["icon"]} Ready to practice?</h2><p>Take the auto-graded practice test and flip through the flashcards on the event page.</p><p>Remember: the official {MANUAL} is the final word.</p><div class="url">science-portal.github.io/vaso2027/{e["slug"]}.html</div></div><div class="ft"><span>{esc(e["name"]).upper()} · VA DIVISION A · {SEASON}</span><span>{{PAGE}}</span></div></section>')

    n = len(slides)
    slides = [s.replace("{PAGE}", f"{i+1} / {n}") for i, s in enumerate(slides)]
    fit = """<script>
window.fitAll=function(){document.querySelectorAll('.body').forEach(function(b){var fs=28;b.style.setProperty('--fs',fs+'px');
while((b.scrollHeight>b.clientHeight+1||b.scrollWidth>b.clientWidth+1)&&fs>12){fs-=0.5;b.style.setProperty('--fs',fs+'px');}
if(fs<22){/* grow back a bit is not needed */}
b.dataset.fs=fs;});};
</script>"""
    return f'<!DOCTYPE html><html style="--acc:{acc}"><head><meta charset="utf-8"><title>{esc(e["name"])} — Study Slides</title><style>{FONT_CSS}{CSS}</style></head><body>{"".join(slides)}{fit}</body></html>'


async def render(events):
    from playwright.async_api import async_playwright
    os.makedirs(os.path.join(ROOT, "slides"), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get("CHROME", "/usr/bin/google-chrome"), args=["--no-sandbox"])
        pg = await b.new_page(viewport={"width": 1280, "height": 720})
        for e in events:
            tmp = f"/tmp/slides_{e['slug']}.html"
            open(tmp, "w", encoding="utf-8").write(deck(e))
            await pg.goto("file://" + tmp)
            await pg.evaluate("document.fonts.ready.then(()=>fitAll())")
            await pg.wait_for_timeout(150)
            small = await pg.evaluate("Array.from(document.querySelectorAll('.body')).map(b=>+b.dataset.fs).filter(x=>x<15)")
            out = os.path.join(ROOT, slides_file(e))
            await pg.pdf(path=out, width="1280px", height="720px", print_background=True, prefer_css_page_size=True)
            print(f"{e['slug']:12s} -> {slides_file(e)}" + (f"  (small text on {len(small)} slide(s): {small})" if small else ""))
        await b.close()


if __name__ == "__main__":
    evs = [e for e in ALL if not ONLY or e["slug"] in ONLY]
    asyncio.run(render(evs))
