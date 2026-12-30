state: done
started: 2026-12-30 21:35 UTC
heartbeat: 2026-12-30 21:47 UTC
by: weSmGE35
outputs: ledger docs/queue/ORDERED-LIST-BUILD-REVIEW/findings.md at 5fb26ba1d8; reviewed claude/ordered-list 36a13101a6, PR 1101 (not merged); fix rows appended

## Plan

Blind review (§Reviews, code) of `claude/ordered-list` at 36a13101a6 (ORDERED-LIST-BUILD as amended by ORDERED-LIST-LEANER), against both briefs and LIST-DESIGN/page.md's newest draft.
1. Read the diff from `claude/release-v0` whole: server (planner, server, link, pipeline, tuning, list_model), fod, page (downloader, frame-session), patches, docs.
2. Claims rerun: server tests (list_model, planner, WebTransport), page test; both switches off = today's messages (by reading and the switches-off test).
3. Mutants redone: each promise of the model, the three faults (F1–F3), the by-name-once test, page's list; each must fail.
4. Nothing outside the briefs changed; the simpler form looked for (what could go).
5. Spec readings and LEANER's step-1 cases checked against the page.
Ends "ready for the trial: branch, commit" or fix rows (and their reviews) appended to the queue file. Findings: `docs/queue/ORDERED-LIST-BUILD-REVIEW/findings.md`.

## Resume

2026-12-30 21:44 UTC: 2026-12-30 22:15 UTC: server 221 tests pass, page tests pass at 36a13101a6; mutants redone: 10 server caught, the patch's unsent-vs-unacknowledged mutant survives; page: takesAny and 3 others survive. Next: CI read, findings, fix rows
2026-12-30 21:37 UTC: 2026-12-30 21:50 UTC: diff read (server, planner, model, page); server tests building in /tmp/wt-ol (claude/ordered-list 36a13101a6). Next: page test, mutants, findings at docs/queue/ORDERED-LIST-BUILD-REVIEW/findings.md
2026-12-30 21:35 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/ordered-list` at 36a13101a6 (PR 1101, draft, not merged), against both briefs and LIST-DESIGN draft 5: **fix rows**, not yet ready for the trial (`docs/queue/ORDERED-LIST-BUILD-REVIEW/findings.md`).
Rerun here (measured): server 221 tests pass, lab-levers 246; page and session tests pass; session.js rebuilt to its pin. CI's lab red is one test the diff does not touch, 5 of 5 here: a re-run is owed.
Mutants redone: 10 of 11 server mutants caught (order, once, F1, F3, room, by-name, fill replaced, want read, dedupe). Survived: the patch counting sent-and-unacknowledged bytes as unsent (B2); on the page, the session's taking of a frame the newest list dropped (B1), the list on a new connection (B3), and three minors.
Nothing outside the briefs changed; `again` and both lab flags gone; no simpler server found. Four minors (m1–m4) for the fix.
Appended: ORDERED-LIST-BUILD-FIX and ORDERED-LIST-BUILD-FIX-REVIEW; ORDERED-LIST-TRIAL and ORDERED-LIST-LIMITS-BUILD now also wait on the fix's review.
Line doc: `docs/lines/transport.md` is on the building rows' branch, not pushed by this review; the fix row updates it.
Fixtures: server unit fixtures, the model's pretend link (60 frames, 20–200 kB, 10–310 ms), loopback QUIC, the page's fake session; one container, no browser, nothing timed.
For the owner: the list is built the way the spec says, and its tests catch nearly every way of breaking the server's side. Three lines that the promises lean on can be broken without any test noticing: one that lets the page keep a frame the server finishes after the reader moved on, one that makes the shallow buffer count only bytes not yet sent, and one that sends the list again after a reconnect. Each reads right; the fix adds the tests that prove it before the trial is run.
