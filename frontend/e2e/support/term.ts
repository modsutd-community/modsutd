import type { BrowserContext, Page } from '@playwright/test';

// The term the List View fixtures in these specs were written for, and a
// moment inside it.
//
// A paste only contributes when its last class is today or later (`isCurrent`
// in TimetableBody.tsx), so a stale timetable cannot warm the heatmaps or open
// a chat. Against the real clock that means every spec that pastes this term
// stops reaching the contribution path the day after TERM_SPAN ends, and goes
// red on the calendar rather than on a change. So those specs start the page's
// clock at IN_TERM instead.
//
// A Tuesday, which no fixture holds a class on, so the header's now/next chip
// never repeats a grid block's text. In Singapore time, the timezone the app
// is used in.
export const TERM_SPAN = '01/09/2026 - 13/12/2026';
export const IN_TERM = new Date('2026-10-13T10:00:00+08:00');

/**
 * Start the clock at IN_TERM. Call before the first navigation. install() lets
 * time run on from there, so the app's polls, debounces and backoffs still fire
 * on their own; only the date the app reads is moved.
 */
export async function startInTerm(target: Page | BrowserContext): Promise<void> {
  await target.clock.install({ time: IN_TERM });
}

/** The smallest List View paste the contribution path accepts. */
export const LIST_PASTE = `
01.106 - Engineering Management
1010 LE01 Lecture
   Mo 09:00 - 11:00 2.101
       Prof. Test Fixture
   ${TERM_SPAN}
`;
