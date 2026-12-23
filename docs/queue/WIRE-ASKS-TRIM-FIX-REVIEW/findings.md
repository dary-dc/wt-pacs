# WIRE-ASKS-TRIM-FIX-REVIEW: findings on `claude/wire-asks-trim` e78d86b0d (PR 687)

Reviewed 2026-12-23 by a session that wrote none of the work, against WIRE-ASKS-TRIM-FIX's brief
(`docs/queue-measure-2026-12-22.md`), `docs/queue/WIRE-ASKS-TRIM-REVIEW/findings.md` and §Reviews. The fix is
d4f6a7a2a..e78d86b0d, five commits, 11 files, +19 −22.

## Checked

* **B1 closed.** `docs/lines/transport.md` is 12 179 bytes (cap 12 288). #687's entry and its table row are one line
  each; T7 (decided 12-22) and "the exact frame pauses the background download" moved out, with a `git show d4f6a7a2a:`
  pointer in the file's head. CI's `gate` job on `claude/release-wire-asks-trim-fix` at 82a7f693c (run 51206741567,
  **measured**: read from the job's log): `GATE OK in 1112 s`, every step run, the transport contract, the WASM build,
  the downloader and viewer checks in headless Chromium and the real-server check included; one skip, on the workflow's
  allowed list (the viewer's cross-codec arm and Firefox). 82a7f693c..e78d86b0d changes only `docs/lines/transport.md`.
  At the tip itself, run 51211258498: attempt 1 red on one step only (m1 below), attempt 2 (failed jobs rerun)
  `gate` and `deploy` green, its skip step green.
* **m1 closed.** `lab/README.md:17` names `/lab/harness/`; `docs/CLIENTS.md:673` carries a dated correction in place.
* **m2 closed.** `ask_during_fill`, `fill_load` and `server_ab` each say the fill asks 0 to the series' count − 1; read
  against the code (`ask_during_fill.rs:45`, `fill_load.rs:110`, `server_ab.rs:411-414`), each says what it sends.
* **n1 closed.** `planner.rs:377` `{ from, to }`; `cargo clippy --tests` on `server/` prints no redundant-field warning.
* **n2 closed.** `docs/WIRE.md:252` quotes `server.rs:465`'s message verbatim.
* **F1 (found by the fix) closed.** `lab/harness/cell.html`, `index.html` and `cellcheck.mjs` open `/lab/harness/`.
  On `server/dev-server.py` at e78d86b0d: every same-origin path the two pages name answers 200, and `/harness/`,
  `/harness/cell.html`, `/harness/shell.js` 404, so the old links were broken (the mutant: the pre-fix path, 404).
  No other tracked file opens `/harness/` but `server/dev-server.test.py:77`, which asserts its 404.
* **Nothing else changed.** Every hunk serves B1, m1, m2, n1, n2 or F1.
* **Rerun here** (one cloud container, x86_64, no wasm32 target, no `pkg/`): `series-server` tests 168 pass, 4 ignored;
  `dev-server.test.py` OK; comment budget ok; `check_links.py` 3 unresolved, the base's same 3.
* **Merge.** `git merge-tree` of e78d86b0d with `claude/release-v0`'s tip 2e57ee97a (moved 3 commits, PR 644): clean.

## Findings

No blocker.

* **m1. A port race in `client/viewer/crafted.mjs`, not this branch's file.** Attempt 1 at e78d86b0d stopped at "a crafted
  link to the viewer refused where lab/ is not served": `listen EADDRINUSE: address already in use 127.0.0.1:51506`.
  `crafted.mjs:29-39` binds a UDP socket to a free port, then binds TCP to the same number, which nothing reserved: any
  TCP socket on the runner may hold it. The same step passed at 82a7f693c and on the rerun; the file is
  `claude/release-v0`'s. A red gate on a docs-only commit costs every row that reads CI. Fix row appended:
  CRAFTED-PORT-RACE and its review.

* **n1.** The moved "exact frame pauses the background download" is an owner decision rather than a finished entry;
  its facts stand in `docs/design/api-v0.md:163` and the git pointer, so nothing a reader of the line needs is lost.
* **n2.** `docs/reviews/understand/clean.md:148` still says dev-server's `/harness` route serves `lab/harness/`. A dated
  sweep record, not a claim about the current host: left as written.

## Outside this change

`claude/release-v0`'s own tip 2e57ee97a is red in CI (`gate` run 51208511734): "docs/lines/release.md is 12676 bytes,
over 12 288", from PR 644's commits there. This branch does not touch that file, but merging it into the release tip
keeps that step red until the release line doc is trimmed. It belongs to the session that keeps PR 644 (the deploy
queue file); this row changes nothing on the release branch.
