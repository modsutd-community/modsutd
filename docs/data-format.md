# Data format

The catalogue is `/data/mods/*.json` and `/data/venues/*.json`. One file per record; filenames replace `.` with `_` (e.g. `10.013` → `10_013.json`).

The TypeScript types in [`frontend/src/types/index.ts`](../frontend/src/types/index.ts) are the contract. If you change a field, change the type, the scraper, and any existing JSON.

## Mod

386 records, one per mod.

```json
{
  "code": "10.013",
  "name": "Modelling and Analysis",
  "description": "Single-variable calculus, differentiation, integration…",
  "credits": 12,
  "department": "Science, Mathematics and Technology",
  "pillar": "SMT",
  "term": "1",
  "prerequisites": [],
  "corequisites": [],
  "schedules": [
    {
      "type": "Lecture",
      "day": "Monday",
      "startTime": "09:00",
      "endTime": "11:00",
      "location": "2.101",
      "instructors": ["Prof. Wong Ee Hou"],
      "source": "subject-enrolment"
    }
  ],
  "grading": {
    "components": [
      { "name": "Quizzes", "percentage": 20, "description": "Weekly progressive quizzes" }
    ],
    "passingGrade": "D"
  },
  "workload": { "lecture": 6, "tutorial": 0, "project": 0, "preparation": 6, "total": 12, "source": "official" },
  "tags": ["Term 1", "Freshmore Core", "SMT"]
}
```

### Field notes

- `code` - `XX.YYY` (two digits, dot, three), with an optional trailing letter: SUTD splits a mod into `03.007A` and `03.007B` rather than issuing a second number. The letter is part of the code and never trimmed - a suffixed code is its OWN mod, never folded into the base one. The pattern is `\d{2}\.\d{3}[A-Za-z]?`, spelled that way in the app (`CANONICAL_MOD`), in each `api/` relay and in `tools/fold_slots.py`; `modCode.test.ts` fails if those copies drift. One entry does not fit it, `02.XFER`, a HASS transfer placeholder that is not a schedulable class.
- `pillar` - `SMT | EPD | ESD | CSD | DAI | ASD | HASS`. There is no "Freshmore" pillar - freshmore subjects belong to SMT (or HASS). A mod can span extra pillars via its official tags (e.g. 03.007A carries ASD + EPD + SMT); `pillar` is the primary.
- `term` - `1` … `10`. Singular. We don't model multiple offerings per year - pick the canonical one. A page that publishes no `Term N` tag gets **8** if it is an elective and **1** if it is tagged `Freshmore Core`: those are the only two shapes the listing produces, and calling both of them term 1 made the freshmore term the dumping ground for the whole elective catalogue. `term_from_tags` in `tools/scraper/gather_mods.py` decides, and `--self-check` pins it. One mod overrides it: 99.504's page names term 6 and publishes no tag at all, so its term is pinned in `UNDERGRADUATE_WHITELIST` beside its pillar. Two more are pinned in `GRADUATE_PAGE`, which holds the mods whose own page calls them a master's mod, with the words that say it: 02.522 and 02.563 are filed under 8, where every other graduate mod in the catalogue sits. Their `Term 2` and `Term 3` tags stay on the record, because those are that programme's terms and the page publishes them. A code alone never decides this: the nine other `02.5` mods name no audience on their pages and keep the term they publish.
  The same rule runs on every refresh, not only when a record is created: `page_term` in `gather_mods.py` is the one function, and an existing record's `term` is rewritten to what it answers whenever the page names a term. Against several `Term N` tags, a record already at one of them keeps it, since that is the canonical pick above and the page agrees with it; only a term the page no longer lists moves, to the first tag. A page that names none leaves the record's `term` as it is, because most electives have never published one and sit at a term a person chose. A page that DROPS its tag is different: the page is saying the mod no longer runs in that term, so on that run the record is filed as untermed by the rule above (8, or 1 for a `Freshmore Core`), like a new record, and the refresh pull request lists the move. In the app that reads as T8, the same as a mod that really runs in term 8, and that is accepted. So is a `GRADUATE_PAGE` mod whose page loses the words its pin was read off: it is reported, never refiled under its programme's Term tag. A student's plan is not moved by this: a placed mod keeps the level stored when it was placed, and only a new placement reads the new term.
- `sourceUrl` - the sutd.edu.sg page the record was read from, with a trailing slash. Written by `gather_mods.py` on a new record and refreshed on every run, so a renamed slug shows up as a changed URL rather than a dead link. Absent wherever the walk finds no page for the record: the 99.999 placeholders, `02.XFER`, retired mods, and mods the sitemap no longer lists. A refresh never fills those, so a missing `sourceUrl` is not a backlog the next run clears.
- `prerequisites` - flat list of mod codes. Use this for the simple "all of the above" case (covers ~95% of SUTD mods).
- `tags` - the official listing's own tags ("Term 5", "AI Track", "Freshmore Core"). Specialisation-track matching runs off them, so copy them verbatim rather than tidying them.
- `prereqTree` - optional, and optional fields are **omitted, never `null`**. Use it only when the prereq logic actually needs AND/OR/N-of, or when a leaf needs more than a code:
  a leaf may be an object `{name, code?, cohort?}`. `name` alone is a mod SUTD has
  announced but not numbered - it renders on the mod page and cannot block a plan,
  because there is nothing to place. `cohort` scopes a leaf to matriculation years
  (`ay2026` / `ay2025` / `ay2024`), which is how 50.057 asks AY2024 students for
  10.014, AY2025 for 10.025, and AY2026 for a mod with no code yet.

```json
"prereqTree": {
  "and": [
    "10.013",
    { "or": ["10.014", "10.020"] }
  ]
}
```

Special leaves:
- `"10.013:B"` - minimum grade B for this prereq
- `"10.%"`     - wildcard, any mod whose code starts with `10.`

The recursive renderer handles arbitrary nesting. Keep it shallow - three levels max - or no one will read it.

- `workload` - OFFICIAL only: it exists solely when the mod page publishes a `Workload: a-b-c` line (lecture/cohort - lab/design - independent study, h/wk), which the gatherer maps into the fields and marks `source: "official"`. Never invent or estimate one; a mod without a published workload simply has no `workload` key.
- `noBatchChat` - no batch Telegram chat is offered for this mod. A chat is for a mod a student CHOOSES, where the people in it have nothing else in common; a capstone splits into project teams, and a pillar's core is taken by everybody who already shares a cohort chat. `noBatchChatReason` names what set it, and every value is written by `tools/scraper/gather_cores.py`, which removes only flags carrying a reason it wrote itself. `"pillar core"` comes from each pillar's published core listing, and that half never removes more than two flags in one run, so a half-parsed page cannot quietly unflag a pillar. `"freshmore core"`, `"core"` and `"core elective"` are the mod's own tag, lowercased, and nothing is inferred past what the tag says: `"core"` is vague because the page is. A flag with no reason was set by hand and no script will touch it.
- `schedules[].location` - a room code `data/venues` actually has, and never a name. A contributed timetable prints whichever the registry felt like, so `tools/fold_slots.py` resolves it: a code, then the full printed name, then the name with its donor bracket dropped, then a fragment that appears inside exactly one room's name (which is how `Albert` becomes `1.102`, `Lecture Theatre 1 (Albert Hong)`). A half of a divisible classroom becomes the room, so `2.507A` is `2.507`. Anything that resolves to nothing is **left out and reported**, because a location that is not a venue key is a room the finder, the heatmaps and the .ics all fail to place, and nothing says so. `Lecture` and `Online` are the two that got in before this.
- `schedules[].source` - **required on every entry**, and one of two values. `"subject-enrolment"` is the registry's own export, parsed from the six PDFs by `tools/enrolment/parse_enrolment_pdfs.py`: it covers a whole term on day one and is PROVISIONAL, because rooms move and sections are added after it is published and nothing republishes it. `"contributed"` is a student's own MyPortal timetable, written by `tools/fold_slots.py`: it covers only what somebody pasted, and it is what that person is actually being told to attend this week. On a disagreement the paste wins, by the HOUR rather than the room - 50.057's export had Tuesday 14:00 as a CI01 cohort in both 1.415 and 1.416, and the class is a lecture in 2.505. Matching on the room would have kept all three and drawn one hour in three places.
- `schedules` - placeholder times are acceptable while the scraper isn't tied to MyPortal. Mark synthetic ones in the commit message.
- `retired: true` - SUTD no longer offers the mod. Optional, and omitted rather than `false`. The file is kept, never deleted: a student on an older cohort took it, their plan still names it, and its review thread is the only record of what it was like. `useFilteredMods` drops it from the catalogue, and so from catalogue search, unless the reader ticks **retired** on the pillar row; prerequisite trees and saved plans still resolve it. A successor code goes in `description` ("Superseded by <code> ..."), not in a field of its own. The procedure, including closing the review thread, is `.claude/skills/retire-mod`.

## Venue

```json
{
  "code": "1.508",
  "name": "Think Tank 13 (Yangzheng Foundation)",
  "building": "1",
  "floor": 5,
  "type": "Think Tank",
  "mapName": "YangZheng Foundation Think Tank/Think Tank 13 - 1.508"
}
```

225 records, one per room. The panel header already prints `code · name`, the
type, the capacity, the landmark chips and the building and level, so the bar
for every optional field below is the same: does it say something that header
does not?

### Field notes

- `code` - usually `B.FRR`: building, floor, room. Real campus codes also carry
  suffixes (`1.510A`, `2.301.09`, `5.101-08`), and six named places have no
  number at all (`Library`, `Stadium`, `Hostel`, ...) - those use the name as
  the code and set `facility: true`.
- `name` - the number first, the donor in brackets: "Think Tank 2 (Wee Hur)",
  "Lecture Theatre 1 (Albert Hong)". The number is what a student types and
  what a timetable prints; the donor is what the door plate says. A `name`
  never contains the room code - the header joins the two itself.
- `type` - one of `Lecture Theatre | Cohort Classroom | Think Tank | Lab |
  Seminar Room | Meeting Room | Studio | Auditorium | Facility`.
- `altNames` - optional, and only for a **genuinely different** name a sign
  carries: "Seminar Room 2A" on what is now Fablab Satellite 4, "Gym" for the
  Fitness Centre, "Blk 55/57/59" for the hostel. It renders on screen as an
  "aka" line, so a spelling or abbreviation variant there ("Fab Lab" for
  Fablab, "ESD office" spelt out) is noise a reader cannot act on. Variants
  are search's job, not the data's: `frontend/src/utils/search.ts` carries a
  SYNONYMS table, a `queryVariants` helper for the room finder, and indexes
  the bracket-free form of every name, so "Think Tank 2" reaches 1.309 with no
  `altNames` entry at all. A variant that misses is a bug in that file.
- `directions` - **gone.** Adjacency is what the floor plan is for, and
  "Building X, Level Y" was the room's own location printed twice. Do not
  reintroduce it.
- `landmarks` - **derived, never authored.** `sync-data.mjs` writes
  `["Building 1, Level 5", "Lift Lobby C"]` from the survey, the lobby being
  the nearest surveyed lift in the same building on the same floor. A room
  that is hard to find needs a lift added to the survey, not a chip typed
  into its record.
- `mapName` - this room's label on the third-party indoor map, copied
  character for character. Some labels carry the code and some do not
  ("Data Analytics Lab"); it is the one field allowed to carry a code, because
  the map resolves by exact label and falls back to the whole-campus view with
  no error on anything else - a guessed label is invisible breakage.
  `mapLink.test.ts` pins every stored label to its venue and `sync-data.mjs`
  re-checks them at build time. 162 venues have one; a venue without one is
  **unmapped** (that map never listed it), and the panel links the building on
  OpenStreetMap instead.
- `panoScenes` - optional list of `{ "scene", "title" }`: scene ids on SUTD's
  own virtual tour (virtualtour.sutd.edu.sg) that photograph this room. The
  venue file is the only copy; curate it there. A Cohort Classroom without
  one borrows another classroom's scenes (`frontend/src/utils/pano.ts` says
  why only that type), and `tools/scraper/canaries.py` probes every scene id
  so a tour that moves its tiles fails a job rather than going blank.
- `facility: true` - a named campus place with no room number. It never shows
  FREE/BUSY state and drops out of the FREE filter.
- Availability is **not stored** on the venue. It is computed at runtime by
  rolling up every mod's `schedules`. If a class isn't in `/data/mods/`, it
  isn't in the heatmap.

## Adding a new mod

1. Create `data/mods/XX_YYY.json` with the structure above.
2. `cd frontend && npm run dev`. The `predev` script picks up your new file.
3. Visit `/mods/XX.YYY` - your mod should render.
4. Open a PR. Mention where you got the data (URL, syllabus PDF, screenshot).
