# FULL-SERVER-FIRST-DIAL-WAITS-REVIEW: findings (2026-12-27)

Blind review of PR 1052, `claude/full-server-first-dial-waits` `6be30b17cd` into `claude/release-next` (base current at
`edf816bd5d`). The reviewer wrote none of the work. One cloud container; no browser rig, no WASM build, no lab run here.

## The claims rerun (*measured*, this container, node)

* `client/transport/downloader.test.mjs` at `6be30b17cd`: passes. With the parent's `downloader.js` under the new tests:
  6 checks fail (the new `aRefusedFirstDialWaitsForASeat` 4, `bothDownRemembersNothing` 2). The test fails on today's code.
* Mutants, each on `downloader.js` alone:
  * the first dial bounded by `tries` again: 4 checks fail;
  * no `unopened` posted: 2 fail;
  * `seriesRefused` always true (equivalent to the first): 4 fail;
  * `seriesRefused` always false (a refused series dialled for ever): the run hangs, caught only by the 120 s timeout (m2);
  * the wait a full `redialMs` instead of `redialMs` less the dial's time: **survives** (m3).
* The measured fix is `7b03813c93`; `downloader.js` differs from the reviewed tip only by a comment and a rename
  (`answered` → `seriesRefused`), checked by diff.

## The refused cell's rows recomputed (*measured*, from `docs/queue/FULL-SERVER-FIRST-DIAL-WAITS/rows/cellular.jsonl`)

10 rows, 5 rounds, arms in the seeded order (fix first in round 2, parent first in the others). Parent: `afterCloseMs` null ×5,
a page error ×5, end received 0. Fix: `afterCloseMs` 1 155, 1 334, 2 401, 2 600, 2 941 ms; no page error; end 64 of 64
exact ×5. Dials through the relay: parent 7 flows (the first tab's 1 + 6 refused), fix 11 (1 + 9 refused + 1 admitted).
Each refused flow back to the client 3–4 packets, 166–254 B. Matches `admission.md` §2026-12-27.

**Refusals a minute while a reader waits** (*derived* from the rows): 9 refused in the harness's 10 s wait = 54 a
minute for one waiting reader, each before the handshake, ≤ 254 B back. One waiting reader only; many not measured.
The protocol was pushed (`1e94f86fb5`) before the rows (02:45 UTC onward).

## Scope of the change

Code: the downloader's first dial (`firstDial`), the `unopened` message carried by `consumer.js` → `view-worker.js` →
`viewer.js`'s status line, `view.js`'s event doc. Tests: one new, one rewritten, two contract clauses rewritten to the
new rule, `lab/page-open/stale-port.mjs`'s expectation. Docs: `defaults.md`'s `redialMs, tries` row (6, as the code has
it), ARCHITECTURE, client README, admission evidence, two pointers. Nothing outside the dial and its plumbing, docs and
tests. The simpler form: plan (1) is the brief's simplest and was taken; no flag added; the separate first-dial bound
goes except for a series the server refused behind `ready`.

## Merged tree

Scratch merge onto `claude/release-next` (`1936392227`, not pushed): clean; comment budget ok; every line doc within
12 288 bytes; `scripts/gate.sh --quick` stops at its prerequisites (no `client/transport/wasm/pkg/`, no `wasm-pack`),
as on the parent. The gate's 48 other `node` steps run by hand on the merged tree: 45 pass; `client/viewer/crafted.mjs`
fails the same 5 WebSocket-client links on the parent `edf816bd5d` (this container); `client/transport/ts/test/run.mjs`
is absent on both (built, not committed); `scripts/perf_counts.mjs` did not finish in 240 s and is not counted. CI does not run on a PR into `claude/release-next`.

## Blockers

None.

## Minors (for the row that gathers them)

* **m1** The status line says "server full or out of reach, dialling again" beside the first picture until the next
  progress event (≤ `PROGRESS_MS`, 100 ms): all 5 fix rows' statuses end "first picture N ms · server full or out of
  reach…" (*measured*, the captured strings). It is gated on `progress.have`, which is throttled; clearing `unopened`
  on `shown` (or on `started`) would end it with the picture.
* **m2** No named check that a series refused behind `ready` still fails after `tries` first dials; a mutant dialling it
  for ever is caught only by the test run hanging.
* **m3** No test holds the spacing `redialMs` less the dial's own time; the 54-a-minute figure rests on it.
* **m4** (*theory*, not measured) A page whose server is gone for good, or a hidden page on a phone, now dials every
  `redialMs` without end. Plan (1) accepts this; whether a hidden page should hold its first dial as the decode deadline
  already treats a frozen thread is the owner's to weigh, not a defect found.

ready to merge: claude/full-server-first-dial-waits, 6be30b17cd
