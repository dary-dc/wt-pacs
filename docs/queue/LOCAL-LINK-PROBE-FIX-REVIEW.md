state: done
started: 2026-12-21 22:46 UTC
heartbeat: 2026-12-21 22:58 UTC
by: TLg7ztYe
outputs: review of claude/app-shell-probe 349dd3fed, PR 584; findings in docs/queue/LOCAL-LINK-PROBE-FIX-REVIEW.md; not merged

## Plan

Decided: read `claude/app-shell-probe` from LOCAL-LINK-PROBE-REVIEW's `737ec1e88` to the fix's tip (PR 584) against each finding
B1, m1-m4, n1-n3 as `docs/queue/LOCAL-LINK-PROBE-REVIEW.md` §Findings asks; the fix's status file read only after.
Checked by: B1's restated bands recomputed by `local_link_cost.py` (`links(130*262144, 130, end)` at `dab24ea08`) and compared to
the dated section; each fix's line read; the unit tests and the smoke rerun where the container can (SDK, Chrome); m1's sign flip
re-applied and seen caught; mutants of my own on m2, m3, m4 and the new tests. Nothing else changed (diff read whole).
Rules out: a phone run; a change to the study; a merge. Findings and verdict in this file.

## Findings

Read 2026-12-21 at `349dd3fed` (`claude/app-shell-probe`, PR 584), the diff from `737ec1e88` whole (5 files: README, `MainActivity.kt`,
`page/links.js`, `smoke.mjs`, `docs/lines/native.md`; nothing else changed), and `docs/queue/LOCAL-LINK-PROBE.md` §Protocol restated
(`55cc2a7cf`), by a session that wrote none of the probe, its review or its fix.

**Closures.**
* **B1 closed (derived).** The study's script at `dab24ea08` (`local_link_cost.py`, run here 2026-12-21) gives, fast-slow ms:
  `links(262144, 1, end)` WebSocket 1.17-6.54, scheme 0.30-2.78, message channel 0.08-0.87; `links(130*262144, 130, end)`
  27.29-224.09, 38.54-360.80, 10.31-113.66; `links(34000000, 16, end)` 23.82-189.50, 27.08-246.31, 5.74-73.60. Every number of
  the restated table matches; it is dated before any run and replaces only the fill thresholds and the rule.
* **m1 closed (measured, smoke).** A stand-in `probeApp` an hour ahead; my sign flip of the offset in `frameMs`: exit 1
  (frame times -7 200 000 ms).
* **m2 closed (measured, smoke).** `takeStamps` before the visit, `close` in `finally`; removing the first take: exit 1 (the
  stand-in's minute-old stamp, frame times to 62 s). `open()` stays outside the `try`, so a failed open closes nothing, correctly.
* **m3 closed.** The rule restated with `b/2` both ways; `summary.clockBracketMedianMs` added; the scheme's `b` = 0.
* **m4 closed (theory, as the finding was).** `shared` needs `crossOriginIsolated === true`; README's table says so.
* **n1-n3 closed.** Five words in the plan; README names `docs/queue/LOCAL-LINK-PROBE.md` §Protocol; `PORT_FEATURES` has
  `WEB_MESSAGE_PORT_POST_MESSAGE`, present in androidx.webkit 1.19.0-alpha04's `WebViewFeature` (read in the aar, 2026-12-21).

**Run here (measured, cloud, function only).** Smoke at `349dd3fed` (`node smoke.mjs`, HeadlessChrome, stand-ins): exit 0, six
links every round, held body 102 400 B ended at 2 003 ms, stand-in frame times 0.0-0.4 ms. Comment budget ok. Not redone: the
APK build and the 8 unit tests (no SDK in this container; the Kotlin change is one list entry, its constant checked above);
`gate.sh` (not a code row of mine). Nothing on a phone; no timed claim.

**New, none blocks.**
* **m1: the smoke's mapping check passes with no stamps.** `mapped` tests `ms > -1 && ms < 1000`, which `null` passes
  (`smoke.mjs:241`). Mutants (measured): stamps lost (`const stamps = (takeStamps(link.name), [])`) exit 0; a one-frame shift
  (`stamps[i - 1]`) exit 0, frame times 0-19 ms. At the run's 940 ms pace a one-frame shift would also sit under 1 s. Fix: require
  `v.stamps` equal to the frames asked and each `frameMs` a number under half the pace. The phone row records `stamps` per visit,
  so a run would show either fault: not a blocker.
* **n1:** `clockBracketMedianMs`, which the restated rule reads, is not checked by the smoke (dropping it: exit 0).
* **n2:** m4's gate is not exercised: every smoke load is isolated (removing it: exit 0). Theory either way, as m4 was.
* **n3:** CLAUDE.md §Docs puts a pre-registered protocol in an evidence file; it lives in a queue status file, which the README
  now names. Left for the owner's choice of where the run's result lands.

**Verdict.** Every finding of LOCAL-LINK-PROBE-REVIEW closed; nothing else changed; no blocker. Ready to merge (§Merges):
`claude/app-shell-probe` at `349dd3fed`; the phone run may go on the restated protocol. Not merged.

## Resume

2026-12-21 22:51 UTC: smoke at 349dd3fed exit 0; mutants: sign and no-first-take caught, stamps-lost survives (frameMs all null passes); next: clock-null, shift-by-one, isolation mutants, then the Kotlin build
2026-12-21 22:46 UTC: B1's bands recomputed by local_link_cost.py at dab24ea08: match the restatement; next: smoke at 349dd3fed, mutants (m1 sign, m2 take, m4 isolation), build if the SDK installs
2026-12-21 22:46 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of LOCAL-LINK-PROBE-FIX on `claude/app-shell-probe` 349dd3fed (PR 584) and the restated protocol (ledger 55cc2a7cf). No blocker; not merged.
B1 closed (derived): the study's script at dab24ea08 run here gives the restated bands exactly (fill slow ends 224.1 / 360.8 / 113.7 ms at 130 frames).
m1-m4, n1-n3 closed: the clock-sign and stale-stamp mutants now fail the smoke (measured); the bracket rule restated; the shared buffer gated on isolation; the port feature checked in the aar.
Run here (measured, cloud, function only): smoke exit 0; comment budget ok. Not redone: APK build, unit tests (no SDK here), gate; nothing on a phone.
New, none blocks: m1 the smoke's mapping check passes when every frame time is null or shifted one frame (two mutants survive); n1-n3 small. In docs/queue/LOCAL-LINK-PROBE-FIX-REVIEW.md §Findings.
Ready to merge (§Merges): claude/app-shell-probe at 349dd3fed.
Owner, in plain words: the fixes to the phone test app are right: the pass/fail numbers for a whole 34 MB window now come from the study's own formula at the app's 130 pictures, and the smaller fixes hold. One leftover weakness in the desktop self-test (it would not notice if the app's timestamps went missing) does not affect the phone run, whose rows show the count. The phone run can go ahead. No decision asked.
