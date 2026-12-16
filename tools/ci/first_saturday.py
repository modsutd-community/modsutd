"""Does this run of a monthly job belong to the first Saturday of the month?

The gate every monthly workflow runs first. cron cannot say "first Saturday",
so each job is scheduled every Friday around 16:00 UTC (Saturday 00:00 in
Singapore) and this decides which of those runs does the work.

It judges the Saturday the scheduled slot belongs to, not the clock when the
runner started. GitHub starts a scheduled run late, sometimes by most of a
day, and a run whose slot was Saturday the 7th that starts after Saturday
16:00 UTC reads Sunday the 8th in Singapore. Judged by the wall clock, that
month's job was skipped without a word. The reverse also held: the last
Saturday of a month landing on the 31st, started late into Sunday the 1st,
read as a first Saturday and ran a second time that month.

So a scheduled run walks back to the most recent Saturday on or before today
in Singapore. That is the slot as long as a run starts within six days of it,
and GitHub drops a run long before then. The slot a week on is always day 8
or later, so a late run can never make a month fire twice.

A manual dispatch has no slot. `--dispatch-any-day` lets it through on any day
(scrape uses it: its rename_cap input is run by hand). Without the flag a
dispatch is judged by today's date, which is what the inline gate did.

Usage, as a workflow step (after checkout, before anything costly):
    python3 tools/ci/first_saturday.py --event "${{ github.event_name }}"
    python3 tools/ci/first_saturday.py --self-check   # no network
"""

from __future__ import annotations

import argparse
import os
import sys
from datetime import date, datetime, timedelta, timezone

# Singapore has had no DST since 1982, so a fixed offset is exact, and it
# avoids zoneinfo, which needs the tzdata package on Windows.
SGT = timezone(timedelta(hours=8))
SATURDAY = 5  # date.weekday()


def slot_saturday(now: datetime) -> date:
    """The Saturday (Singapore) whose 00:00 slot this scheduled run is for."""
    today = now.astimezone(SGT).date()
    return today - timedelta(days=(today.weekday() - SATURDAY) % 7)


def should_run(now: datetime, event: str, dispatch_any_day: bool = False) -> tuple[bool, date]:
    """(go, the date judged). Only `schedule` has a slot to walk back to."""
    if event == "schedule":
        judged = slot_saturday(now)
        return judged.day <= 7, judged
    judged = now.astimezone(SGT).date()
    return dispatch_any_day or judged.day <= 7, judged


def _first_saturday(year: int, month: int) -> date:
    d = date(year, month, 1)
    return d + timedelta(days=(SATURDAY - d.weekday()) % 7)


def self_check() -> int:
    fails: list[str] = []

    def eq(label: str, got: object, want: object) -> None:
        if got != want:
            fails.append(f"{label}\n      got  {got}\n      want {want}")

    def utc(s: str) -> datetime:
        return datetime.fromisoformat(s).replace(tzinfo=timezone.utc)

    # Named rows first: the cases the wall-clock gate got wrong, and the run
    # that showed GitHub's delay is real.
    # Nov 2026's first Saturday is the 7th; Aug 2026's is the 1st.
    eq("first Saturday is the 7th, run starts Sunday 8th 06:00 SGT",
       should_run(utc("2026-11-07T22:00"), "schedule"), (True, date(2026, 11, 7)))
    eq("last Saturday is the 31st, run starts Sunday 1st 06:00 SGT",
       should_run(utc("2026-10-31T22:00"), "schedule"), (False, date(2026, 10, 31)))
    eq("the Dec 11 16:00 UTC slot that started Dec 12 07:56 UTC",
       should_run(utc("2026-12-12T07:56"), "schedule"), (False, date(2026, 12, 12)))
    eq("on time, first Saturday the 1st",
       should_run(utc("2026-07-31T16:00"), "schedule"), (True, date(2026, 8, 1)))
    eq("on time, second Saturday the 8th",
       should_run(utc("2026-08-07T16:00"), "schedule"), (False, date(2026, 8, 8)))
    eq("dispatch with the flag on the 20th",
       should_run(utc("2026-11-20T03:00"), "workflow_dispatch", True)[0], True)
    eq("dispatch without the flag on the 20th",
       should_run(utc("2026-11-20T03:00"), "workflow_dispatch")[0], False)
    eq("dispatch without the flag on the 3rd",
       should_run(utc("2026-11-03T03:00"), "workflow_dispatch")[0], True)
    eq("dispatch is judged by today, not walked back to Saturday",
       should_run(utc("2026-11-08T03:00"), "workflow_dispatch"), (False, date(2026, 11, 8)))

    # The sweep: every Friday slot from Jan 2026 to Dec 2027, at each cron
    # minute these workflows use, started 0h, 16h and 30h late. 16h is still
    # Saturday in Singapore; 30h is Sunday, past the 24h a wall-clock gate
    # could absorb. Each month must fire exactly once, on its first Saturday,
    # whatever the delay.
    months = [(y, m) for y in (2026, 2027) for m in range(1, 13)]
    sevens = [ym for ym in months if _first_saturday(*ym).day == 7]
    ones = [ym for ym in months if _first_saturday(*ym).day == 1]
    eq("the sweep covers a month whose first Saturday is the 7th", bool(sevens), True)
    eq("the sweep covers a month whose first Saturday is the 1st", bool(ones), True)

    friday = datetime(2025, 12, 26, 16, 0, tzinfo=timezone.utc)
    end = datetime(2028, 1, 1, tzinfo=timezone.utc)
    for minute in (0, 10, 30):
        for delay_h in (0, 16, 30):
            fired: dict[tuple[int, int], list[date]] = {}
            slot = friday + timedelta(minutes=minute)
            while slot < end:
                sat = (slot + timedelta(hours=8)).date()
                start = slot + timedelta(hours=delay_h)
                go, judged = should_run(start, "schedule")
                eq(f"slot {sat} +{delay_h}h judged as its own Saturday", judged, sat)
                if go:
                    fired.setdefault((sat.year, sat.month), []).append(sat)
                slot += timedelta(days=7)
            for ym in months:
                eq(f":{minute:02d} +{delay_h}h fires {ym[0]}-{ym[1]:02d} once, on its first Saturday",
                   fired.get(ym), [_first_saturday(*ym)])

    # Every day of every month, a manual dispatch: with the flag it always
    # runs, without it the date decides, exactly as the inline gate did.
    day = datetime(2026, 1, 1, 3, 0, tzinfo=timezone.utc)
    while day < end:
        d = day.astimezone(SGT).date()
        eq(f"dispatch any-day on {d}", should_run(day, "workflow_dispatch", True)[0], True)
        eq(f"dispatch on {d}", should_run(day, "workflow_dispatch")[0], d.day <= 7)
        day += timedelta(days=1)

    if fails:
        print(f"self-check: {len(fails)} failure(s)")
        for f in fails[:20]:
            print(f"  - {f}")
        return 1
    print("self-check: each month fires once, on its first Saturday, at any delay")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--event", help="github.event_name")
    ap.add_argument("--dispatch-any-day", action="store_true",
                    help="let workflow_dispatch through whatever the date")
    ap.add_argument("--self-check", action="store_true")
    args = ap.parse_args()
    if args.self_check:
        return self_check()
    if not args.event:
        ap.error("--event is required")

    go, judged = should_run(datetime.now(timezone.utc), args.event, args.dispatch_any_day)
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"go={'true' if go else 'false'}\n")
    print(f"go={'true' if go else 'false'} ({args.event}, judged {judged})")
    if not go:
        summary = os.environ.get("GITHUB_STEP_SUMMARY")
        if summary:
            with open(summary, "a", encoding="utf-8") as f:
                f.write(f"Not the first Saturday in Singapore ({judged}) - nothing to do.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
