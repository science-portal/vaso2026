# VA Division A Science Olympiad — Student Portal

A student study portal for **Virginia Science Olympiad Division A** (grades 3–5). The home page always shows the **current season (2026–2027)**. Past seasons are archived in year folders, and you can switch between them with the **2026 / 2027** toggle in the menu bar.

**Live site:** https://science-portal.github.io/vaso2027/

All event content follows the official **2026–2027 VA Division A Rules Manual**. The study guides, slides, and practice tests are unofficial study aids written for practice. They are not VASO tests.

---

## 2026–2027 Events

### Build Events (10) · coach scheduled · 45 min · ANSI Z87+ glasses

| Event | Page | Grade |
|---|---|---|
| 🎈 Balloon Racer | `balloon.html` | 3rd |
| 🌉 Truss Bridge | `truss.html` | 3rd |
| 🚀 Astronaut Lander | `lander.html` | 3–5 |
| 🪢 Bungee Drop | `bungee.html` | 3–5 |
| 🛩️ Glider | `glider.html` | 3–5 |
| 🛸 Hovercraft | `hovercraft.html` | 3–5 |
| 💧 Hydraulics | `hydraulics.html` | 3–5 |
| 🚁 Rubber Band Helicopter | `helicopter.html` | 3–5 |
| ⛵ Sail Car | `sailcar.html` | 3–5 |
| 🗼 Tower Building | `tower.html` | 3–5 |

### Written Events (10) · scheduled · 30 min

| Event | Page | Grade |
|---|---|---|
| 🌳 Biomes | `biomes.html` | 3rd |
| 🫀 Human Body | `humanbody.html` | 3rd |
| 🍎 Anatomy — Digestive System | `anatomy.html` | 3–5 |
| ⭐ Astronomy — Stellar Evolution | `astronomy.html` | 3–5 |
| ⚡ Energy | `energy.html` | 3–5 |
| 🧬 Genetics | `genetics.html` | 3–5 |
| 🔦 Optics (incl. Laser Shoot) | `optics.html` | 3–5 |
| ⚗️ Periodic Table | `periodic.html` | 3–5 |
| 🗺️ Road Scholar | `roadscholar.html` | 3–5 |
| 🔍 Super Sleuths (indirect-vent goggles) | `sleuths.html` | 3–5 |

*Picture This* (3rd grade) and *Codebusters* are listed on the home page as **coming soon**.

### Tournaments

| Date | Location |
|---|---|
| March 6, 2027 | C.G. Woodson High School |
| April 3, 2027 | Lake Braddock Secondary School |

---

## What each event page has

- **Build events:** Overview · Materials · Scoring (formula, worked example, tiebreakers) · Study Guide · Vocabulary flashcards · Build Strategy · Tips · Slides & Test · Practice Shopping List · Checklist
- **Written events:** Overview · Study Guide · Vocabulary flashcards · Skills Practice · Tips · Slides & Test · Checklist
- **Practice tests** (`tests/`): 25 auto-graded questions per event (multiple choice, true/false, fill-in), with progress tracking, a score breakdown, and printing
- **Study slides** (`slides/`): 16:9 PDF deck per event (about 15–18 slides)
- Light/dark mode, plus checklists and shopping lists that save on the device
- Works on phones, keyboard friendly, and prints cleanly

Where the rules manual has inconsistencies (Astronaut Lander and Sail Car maximum points, the Hydraulics height definition, the Rubber Band Helicopter time formula, Optics Competition Accuracy), the event page shows a **"Note on the rules manual"** box. Confirm these with your Event Supervisor.

---

## File structure

```
/
├── index.html              # 2026–27 home page (landing page)
├── <event>.html            # 20 event pages
├── tests/<Event>_Test.html # 20 practice tests
├── slides/<Event>_StudySlides.pdf
├── assets/site.css         # shared styles (dark + light theme)
├── assets/site.js          # nav, tabs, flashcards, checklists, test grading
├── _generator/             # Python source that builds the 2026–27 pages (ignored by GitHub Pages)
│   ├── data_*.py           # all event content, rules, and test questions
│   ├── build.py            # writes index, event pages, tests
│   └── slides.py           # renders slide PDFs with headless Chrome
└── 2026/                   # archived 2025–2026 season (original site, unchanged except for the year switch)
```

### Editing content

Edit the event data in `_generator/data_*.py`, then rebuild:

```bash
python3 _generator/build.py        # pages + tests
python3 _generator/slides.py       # slide PDFs (needs: pip install playwright + Chrome)
```

### Starting a new season

1. Move the current root pages, `tests/`, and `slides/` into a new year folder, for example `2027/`.
2. Point that folder's `assets/` links at `../assets/` (or copy `assets/` into it).
3. Add the new year to the `yr-switch` in `_generator/build.py`, update the data files, and rebuild.

---

## Google Site version (vaso.projects@gmail.com)

**Live Google Site:** https://sites.google.com/view/vaso2027

A native Google Sites copy of the 2026–27 portal lives in the **vaso.projects@gmail.com** account:

- **Site:** "VA Division A Science Olympiad" in Google Sites, with a Home page, a Build Events section (10 pages), and a Written Events section (10 pages). Published at https://sites.google.com/view/vaso2027 (viewable by anyone).
- **Practice tests:** 20 auto-graded **Google Forms quizzes** (25 questions each, instant score). Fill-in-the-blank questions become multiple choice so Forms can grade them.
- **Study slides:** the 20 PDFs are in the Drive folder *VA Division A Science Olympiad 2026-27 / Study Slides*, viewable by anyone with the link.
- **How it was built:** `_generator/google_sites.py` exports each page as paste-ready HTML, and `_generator/google_sites/Code.gs` (an Apps Script) creates the Forms and the Drive files. Run `buildAll()` again after changing questions; quizzes that are already complete are skipped.

Don't share the Drive folder itself. Anyone with view access to a Forms file can see its answer key.

## Deploying on GitHub Pages

Settings → Pages → branch `main`, folder `/ (root)`. The site goes live at `https://science-portal.github.io/vaso2027/`.

## Links

- [VASO Division A](https://www.virginiaso.org/div-a)
- [Science Olympiad national](https://www.soinc.org)

### Google Slides & Google Docs

`_generator/decks.js` (PowerPoint decks) and `_generator/guides.js` (Word study guides) build the editable files in
`_generator/google_sites/office/` from `python3 _generator/export_json.py /tmp/events.json`. The Apps Script function
`buildGoogleFiles()` in `Code.gs` converts them to Google Slides and Google Docs in the Drive folder
(`Study Slides` / `Study Guides`), shares them view-only, and moves the Google Site and script into the same folder.
Their IDs are kept in `_generator/google_sites/gfiles.txt`, which both the website and the Google Site fragments read.
