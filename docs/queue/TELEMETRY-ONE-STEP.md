state: done
started: 2026-12-06 00:37 UTC
heartbeat: 2026-12-06 01:20 UTC
by: gPP7UXqK
outputs: claude/telemetry-one-step at 133924314 (from claude/release-2026-12-04 abc59e2c7); no PR (the row names none); for the release after, not merged
## Resume
Done 2026-12-06 01:20 UTC. Nothing left to resume; TELEMETRY-ONE-STEP-REVIEW is due (blind, its brief).

## Result

**Telemetry is one thing, turned on in one step** (`claude/telemetry-one-step`, gate --quick green on `a57cbb7e3`, the docs-only `133924314` after it re-checked for links and the comment budget).

1. **One name.** `?metrics=1` and the visit report are *telemetry*: `?telemetry=1`, the list's box *telemetry*, `client/viewer/telemetry.js`, `view.telemetry()`, the glossary row. Removed: `?metrics=1`, `pollMetrics`, the 5 s `pollReport`, the single decode mean. Kept, by choice: the receiver's wire names (`/visit-report`, `VISIT_REPORTS`, `visits.log`), a deployed host's; renaming them is proposed for the next deploy change.
2. **The address** sends with no question, for that visit only, the kept choice untouched, without waiting for the host's offer, and **shows the panel** (settled: what is sent is what the screen shows; the panel timed a tie). A person's *Send* is kept for good on the device and shows no panel; the bar's *telemetry* box turns it off in one press.
3. **Every delivery timed by the same report** (schema 3; the receiver keeps 1 to 3): `allViewableMs` (every slice first had a picture), `allExactMs` (every slice first had an exact frame, on-request frames included), the decode mean by kind (view, level, exact), `by` (user or address), and `series.fillFrames`: equal to `series.frames`, the visit loaded the whole series; smaller, the release loads by where the reader is and the times are the window's.
4. **What a send at a hide misses** (theory, sourced, ADR §8): a phone's browser closed from the app switcher is covered (the page hides first); a tab killed while visible is not, so one more send goes as the fill ends (worth it: one ~1 KB line a visit, and the fill's times survive the kill); a late host loses nothing once a beacon is queued, and the address no longer waits for the offer.

**Checked** (measured, one 4-core cloud container, headless Chromium, loopback, synthetic grey 16-bit HTJ2K series of 24 and 256 frames; no phone, no real link, no Firefox or WebKit): unit tests; mutants 11/11 (`lab/visit-report/mut.sh`) + 4/4 in the page through the browser check (`mut-page.sh`) + the old 10/10; `lab/visit-report/check.mjs` 45/45 through nginx 1.24 (`rows/check-1206-telemetry.txt`); timed against the parent interleaved, 24 rounds: a tie, every interval holding 0 (`rows/fill-1206-telemetry.*`). Not timed: the address's arm; a fill long enough for several 1 s polls.

**For the owner, in plain words.** There used to be two switches for the same numbers: one that painted them live on the screen and one that sent them to the server. Now there is one, called telemetry. Put `?telemetry=1` in the address (or tick *telemetry* on the list) and the page shows the live numbers and sends the report without asking, for that visit only. A person who just opens the viewer is still asked once; one press answers for good, and the *telemetry* box in the bar turns it off. The report now says, for any delivery, when every slice could first be seen and when every slice was first exact, how long a decode took for each kind of frame, and whether that visit was set to load the whole series (so a phone run comparing two deliveries needs two visits and no arithmetic). It is also sent once when the series finishes loading, because a tab killed while on screen never gets to send at the end. Nothing got slower on this host. One proposal for you: rename the server's `/visit-report` endpoint and its log to *telemetry* at the next deploy change.
