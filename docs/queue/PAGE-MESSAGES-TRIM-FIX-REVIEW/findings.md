# PAGE-MESSAGES-TRIM-FIX-REVIEW: findings

Blind review of PAGE-MESSAGES-TRIM-FIX on `claude/page-messages-trim` (PR 684), `b79ccae91..4c5e9fe92`, by the queue's
§Reviews for code, 2026-12-22 23:50–23:54 UTC. The reviewer wrote none of the work.

## Scope: nothing else changed (read)

12 files: B1 (`lab/downloader-cost/page.js`, `reads.mjs`, new `row.js` and `row.test.mjs`, the test's line in
`scripts/gate.sh`), m1 (`consumer.js` `#ended()`, its test, `client/README.md`), m2 (`view.js` `connect`, its test,
`docs/design/api-v0.md` §4), the line doc. No other product line moved; no frame path, so nothing is timed.

## The three findings (read and rerun)

* **B1 closed.** `page.js` has one rig; `stats()` now awaits `c.telemetry()` at line 184, before `rig.close()` at 197, so
  `resumedAt` is the live array. `row.js` reads `r.stats.resumedAt.length` with no `?.`/`?? 0`; `row.test.mjs` counts two
  resumes and throws on a result without them. The row builder moved out of `reads.mjs` unchanged but for that field.
* **m1 closed.** `#ended()` answers `resumedAt: null, recycledAt: null` beside `arrivals: null`; the test checks both; the README
  and the method's doc say so.
* **m2 closed.** `connect` rejects a fifth argument with an error naming `view.join(dialled, issuedAt)` before dialling; the
  test checks the message and that no downloader Worker is made; api-v0 §4's *Today* names `join`.

## Claims rerun (measured, a cloud container, Node 22, headless Chromium with SwiftShader)

* The gate's 41 distinct `node …test.mjs` files (40 before, plus `row.test.mjs`): all pass.
* `npx tsc` over the gate's four configs: `typed`. `scripts/comment_budget.sh`: ok. `node client/paint/check.mjs --zoom1`: every
  1:1 cell equals the reference.
* Fail first: `consumer.test.mjs` and `view.test.mjs` with `b79ccae91`'s `consumer.js` and `view.js`: both fail.
  `row.test.mjs` against the parent's expression (`?.length ?? 0`): fails (the first mutant below).
* Mutants, each one change on `4c5e9fe92`, its test run: **9 of 9 killed** — `?. ?? 0` back; `resumes: 0`; `resumedAt` dropped
  from `#ended()`; `recycledAt` dropped; `resumedAt: []` there; the refusal removed; its message made vague; a second
  `View.dial` before refusing; the dialled downloader joined instead of refused.
* Not run: `scripts/gate.sh` whole (no `wasm-pack` here, so no WASM build), the dispatch browser contract, the
  downloader-cost campaign itself (`page.js`'s change has no unit test; a wrong read there now throws in `row.js`, which is the
  brief's design). No Actions run exists for `4c5e9fe92` (`actions/runs?head_sha=`: none), so CI's gate is unread.

## The simpler form

Looked for: a guard in `reads.mjs` without the new module would be fewer files but leaves no unit to test; the module is
seven lines. `connect` keeping a parameter only to refuse it is the smallest way to make the old call loud. Nothing simpler found.

## Minor

* **m1. `docs/design/api-v0.md` §3 still lists `resumed` and `recycled` among the downloader's out kinds** ("hears 12 kinds and
  says 12", line 38–42), which PR 684 removed: by grep of the literal `kind:` in `downloader.js`'s `toConsumer` calls it now says 9 (`started`,
  `pixel-port`, `frame`, `failed`, `kept`, `cached`, `uncached`, `telemetry`, `closed`). `cancelled` was already absent at
  the base `524e57ed0` (no `cancel` in the file there either), so the list was stale before the trim; FIX-2 recounts both lists. Outside the
  fix's brief (the fix worker named it as seen, not changed), so not held against it; a design page that names kinds the code no
  longer sends is a defect by `CLAUDE.md` §Docs. Action: PAGE-MESSAGES-TRIM-FIX-2 (that one line and its count) and its review,
  appended.

## Nit

* n1. A visit whose client has closed before `stats()` now gets `resumedAt: null` and `row.js` throws, ending the campaign,
  where before it recorded the visit. That is the brief's "fails loudly"; nothing to do.

## Verdict

No blocker; B1, m1, m2 closed, the mutants redone, nothing outside the brief changed.
ready to merge: `claude/page-messages-trim`, `1959f1853` (`4c5e9fe92` plus this review's line-doc line, docs only) — or its tip after PAGE-MESSAGES-TRIM-FIX-2-REVIEW, which is the
better merge (api-v0 §3 true).
