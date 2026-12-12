state: done
started: 2026-12-12 18:26 UTC
heartbeat: 2026-12-12 18:29 UTC
by: cx8ANxoz
outputs: this file; fix rows US-ELEMENT-BENCH-FIX and US-ELEMENT-BENCH-FIX-REVIEW appended to docs/queue-client-2026-12-09.md. Reviewed: claude/us-element-bench at fa5f2a109 (draft PR 526)

## Resume

2026-12-12 18:29 UTC: done. Read blind: docs/design/us-element-bench.md, lab/element/paths/bench.mjs and bench-read.mjs, both row files, client/viewer/viewer.js's opening, lab/viewer/hooks.js. Re-derived every cell with bench-read.mjs and independently with node over the rows. Nothing running.
2026-12-12 18:26 UTC: claimed.

## Findings

**B1 (blocker): the first-frame cells time O and the element arms from different origins.** bench.mjs's firstOf returns
the first rAF after frame 0 is shown minus `__paths.issuedAt` (lab/viewer/hooks.js:63, the page's `issuedAt`). On
claude/us-element-bench, client/viewer/viewer.js sets it for O in dialEarly (line 274), called at line 67, before the
metadata is awaited (line 68); for E and U it is set in connectView (line 354), called at line 108, after the metadata,
the deliveries and elementFor's dynamic import of the element module (line 85, line 321). So E's and U's clock starts after
work that O's includes: on loopback a few ms to tens, on the 2 Mbit/s tab every byte of the metadata and the element modules
(**theory**, from the code's order; the size not measured). The bias is toward E and U. It voids the calls on "first frame
ms" and "shaped first frame ms" for E and U (§4.1, §4.3) and §4.2's "E is the fastest first frame on a slow link"; it does
not touch U's 17.7-19.6 s (a bias in U's favour cannot make it worse) nor the verdict (the baseline stays). The fill is
timed from goto (bench.mjs:203), one origin: unaffected. The project already has the common origin:
lab/viewer/levers.js:63 (`origin === "navigation"` uses performance.timeOrigin).

**M1 (minor): rule and reading changed after rows, one of them undeclared.** The page says the count rule is "the rule's
only change" (5e9242fbe, before the measured rows). Also changed: the rate 20 -> 2 Mbit/s in the same commit, after the
smoke run (justified, derived 1.16 s, but it decides U's first-frame cell: at 20 Mbit/s ~4.9 MB is ~2 s, **derived**);
T3 read as two 206s (20cab33f2, after the 36 rows; declared in §1, makes U claim less); T2 passing a row with no fill
(c0488bba6, after the 36 rows; **not declared**): before it, U's four ustrus_1 rows failed T2 (null >= x is false) and
claimed nothing; after it, their shaped first frame (19.6 s, worse) and far seek (never shown, worse) count. Say all
three in §2 as changes after data, with what each moved.

**M2 (minor): the reader's "worse" on on-time (low) is not on the page.** bench-read.mjs calls E and U worse on uscine_crc1
(0.88 and 0.85 against 1.00) and uscine_crc2 (0.88 both); §4.1 prints the band without the call. §1 item 2 expects a
low band from headless frame callbacks, so say that is why it is not read, or print the call.

**M3 (minor): the step medians sit on the margin.** The element's step is two periods (33 ms), O's one (16 ms): the
difference is one P, the margin is one P (16.7 ms), so "worse" (E, 34) against "ties" (U, 33) on the same mechanism
turns on sub-ms noise. The p90 rows carry the claim; say the medians do not resolve it.

**M4 (minor): CPU lost to the renderer swap in the load cell.** Every row's load cell loses the blank tab's renderer
(48 of 48) and gains the page's: the reader drops the leaving process's CPU spent during the cell, about 0.02 s a row
(summed 0.24-0.31 s an arm over 16 rows, measured from the rows): under every margin, no call moves.

## Checked and holding

* The rule (9a2bfe24e, 16:14 UTC) precedes the first measured row (at 16:53:56, 250100eda) and the smoke run (16:20).
* Re-derived: bench-read.mjs on both files reproduces every number and call of §4.1 and §4.3; an independent pass over
  the 48 rows: 4 runs per arm and set, 12 cells, T1 16 of 16 U rows HTTP/3, exact 48 of 48 lossless.
* Each process counted: every one of the 192 snapshots after a cell holds the same 11 processes (browser, renderer,
  GPU, the network service, two series-server, five nginx), none with a null PSS, no negative CPU delta; the only process
  change is the load cell's renderer swap (M4). Limit: the browser's list is DevTools' SystemInfo.getProcessInfo, not
  cross-checked against /proc's process tree here.
* The MP4 is moov-first (client/view-element/fmp4.js progressive: ftyp, moov, mdat): §4.2 rightly leaves U's wait
  "not determined".

Fixtures and limits (as the bench's): four public ultrasound clips (uscine_crc1 21 frames, uscine_crc2 25, ustrus_1
280, usb_cine_long 515), Q 8 G 8; headless Chromium 158, software decode, one 4-vCPU container, loopback, a 2 Mbit/s
token bucket without delay or loss. This review re-ran nothing: B1's size is unmeasured.

## Result

1. Blind review of claude/us-element-bench (fa5f2a109, draft PR 526). One blocker, four minors.
2. B1: E's and U's first-frame clock starts after the metadata and the element module's import, O's before them
   (client/viewer/viewer.js lines 67, 85, 108). The first-frame calls for E and U are void until re-timed from one origin.
3. M1 rule/reading changes after data (T2's undeclared); M2 on-time calls missing; M3 step medians on the margin; M4 a
   ~0.02 s CPU loss per row in the load cell.
4. Held: the rule before the rows; every number re-derived; 11 processes in every snapshot; 48 of 48 exact.
5. The verdict (the baseline stays) does not depend on B1. Fix rows appended: US-ELEMENT-BENCH-FIX, its review.

**For the owner, in plain words.** The bench measured how fast each way of playing a clip shows its first picture. It
started the stopwatch at different moments: for our decoder, before the page fetched the clip's description; for the
video-element ways, after that fetch and after loading the element's own code. So the element ways got a head start on
the clock. On a fast connection that is a few milliseconds; on the slow 2 Mbit/s link it could be a good part of the
second by which the element looked faster. Until the stopwatch starts at the same moment for all three (the page's own
start, which the project's other harnesses already use), the claim "the element shows the first picture faster" is
not established. The rest holds: I recomputed every number from the raw rows, the memory and CPU counted the same 11
processes every time, and the conclusion that our decoder stays is not affected, since the error only flatters the
element. A fix row re-times the first picture and corrects the page.
