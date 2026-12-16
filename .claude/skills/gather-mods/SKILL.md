---
name: gather-mods
description: Refresh modSUTD's catalogue from the official sutd.edu.sg mod listing - new mods, tags, descriptions - via tools/scraper/gather_mods.py. Use when a scrape pull request reports listed mods missing from the repo, when a term brings new offerings, or on "refresh the catalogue/tags".
---

# Refreshing the catalogue from the official listing

The official source is the WordPress mod post-type, enumerated by two
sitemaps (`course-sitemap.xml`, `course-sitemap2.xml`) - NOT the JS-rendered
listing page. `tools/scraper/gather_mods.py` is the reusable gatherer;

## Run it

```bash
tools/scraper/.venv/bin/python tools/scraper/gather_mods.py            # full run
#   --dry-run        report only, write nothing
#   --limit N        first N pages (debugging)
#   --delay 0.25     politeness delay on cache misses
#   --ttl-hours 168  on-disk HTML cache lifetime (tools/scraper/.cache/)
#   --review-out PATH   the re-titles and term moves, as markdown for the PR body
#   --rename-cap N      write re-titles when there are at most N (default 30,
#                       or $MODS_RENAME_CAP)
```

venv needs `httpx, beautifulsoup4, lxml, pydantic` (requirements.txt; note
Python ≥3.13 needs `pydantic>=2.13`, hence the relaxed pin).

## What it does - and the invariants to preserve if you edit it

- Keeps `/course/` slugs matching `^\d{2}-\d{3}[a-z]{0,3}`; percent-decodes
  sitemap URLs before matching (some slugs carry encoded unicode hyphens);
  collapses suffix variants (`03-007a/b` → `03.007`, plain slug wins).
- **LKYCIC/NAMIC exclusion** (user decision) matches standalone tokens only:
  `(?i)(?<![a-z])(lkycic|namic)(?![a-z])` - a substring check would
  false-positive on "Dy**namic**s"/"Thermody**namic**s".
- Page parse is a heading-driven state machine over `<main>` VISIBLE TEXT:
  h1 → description ¶s (some pages instead use a "Mod Description"
  heading); "Prerequisite(s)" / "Co-requisite(s)" sections collect
  `\d{2}\.\d{3}` codes and MUST stop at the next heading or
  mutually-exclusive-subject codes leak in; credits from
  `Number of credits:\s*(\d+)` (absent on many pages → default 12); tags
  from `section.js-page-tags a`; term by the rule in `docs/data-format.md`
  (`term`), which `page_term` implements once for new and existing records
  alike. `python gather_mods.py --self-check` pins it and runs in CI.
- The name is the h1 with the code taken off the front by `TITLE_CODE_RE`,
  letter suffix included: "02.184DH Minds, Machines, and Design" is "Minds,
  Machines, and Design". The suffix must be glued to the digits, so "02.153 A
  History of Nuclear Strategy" keeps its "A".
- **Which codes it walks, and what it says about the rest.** `VALID_PREFIXES`
  is the code space of SUTD's own undergraduate listing, checked rather than
  guessed: that listing yields 219 mod links carrying exactly those nine
  prefixes. Everything else in the sitemap is a graduate catalogue (51.5xx is
  MSSD, 99.5xx the SMT PhD programme) or an orphan CMS record (41.5xx, 45.2xx:
  no programme lists them and their pages carry no prose at all). Those used to
  be dropped by a bare `continue` that printed nothing, so a real mod could
  sit unlisted with no way to find out. The run now prints them by prefix with
  their slugs.
  `UNDERGRADUATE_WHITELIST` is the exception list and it holds one code: **99.504**,
  whose page says "intended for PhD students and for term 6 or term 8
  undergraduate students". Its pillar and term are pinned there because neither
  can be derived - the page publishes no `Term` tag, and `prefix_precedents()`
  would vote on "99" using the 99.999 placeholders. The third field is the
  sentence that justified the entry, re-read on every run: a mod already in
  `/data` is reported and kept when the page loses it, because a copy-edit must
  not silently drop a mod, and a code admitted there that has never been
  written is refused.
  `ELECTIVE_SUFFIX_RE` is what makes widening the set safe: SUTD re-lists three
  SMT electives in the PhD catalogue as `<name> (Elective)` under a 99.5xx
  code, and 99.502 is 01.117 with a different number on it. Only that exact
  suffix is stripped before comparing, because the repo keeps pairs that share
  a bare name on purpose - 50.007 and 50.570 are both "Machine Learning".
- **A mod's level is not in its number.** The eleven mods under `02.5`
  tag themselves `Term 1` to `Term 3` and read like a master's programme. Two
  of their pages say so in their own words, and `GRADUATE_PAGE` holds those two
  with the words that say it: 02.563 is "a Masters Research Project", 02.522
  "provides a strong foundation for the Master's Research Project". Those are
  filed under 8, beside every other graduate mod in the catalogue, and the
  marker is re-read on every run like an admission's.
  The other nine name no audience at all, so they keep the term they publish
  and there is no prefix rule. The same ban is why the 5xx-means-graduate
  reading came out of this repo.
  SUTD does classify all eleven, and the classification is visible but not
  readable: `course-level-sitemap.xml` holds exactly two terms, `graduate` and
  `undergraduate`. The archive behind each renders in the browser, the
  listing's own `?course-level=` filter is applied in the browser too (the
  server returns the unfiltered first page), the mod page HTML carries no
  trace of it, and `/wp-json/wp/v2/course` answers 403. If a way in appears,
  that taxonomy is the signal to key on, and the number never is.
- **Merge policy - never degrade**: existing repo files get a surgical
  `tags` update (pillar tags are unioned in from suffix-variant pages like
  03-007a/b), description fill when the repo one is empty, and grading +
  workload replacement whenever the OFFICIAL page publishes them (an
  assessment table / a `Workload: a-b-c` line - official beats anything
  hand-written; workload exists ONLY in that official form). An assessment
  table is written only when its rows add up exactly, to the page's own Total
  row or else to 100 (`40.0` reads as 40; `12.5` is refused, not truncated);
  one that does not keeps the record's grading and prints a `[!]` line naming
  the sum and every row whose percentage it could not read, which the refresh
  PR body carries. `sourceUrl` is
  refreshed every run, and `term` follows the page by the rule in
  `docs/data-format.md`; the run lists each term it moved, including a record
  whose page stopped naming a term, which is filed as untermed (8).
  Schedules/credits/prerequisites are never touched.
- **A re-title is PROPOSED, in the diff.** SUTD renames mod pages, and
  `name` is what a student searches by and what their plan shows, so the run
  writes the page's title into the record and stops there: the pull request
  carries the before and the after, and a reviewer accepts it by merging or
  edits it back out. The scraper cannot tell a rename from a replacement, and
  that is the judgement being handed over rather than a gap.
  Whitespace is normalised before comparing (HTML line breaks are not
  re-titles), a name under four characters never wins (an empty h1 is a broken
  parse), and over `RENAME_CAP` in one run NONE are written: a redesign that
  changes every h1 must not rewrite the catalogue in one pull request.
  The run ends with the list and, on its very last line, the count and whether
  any landed, because `mods_refresh.py` shows only a step's last lines.
  `--review-out` writes the full list, with the term moves, as markdown;
  `mods_refresh.py` points it at `tools/scraper/.reports/mods-review.md` and the
  `scrape` workflow pastes that into the pull request body. For a real bulk
  rename, read that list, then rerun with `--rename-cap N`, or dispatch the
  `scrape` workflow with its `rename_cap` input, at least as high as the count.
  The dispatch opens a fresh pull request carrying the same data plus the
  names, so close the capped one.
  Empty scraped tags are never written. New mods get pillar/department from
  a majority-vote precedent map per 2-digit code prefix, are validated
  through `tools/scraper/schema.py` Mod (which carries `sourceUrl`, so a new
  file has its page from the first run), and written with 2-space indent.
- Exits non-zero if any page failed to parse; prints a full summary.

## After a run

1. `python3 -c "import json,glob; [json.load(open(f)) for f in glob.glob('data/mods/*.json')]"`
2. `cd frontend && node scripts/sync-data.mjs && npm test && npm run e2e`
   (some e2e fixtures pin mods - 10.013, 10.018, 02.101; update specs in the
   same PR if a pinned fixture legitimately changed).
3. Mods that vanish from the sitemap are RETIRED, not deleted - keep their
   files (history + reviews); the `scrape` run lists them as notes.
4. PR title `data: listing refresh <date>`, one concern per PR.


## A mod nothing links to

Some mods are reachable only by their own URL. SUTD's undergraduate listing
does not carry them, so no amount of clicking finds them, and 99.504 sat
unlisted that way.

They are in the sitemaps, which is how this gatherer sees them at all:
`course-sitemap.xml` and `course-sitemap2.xml` hold every mod post, far more
than the listing does. `undergrad_urls` buckets anything whose prefix is
outside `VALID_PREFIXES` into `off_space`, and the run prints it:

```
outside the code space     : 21 {'41': 2, '45': 4, '51': 9, '99': 6}
admitted off-space codes   : 1 ['99.504']
    41.* : ['41-500-real-analysis', '41-520-discrete-mathematics']
    51.* : ['51-501-computer-networks', ...]
    99.* : ['99-580-research-project', ...]
```

To check one, open its page and look for a sentence naming who takes it. That
sentence is the whole test, and the page is the only thing that can pass it:
a code prefix is not evidence, and 51.5xx or 99.5xx says nothing on its own.
Of the 22 codes outside the space today, exactly one page names an
undergraduate audience:

```
99.504   This is a mod intended for PhD students and for term 6 or term 8
         undergraduate students.
```

To admit one:

1. Add it to `UNDERGRADUATE_WHITELIST` as `code: (pillar, term, the words)`. The third
   field is the phrase you just read, and the run re-checks it against the
   scraped description every time, because SUTD can rewrite a page long after
   a record is written. Pillar and term are pinned because nothing can derive
   them: the page publishes no `Term` tag, and `prefix_precedents()` has no
   honest vote for a prefix the repo barely holds.
2. Run the gatherer. It writes `data/mods/XX_YYY.json` like any other new
   record, through the same schema validation.
3. Nothing else is by hand. `frontend/scripts/gen-sitemap.mjs` writes
   `sitemap.xml` from `/data` at build time and `prerender.mjs` writes the
   mod's own HTML page, so the deploy after the merge is what puts
   `/mods/XX.YYY` in front of a crawler.

A code whose page says nothing stays out and stays reported. That is the point
of printing them: a decision the run does not print is one the next maintainer
re-derives from the sitemap by hand.


## Verify the harvest, do not trust it

`gather_mods.py` reads the listing and keeps the codes. It cannot read a
sentence, and SUTD writes prerequisites as prose that changes meaning:

- **Matriculation-year alternatives.** "10.014 Computational Thinking for
  Design (For AY2020 to AY2024) or 10.025 ... (For AY2025 and subsequent
  batches)" arrives as `["10.014","10.025"]`, which the plan reads as needing
  BOTH. Six mods were wrong this way at once.
- **A mod named but not numbered.** "Algorithmic Thinking and Object-Based
  Abstraction (For AY2026 onwards)" has no code, so it was dropped entirely.
- **Near-misses that are still "all of".** "20.201 and 20.202 or speak with the
  professor" and "50.001, 50.004; or a working knowledge of Python" both
  contain "or" and both still require every code.

So after a harvest, verify the prerequisites in parallel rather than one page
at a time. `tools/scraper/audit_prereqs.py` lists every mod whose listing
carries a joining word; for the cohort-gated shape, fan out over the affected
codes and read each page:

```
Workflow: one agent per mod code, phase 'Fetch', schema
  { code, prerequisiteTextVerbatim, isCohortGated,
    alternatives: [{ code, title, cohort }], alwaysRequired, notes }
```

Ask each agent to quote the block VERBATIM, to report an uncoded mod with
`code: ""` and its exact title, and to say in `notes` when a page has no
prerequisites block at all rather than reporting an empty one as a flat list.
Ten pages took under two minutes that way.

Turn a confirmed cohort split into a `prereqTree` with object leaves - see
`docs/data-format.md`. "For AY2025 and subsequent batches" is
`["ay2025","ay2026"]`, not `["ay2025"]`.


## When it breaks

SUTD redesign symptoms: 0 pages parsed (heading strings changed - check the
state-machine keys first), sitemap 404 (post type renamed), tags empty
(`js-page-tags` class renamed). The monthly `scrape` workflow
(.github/workflows/scrape.yml) is where the drift shows up, because the step
returns nothing and says so; this skill is the fix.
