# LIST-CONNECT-WORKER-REVIEW: findings

Blind review (the reviewer wrote none of the work) of `claude/list-connect-worker` at `ca89b2c07` (draft PR 634, base
`claude/release-v0` `55da266aa`), against LIST-CONNECT-WORKER's brief and §Reviews of `docs/queue-measure-2026-12-22.md`.
2026-12-22.

## Verdict

No blocker. ready to merge: `claude/list-connect-worker`, `ca89b2c07`.

## What was rerun (measured, this session)

Fixture for every browser run: `lab/page-open/stale-port.mjs` as the gate runs it, one headless Chromium on loopback, a
synthetic AV1 view's metadata and transport file, nothing listening on the served port. No series server, no phone, no
other browser; nothing here says the fix holds on a successful open (below, n1).

| tree | link port 4999 (refused) | link to served port | from the list |
| --- | --- | --- | --- |
| `ca89b2c07`, 3 runs | ok, 0 left ×3 | ok, 0 left ×3 | ok, 0 left ×3 |
| new test, base client (`cf6b51270`) | ok, 0 | ok, 0 | **FAILED, 1 left** |
| M1: the new `terminate()` removed | ok, 0 | **FAILED, 1** | **FAILED, 1** |
| M2: terminate only on a dial `connect` started itself | ok, 0 | **FAILED, 1** | ok, 0 |
| M3: terminate only on a dial it was given | ok, 0 | ok, 0 | **FAILED, 1** |
| M4: terminate on success too (`.finally`) | ok, 0 | ok, 0 | ok, 0 |

M1 to M3 killed: the test holds both paths separately. M4 survives this test and every `client/*/*.test.mjs` (n1).

* The scope: four files, all in the brief: `client/view/view.js` (`View.connect`), `client/viewer/viewer.js` (one line out),
  `lab/page-open/stale-port.mjs`, `docs/lines/release.md`. Nothing else changed.
* The removed `dialled?.downloader?.terminate()` in `connectView`: every path into its `catch` goes through `view.connect`
  or throws before any downloader exists on the list path (`startOf`, `levers.started`); the dialling link's refusal before
  connect keeps its own `terminate()` (`viewer.js:68`). No path left with a live downloader (read).
* `client/*/*.test.mjs` all pass; comment budget ok; `scripts/check_links.py` 3 unresolved, the same three as the base.
* Merges cleanly into today's `claude/release-v0` (`524e57ed0`), which has not touched the four files.
* Not run: the whole gate. `--quick --brief` stops at its prerequisites here (no WASM client build): `gate.log`. CI's gate
  does not run on this branch; the merge's push runs it.

## Findings

**m1, the same leftover on the exact series (read, not measured).** `View.connectExact` joins a second downloader the same
way and has no `catch`: when the lossless connect fails, `viewer.js` `connectExact` shows `lossless: …` and the view goes on,
so that downloader stays in `#downloaders` until the view ends. The simpler form covers both: the `terminate()` in `#join`'s
rejection rather than in `connect`, one place for every downloader the view joins. Action: EXACT-CONNECT-WORKER and its
review appended (test first).

**n1, the success path is untested here.** Terminating on success too (M4) passes `stale-port.mjs` and the client unit
tests; only the gate's end-to-end stacks (they need the fetched series and the ingest build) would see the view lose its
downloader on a good open. Not a defect of this PR, which uses `catch`. EXACT-CONNECT-WORKER's test can hold it: a joined
downloader that succeeds is still running.

**n2.** `stale-port.mjs`'s `stopped` column is now `true` in all three cases and could go; cosmetic.
