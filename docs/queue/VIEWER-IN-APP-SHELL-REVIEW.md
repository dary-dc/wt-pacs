state: done
started: 2026-12-23 06:24 UTC
heartbeat: 2026-12-23 06:30 UTC
by: DLWWwxLV
outputs: docs/queue/VIEWER-IN-APP-SHELL-REVIEW/findings.md on claude/work-ledger; reviewed claude/viewer-in-app-shell 1451d22d2, PR 716; fix rows appended

## Plan

Blind review (§Reviews, docs/queue-measure-2026-12-22.md) of `claude/viewer-in-app-shell` at 1451d22d2 (PR 716), base release-v0 2e57ee97a.
Decided: verdict only, nothing merged. Checks, simplest first:
1. Protocol pushed before the first counted run: b2b0bf444's date and its parent order against the counted runs' commits (3426e7a67, e2e6652ac); later in-place edits to the protocol read against the run they follow.
2. Rows are what the page says: every claim in §Results recomputed from the committed jsonl (verdict.py rerun, and an independent count).
3. Claims inside the fixtures (one demo series, simulator/emulator, behaviour only); no time quoted as a phone's.
4. Any arm below its best: the Android loopback-server workaround, iOS 18.6 cache, the emulator's paint off by 1.
5. Code: nothing in the product changed but the guard named (consumer.js, hooks.js); relay change and its test, mutants redone; workflow per §Rules (contents: read, pinned, own branch only); simpler forms.
Ends with "ready to merge: branch, commit" or fix rows (+ reviews) appended to the queue file. Findings: docs/queue/VIEWER-IN-APP-SHELL-REVIEW/findings.md.

## Resume

2026-12-23 06:26 UTC: 2026-12-23 06:26 UTC: protocol order and table checked; B1 (iOS 18.6 r3 again fill stalled 51/56, unreported) in findings.md. Next: code (relay test + mutants, product diff, workflow), Android paint Δ1 cause, then verdict + fix rows.
2026-12-23 06:24 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/viewer-in-app-shell` at 1451d22d2 (draft PR 716), not merged: `docs/queue/VIEWER-IN-APP-SHELL-REVIEW/findings.md`.
Holding: protocol b2b0bf444 pushed before both counted runs, its passes unchanged after; verdict.py and an independent count reproduce the table from the committed rows (iOS rows byte-equal to the run's artifact); relay test passes, three mutants killed; product diff is the one guard, as briefed; workflow per the file's CI rules; merges clean onto release-v0 d38be878b, line docs in size. Gate not run here (no wasm-pack).
B1 (blocker): one counted fill stalled — iOS 18.6, round 3, second visit, 51 of 56 frames, frame 55 never arrived — yet the page says no visit timed out and fills exact everywhere; cause unnamed (relay log: three QUIC timeouts, untimestamped).
M1: Android's |Δ| 1 paint is inside the painter's own measured fractional-DPR bound (client/paint/README.md), not a route cost. M2: "Android cannot serve this client through shouldInterceptRequest" is stated past derived, untraced evidence.
Minors m1–m4 (counted iOS run named after the fact, no selection seen; relay wiring untested; fmt/clippy; APK digest not committed).
Appended: VIEWER-IN-APP-SHELL-FIX (an iOS rerun as a dated section, the claims corrected) and VIEWER-IN-APP-SHELL-FIX-REVIEW.
In plain words for the owner: the test apps really do show the viewer working on both systems, but one of the iPhone 18.6 loads quietly stopped five pictures short and the write-up missed it; the Android "one shade off" is a known rounding of our painter at that screen density rather than a cost of the app route; and the Android hook claim needs a smaller test before it is stated as fact. Nothing for the owner to decide from this review.
