# ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES-FIX-REVIEW: findings (2026-12-28)

Blind review of `fa8b98519..892f60640` on `claude/route-a-phone-kit-2` (PR 1083): `frames.py`, `read.py`, `read_test.py`,
`docs/app/evidence/links-on-a-phone.md` §What is read and its run 52210837512 section, that run's `rows.jsonl`,
`rows-as-run.jsonl`, `sources-agree.txt`, `docs/lines/app.md`. Against the FIX brief (B1, m1) and
`ROUTE-A-PHONE-KIT-2-BROWSER-FRAMES-REVIEW/findings.md`.

**Verdict: ready to merge: `claude/route-a-phone-kit-2`, `892f60640`.** No blocker. B1 and m1 closed; one minor test gap
(m1 below), one theory note (n1). Not merged (the row's rule).

## Fixtures and their limits

Run 52210837512 (`af9680cfd`), its artifact `route-a-phone-kit-2-dry-run` (id 18018726616) downloaded again: the 12
`links/*-whole/frames.pftrace`, with the committed `visits.tar.gz` of that run. API 36 emulator (SwiftShader), the
Chromium snapshot's browser, one round each plus round 0: behaviour and order only, no time from it is a phone's.
Trace processor: the `perfetto` package from PyPI in a scratch venv. The reviewer's scripts are not committed.
CI's gate did not run on `892f60640` (no workflow run for that commit; PR 1083 is not into `claude/release-v0`).

## Every arm's `shown` is a display frame's present (measured, recomputed from the traces)

* `frames.py` at `fa8b98519` on each trace reproduces the run's `frames.json` exactly in 12 of 12; at `892f60640` the
  totals are the same in 12 of 12, 0 dropped, 0 without a display frame.
* Independent of `frames.py`: for every timeline frame of the package, the SurfaceFlinger display frame named by its
  `display_frame_token` (all display frames are `/system/bin/surfaceflinger`'s, `layer_name` null), its end taken,
  dropped ones left out. Equal, frame for frame, to `frames.py`'s timeline-read `shown` in the 10 web view visits; in the 2
  browser visits it differs by exactly the `SurfaceView(BLAST)` layer's one timeline frame, that layer being read from
  the tracer (161 and 180 frames), as designed.
* `sources-agree.txt` recomputed with the reviewer's own query, line for line the same: 1053 of 1069 display-frame ends
  within 1 ms of a tracer present fence on the app window (the tracer's own count each visit), 0 of the app's ready
  instants; present − ready median 17.0–20.7 ms, 1.9 to 237.1 ms.
* No app frame is joined twice: no display-frame token is repeated except `0` (2 to 5 display frames a visit, all
  "Dropped Frame"), and no app frame carries token `0` or below on this run.

## Mutants redone (on `frames.py` at `892f60640`, `read_test.py`, 15 pass; each restored from git)

* `ready` taken as present in Python: 1 fails. Dropped frames shown: 1 fails. No-display frame named "Dropped Frame":
  1 fails. No-display frame dropped silently: 1 fails. Killed.
* **The B1 line itself reverted**, `select a.ts + a.dur as present` in TIMELINE: **all 15 pass**. The join's
  `d.layer_name is null` removed: all pass. (See m1.)

## The counts recomputed from the rows

* `read.py` as run (`af9680cfd`) on the run's visits reproduces `rows-as-run.jsonl` byte for byte; `read.py` at
  `892f60640` on those visits with the re-read `frames.json` reproduces `rows.jsonl` and `table.txt` byte for byte.
* As-run to re-read, three windows move by one: round 0 `burn` cine 68 → 67, round 1 `journal` cine 70 → 69, round 1
  `wt` scroll 20 → 19. Web view scroll 17–20, cine 67–73; browser scroll 39 and 38, cine 88 and 91, all untimed; no
  window has a dropped or no-display frame. Every figure in the evidence page's corrected section matches.

## Nothing else changed

The diff touches only the eight files above, each inside the brief. `docs/app`, `docs/native`, `docs/client` hold no
other figure of this run or the old "display's present" wording. `scripts/comment_budget.sh` ok. `scripts/gate.sh --parts lab`
green at `892f60640` (log beside this file; two steps skipped for missing tools). The simpler form looked for: the left join and one `ready` column is the least
that names a frame with no display frame; none simpler.

## Minor

* **m1** (test gap): the test "shown at its display frame's end, not when the app had it ready" feeds `frames()` rows
  already joined, so it cannot fail if TIMELINE's SQL takes the app's end again: the B1 fix is guarded only by
  `sources-agree.txt`, a by-hand re-read. A guard needs the trace processor and a small trace; `read_test.py` is not in
  the gate anyway. No fix row: the code is right on the run's traces; the next sitting's re-read (`sources-agree`) is
  the check. Worth gathering with the line's minors.
* **n1** (theory, not seen): display frames with token `0` repeat (all dropped); an app frame carrying token `0` would
  join several and be counted once per display frame. None on this run; `d.name != '0'` in the join, or a count
  check, would close it.
* Carried, not in this brief: the prior review's n1 (`run.sh` keeps a non-JSON last line when `frames.py` fails).

## For the owner, in plain words

The fix does what it says: every app frame is now stamped when the screen showed it, dropped frames are not counted as
shown, and I got the same numbers on my own from the run's raw traces. One gap: no automatic test would notice if the
one changed query line went back; only re-reading a run would. Ready to merge; not merged.
