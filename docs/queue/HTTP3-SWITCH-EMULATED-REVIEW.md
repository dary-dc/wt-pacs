state: done
started: 2026-12-22 15:52 UTC
heartbeat: 2026-12-22 15:56 UTC
by: RTYAHkXc
outputs: findings 945e8c0cc on claude/work-ledger; fix rows e095f0ce6; PR 628 not merged

## Plan

Decides: whether PR 628 (`claude/http3-switch-emulated` at d54e77984, into `claude/emulator-data-off`) is ready to merge or
needs fix rows. Blind: this session wrote none of it. By §Reviews of the measure queue, for a measurement:
1. The page was pushed (5a014bb48) before the first counted run (run 51090661680 at 72d573d11): commit dates and run start.
2. The rows are what the page says: fields, rounds, arms, the seeded order, misses reported.
3. Numbers recomputed from the committed rows with the page's own verdict code and independently.
4. The claim stays inside the fixtures (emulator, runner, a lab stand-in server; no phone time); the theory quotes checked
   against Chromium's source at the cited revision where reachable.
5. Is any arm below its best (WebTransport beside it; the stand-in's settings against the product's).
For code: lab tests rerun, mutants redone, nothing outside the brief changed, simpler form looked for.
Ends "ready to merge: branch, commit" or appends fix rows and their review.

## Resume

2026-12-22 15:56 UTC: Findings at 945e8c0cc (no blocker; M1 major: the no-cellular drop not run; m1 one inference); HTTP3-SWITCH-EMULATED-FIX and its review appended (e095f0ce6). Next: ledger done.
2026-12-22 15:52 UTC: claimed. Next: the brief.

## Result

Done. Blind review of PR 628 (`claude/http3-switch-emulated` at `d54e77984`): no blocker. Findings: `docs/queue/HTTP3-SWITCH-EMULATED-REVIEW/findings.md`.
Held: the page (5a014bb48) was pushed before run 51090661680 (72d573d11), and its pre-registered part is unchanged. The 20 committed row files match the run's artifact byte for byte.
Both summaries reproduce with their tools. This review's own reading (*derived*) agrees: 20 of 20 `carried` each way, one server move per switch, every body whole. Lab tests pass (26), 7 mutants of `h3_verdict` each caught, and the comment budget is OK. All 16 Chromium quotes were found verbatim at c3980b7950b4. Nothing outside the brief changed.
M1 (major): the brief's condition, cellular down while Wi-Fi is default, was not met. A background app held cellular up, so the drop the phone meets (no network yet, Chromium's 10 s wait) was never run. The page says so.
m1: one inference ("the same app's request explains" the earlier run's unclosed return) is not measured.
Action: HTTP3-SWITCH-EMULATED-FIX (the cell again with that request's holder disabled, pre-registered) and its review were appended to the queue file (e095f0ce6).
Fixtures as the page names: one ubuntu-24.04 runner, an android-36 emulator, the Chromium 162 snapshot, a lab stand-in server. Behaviour only.
Line doc: this review has no output branch. The fix row updates `docs/lines/transport.md` on `claude/http3-switch-emulated`.
Not merged, by the row. Once the fix row and its review close M1, it is ready to merge into `claude/emulator-data-off`.
For the owner: the HTTP/3 download really did survive every Wi-Fi drop and return on the emulator, and the numbers check out. But mobile data was already connected at every drop. On your phone it usually is not, and that case was not tested. One more emulator run, now queued, tries it before you spend a phone cell on it.
