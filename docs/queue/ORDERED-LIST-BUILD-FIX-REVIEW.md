state: done
started: 2026-12-30 22:25 UTC
heartbeat: 2026-12-30 22:31 UTC
by: EaQmMGbz
outputs: docs/queue/ORDERED-LIST-BUILD-FIX-REVIEW/ (c30afb1302); reviewed claude/ordered-list a974573ffc, PR 1101

## Resume

2026-12-30 22:25 UTC: claimed; diff 36a13101a6..a974573ffc read (7 files); next: tests rerun, the seven mutants redone, findings to docs/queue/ORDERED-LIST-BUILD-FIX-REVIEW/
2026-12-30 22:25 UTC: claimed. Next: the brief.

## Result

Done 12-30: **ready for the trial: `claude/ordered-list`, `a974573ffc`** (PR 1101), blind, against `ORDERED-LIST-BUILD-REVIEW/findings.md`.
* B1, B2, B3, m1, m3, m4 closed by the findings' words; m2 half closed: the guard in `sendList` is tested, the per-connection reset in `arrived` is not.
* Mutants (measured, each alone, reverted; `docs/queue/ORDERED-LIST-BUILD-FIX-REVIEW/mutants.log`): `fill && owed`, the patch's `self.offset` (built source checked), `adopt`'s list, `landedHere`'s guard, `listed` beside a keep part, a dropped frame kept in `wanted`: caught. `landedHere` never reset: caught with the line removed (an earlier test), survived in three other forms (the first set kept, the set carried across connections).
* Minor m2' (no fix row; for the row that next works on the branch): land a frame on the new connection before wanting the old one back; the test is written out in `findings.md`.
* Nothing else changed: seven files, one product line (`list_frames`' loop), no flag.
* Checked (measured): series-server 222 passed, `--features lab-levers` 247; `run.mjs`, `downloader.test.mjs` pass; `dist/session.js` at its pin; comment budget ok; line doc 12 271 bytes. CI on `a974573ffc` all green (read). `scripts/gate.sh` whole not run (no wasm-pack); no browser.
* Fixtures: loopback QUIC with a gated socket, unit fixtures, the page's fake sessions and stub WebTransport; one cloud container; nothing timed.
For the owner: the fix's tests catch six of the seven ways of breaking the list that the first review found untested. The seventh, the page forgetting per connection which frames already arrived, is tested on one side only; the code is right, so the trial can go ahead, and the one extra test that closes it is written out in the findings.
