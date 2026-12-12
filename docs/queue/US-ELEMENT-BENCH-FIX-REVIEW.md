state: done
started: 2026-12-12 20:28 UTC
heartbeat: 2026-12-12 20:30 UTC
by: AvdfPHkj
outputs: this file. Reviewed: claude/us-element-bench at addca8ad6 (draft PR 526), the fix's commits ca96474b2..addca8ad6 against fa5f2a109. No blocker, no fix row; nothing merged (the row names no merge).

## Resume

2026-12-12 20:30 UTC: done. Nothing running. Read on a detached worktree of addca8ad6; bench-read.mjs run on both new row files, a mutant copy of it run and deleted, a medians script kept in the session's scratchpad only.

## Findings

**B1 closed, by reading.** bench.mjs's firstOf now returns `navigationMs`, the rAF callback's own timestamp, which is relative
to `performance.timeOrigin`; every arm loads the same URL (`https://127.0.0.1/?paths=1&<arm>`) in a fresh tab by `goto`, for
the loopback and the shaped cell alike (bench.mjs:175-184, 199-209), so the origin is each tab's navigation start for O, E and
U. The init script's rAF loop reads the same timeline. bench-read.mjs reads `first.navigationMs` and `shaped.first.navigationMs`
(old rows: `null`, "no data"). The old value is kept beside it as `firstRafMs`.

**B1 closed, by the mutant** (bench-read.mjs with both cells back on `firstRafMs`, run on the same rows, **measured**): E's
2 Mbit/s calls turn from worse/worse/ties/ties to better on every clip (972, 703, 390, 392 ms against O's 1588, 1631, 1521,
1531), U's loopback calls to better on uscine_crc2 and ustrus_1. So the reader's origin, not the run, made the first run's calls.

**Re-derived** (bench-read.mjs on bench-2026-12-12-origin.jsonl and -origin-long.jsonl; a script for the gaps): every first-frame
median, margin and call in §4.4's second table matches; the origin gaps match §4.4's first table to the ms (O 95-107 / 477-491,
E 152-172 / 1730-1754, U 156-169 / 1738-1759). 48 rows, 0 errors, 48 of 48 exact `lossless`, T1 on 16 of 16 U rows, T2 on
every row; T3 fails on 12 of 16 U rows (the two small clips and usb_cine_long), which gates only the far seek, as §1 says.
Order ABC/CBA by arm, two rounds: interleaved. Comment budget ok on both scripts.

**M1 to M4 answered** on the page: §2 *Changed after data* names the rate, T3, T2 (now declared) and the origin, each with what it
moved; §4.1 prints the on-time low call and why it is not a finding; the step medians said not to resolve, p90 carries; the
renderer swap's ~0.02 s a row stated as the review's measurement. §4.1-§4.3's old numbers are struck in place, not dropped;
§4.2's "E is the fastest first frame on a slow link" and §4.3's clause are struck and marked withdrawn; codecs.md likewise.

**N1 (note): the brief's mutant test said O's numbers must not move; they do,** by 95-107 ms loopback and 477-491 ms at 2 Mbit/s,
because O's `issuedAt` is also set after the page's own load. The page says so ("moves E's and U's medians more than O's"); the
bias B1 named is the difference between the arms' gaps (about 50-70 ms and 1.25 s), which the mutant shows. No action.

**N2 (note): the loopback ties are wide.** The A/A spread reaches 335 ms on uscine_crc1 (one O run at 667 ms); the page says a tie
there is not a measured equality. No action.

**N3 (carried): lab/element/paths/race.mjs's firstRafMs keeps the issuedAt origin**; the fix names it. It reads the dry run and the
phone protocol (§5, written, not run): fix it before §5 is run.

Not re-run here: the gate (the fix logged it green on addca8ad6 in 963 s, with its skips) and the bench itself.

## Result

1. No blocker. B1 closed by reading (one origin: each fresh tab's navigation start, every arm) and by the mutant (the old origin
   restores the first run's "E better at 2 Mbit/s" on all four clips).
2. Every first-frame cell, margin and call in §4.4 re-derived from the rows; the origin gaps re-derived to the ms.
3. M1 to M4 answered on the page; the old numbers and the withdrawn claim struck in place.
4. Notes N1-N3 above; N3 before the phone protocol runs.
5. Fixtures and limits as the page's §4.4: four clips (Q 8 G 8), headless Chromium 158.0.8127.88, software decode, one 4-vCPU
   container, loopback and a 2 Mbit/s token bucket without delay or loss; two rounds, four runs an arm a clip. Nothing about a phone.

**For the owner.** The first benchmark started the clock for the two video-element versions later than for ours, so they looked
quicker to show the first picture on a slow link. The fix starts every version's clock at the same instant, when the browser
begins loading the page, and re-ran the first-picture test. I checked the code that takes the time, recomputed every number on
the page from the raw rows, and put the old clock back on purpose to see the old, flattering result come back, which it did. With
one clock, on the fast local link all three versions tie (within noise, which is large there); at 2 Mbit/s the element fed by our
transport is about 0.3-0.6 s slower than ours on the two small clips and ties on the two large ones, and the element playing a plain
MP4 is 1-19 s slower. So the earlier "the element is fastest on a slow link" is withdrawn on the page, and the verdict stands:
keep our decoders. One small leftover: the phone test script still uses the old clock and should be fixed before it is run.
