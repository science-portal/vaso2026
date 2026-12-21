# From the 2026-27 VASO Division A Handbook (last updated September 5, 2026).

# Written events held at the same time — a student may do one OR the other, not both.
CONFLICT_PAIRS = [
    ("Super Sleuths", "Periodic Table"),
    ("Road Scholar", "Picture This (3rd grade only)"),
    ("Astronomy — Stellar Evolution", "Energy"),
    ("Optics", "Codebusters"),
    ("Genetics", "Biomes (3rd grade only)"),
    ("Anatomy — Digestive System", "Human Body (3rd grade only)"),
]
SLUG_CONFLICT = {
    "sleuths": "Periodic Table", "periodic": "Super Sleuths",
    "roadscholar": "Picture This (3rd grade only)",
    "astronomy": "Energy", "energy": "Astronomy — Stellar Evolution",
    "optics": "Codebusters",
    "genetics": "Biomes (3rd grade only)", "biomes": "Genetics",
    "anatomy": "Human Body (3rd grade only)", "humanbody": "Anatomy — Digestive System",
}

BUILD_SLOT_NOTE = ("Build events take a one-hour slot on the tournament schedule, so a build event overlaps two 30-minute "
                   "written sessions. Coaches book build times in the VASO Div A Coach Portal around each student's written events. "
                   "Finishing early does not let a student join an event already under way in that block.")
THIRD_GRADE_NOTE = ("3rd-grade-only events are for 3rd graders only. 4th and 5th graders may not compete in them, "
                    "even when partnered with a 3rd grader.")

# Guide sections: (title, [paragraph or list items]) — list items may use **bold**.
GUIDE = [
    ("📅 Key Dates (2026–27)", [
        "**Early September** — event rules released on the VASO website; mid-September coach introductory meetings (Zoom).",
        "**Wednesday, September 23, 2026** — registration opens.",
        "**October 14 – December 11** — coaches submit the events their school can run (event supervisor choices) in the Coach Portal.",
        "**October & November** — coach office hours.",
        "**Friday, December 11, 2026** — registration closes; all payments due; no refunds or team-number changes after this date.",
        "**By January 8, 2027** — VASO tells schools which events they will run.",
        "**January 29, 2027** — volunteer sign-up closes. Build-event time slots can't be booked until volunteer shifts are filled.",
        "**February** — event supervisor training. Roughly one week before the tournament — final coach meeting.",
        "**Saturday, March 6, 2027** — C.G. Woodson High School tournament.",
        "**Saturday, April 3, 2027** — Lake Braddock Secondary School tournament. (One timeline line in the handbook says \"Apr. 6\"; the cover and rules manual say April 3, which is the Saturday.)",
    ]),
    ("👥 Who Can Compete & Teams", [
        "Students in **grades 3–5** registered by their parent and base school. **5th graders** may compete in Division A **or** Division B, not both in the same year.",
        "A team is **up to 15 students** from the same school and attendance zone. A school may field **up to 3 teams**; students on one team roster may not partner with another team.",
        "Most events take **2 students per team number**; Picture This and Codebusters take **3**.",
        "Students from different schools in the same after-school program may not form a team. Homeschool teams: students from two side-by-side Virginia counties.",
        THIRD_GRADE_NOTE + " 3rd graders may enter any other event but get no special consideration for age.",
    ]),
    ("⏰ Written-Event Time Conflicts", [
        "These pairs run **at the same time**, so a student picks one or the other:",
        *[f"**{a}** ⟷ **{b}**" for a, b in CONFLICT_PAIRS],
        "Written tests are 30 minutes at fixed times for your track. All teams from the same school take a written event at the same time.",
        BUILD_SLOT_NOTE,
        "Example block 9:15–10:30: a student can do **up to two written events** (e.g., Super Sleuths then Road Scholar) **or one build event** — not both.",
    ]),
    ("🏁 Tournament Day", [
        "Head coach and all volunteers check in **together** to collect the team packet and wristbands — no packet until every volunteer is checked in.",
        "Students check in **5–10 minutes before** each event. Once the door closes and the event starts, late students are not admitted, and students may not leave and re-enter.",
        "Bring required safety gear: no proper eyewear = no competing. Write your **team number** on all tests and devices.",
        "Coaches must be reachable by phone all day (answer unknown numbers — it may be the Scoreroom).",
        "Parents who aren't volunteering stay in team areas; they may not enter event areas or coach from the sidelines.",
        "Division A does not release past tests, answer keys, or the resources event writers used.",
    ]),
    ("🏅 Awards & Scoring", [
        "Medals go to the **top 10** in each event. There are **no team trophies** — event results aren't combined into a team score.",
        "The awards ceremony starts with a **Parade of Teams** (bring a school banner!) about 30 minutes before awards; scoring may delay the start.",
        "A coach or designated adult must attend the ceremony to collect all of the school's medals — VASO does not mail medals.",
    ]),
    ("⚖️ Appeals", [
        "First, students respectfully raise the concern with the Event Supervisor — most issues are fixed on the spot.",
        "Formal appeals: only on the **build portion** of events (written test content can't be appealed), **written by the student** on the appeal form, filed in the Scoreroom with the **head coach** within **30 minutes** after the event ends.",
        "Appeals must show the rules or VASO policies weren't followed, or that your team's conditions were different from other teams'. None accepted after the tournament ends.",
    ]),
    ("🤝 Conduct & Penalties", [
        "Follow the rules and the **spirit of the problem** — don't interpret rules for an unfair advantage.",
        "Penalties can apply for student misconduct, competing without wristbands, day-of changes caused by coach mistakes, adults asking supervisors to let extra students compete, or parents in event areas.",
        "Division A does not allow pre-built devices — students build everything at the event with provided materials.",
        "Read the VASO Parent Participation Policy and Cheating and Misconduct Policy on the VASO Policy page.",
    ]),
    ("📝 Coach Checklist", [
        "☐ School permission to recruit; share the Rules Manual and survey student interest.",
        "☐ Coach Google form → Coach Portal account → two school forms signed by the principal → registration@virginiaso.org.",
        "☐ Enter number of teams, generate and pay the invoice by **Dec 11**.",
        "☐ Enter tournament date/time preferences; submit event-supervisor choices (Oct 14 – Dec 11).",
        "☐ Recruit **2 volunteers per team**; volunteers sign up by **Jan 29** and attend training. Parents may not supervise their own child's event.",
        "☐ Parents sign the student permission form; assign students to teams, then to events in the Portal.",
        "☐ Book build-event times in the Portal around written-event conflicts; finalize the roster.",
        "☐ Collect required materials and safety eyewear before tournament day.",
    ]),
    ("📚 Practice Tips (from the Handbook)", [
        "**Rules first** — tests are written from the official rules. Know what you may and may not bring.",
        "Make a **study schedule**; take notes, use outlines, mind maps, and flashcards. Write your own practice questions.",
        "**Study with your partner** — quiz each other, split topics, then teach each other.",
        "Practice **under time limits** like the real 30-minute test.",
        "Build events: learn the principles and practice building with different materials — the event materials may differ from your practice ones. Students make the final design choices.",
        "Coaches suggest starting team prep by **December 1**, with weekly sessions of about an hour.",
    ]),
]
