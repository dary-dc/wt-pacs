# OPENING-RUN-SENT-TWICE-FIX-2-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/opening-run-sent-twice` at `a67b04bda` (PR 774, draft, into
`claude/release-v0`, merge base `f893d7743`), 2026-12-23. No blocker: **ready to merge: `claude/opening-run-sent-twice`,
`a67b04bda`.**

## What holds

* **Scope** (read): since the reviewed `51664e7c3` only the two tests, the page (§Protocol's *Correction and rerun*, the
  §Results label, §Rerun, §Verdict), `lab/next-run/README.md`, the rerun's rows and summary, `docs/client/design.md`'s
  Decided row, `docs/ARCHITECTURE.md`'s rewrap and `docs/lines/client.md` change. `downloader.js` unchanged since `19cec357c`.
* **B1 closed: the FIX tree is the trial's plus the hunk alone.** Built as the README says in two scratch trees from
  `2f051f131` (REL: `log.patch` + `fix-arm.patch`; FIX: `log.patch` + `git diff 19cec357c~1 19cec357c --
  client/transport/downloader.js | git apply`, applies cleanly). `diff` of the two trees' `client/transport/downloader.js`
  is the fix's hunk and nothing else: `owes`, `const owed = wanted.has(frame.frameIndex)`, the trigger
  `owed && !owes(from, to) && runs === issued` and its comment. `fix-arm.patch` touches `lab/exact-pauses/run.mjs` only.
* **Pre-registration** (GitHub's branch activity): `5738c1182` (the correction and rerun protocol) pushed 20:09:52Z; the
  smoke round 20:16:02Z, pushed 20:16:23Z as not counted; the first counted visit 20:16:30.019Z.
* **Rows recomputed** independently from `lab/next-run/rows/count-1223-hunk.jsonl` (24 visits, rounds 0-11, R F F R …
  alternating, none void or failed, every `fillDone`): REL wrote a frame twice in 10 of 12 visits (frame 14; once 12 and
  14), 5 078 212 B; FIX 0 of 12. Link bytes over 9 669 305 B, medians 1.0502× and 1.0017×. Refill end medians 8.5 ms and
  −143.5 ms; FIX − REL by round, every one of 12 negative (−33 to −316), median −143 ms, bootstrap 95 % [−219.5, −100.5]
  (seed 99, 20 000 resamples; the page's seed 1223 gives [−220, −100]). The two REL visits writing nothing twice end at
  −110 and −108 ms, inside FIX's −176 to −64. `reset_stream_tx` 0 everywhere; servers' CPU at most 0.1 s a visit. The
  page's numbers hold; both pre-registered tests pass (twice 0; upper end −100 ≤ +40 ms).
* **Mutants redone** on `a67b04bda`'s `downloader.js`, the branch's test file:

  | Mutant | Killed |
  |---|---|
  | M1 the old trigger (`frame.frameIndex === to`) | yes (four checks, both new tests among them) |
  | M2 `owed &&` dropped | yes: *a frame not owed issues no run* `[[0,9],[10,19],[10,19]]` |
  | M3 `owes` with `i < to` | yes, four checks |
  | M4 `owes` with `i > from` | yes: *frame 0 still owed issues no run* `[[0,9],[0,0]]` |
  | M5 `owes` always false | yes, four checks |

* **Scratch merge** of `a67b04bda` `--no-ff` onto `claude/release-v0` (`f893d7743`): clean; all 29 client `*.test.mjs`
  pass; `scripts/comment_budget.sh` ok; every line doc ≤ 12 288 B (`docs/lines/client.md` 12 282 B). The gate stops at
  its prerequisites here (no WASM client build: `gate.log`); CI ran no check on `a67b04bda` (not a `claude/release-*` push).
* **The simpler form**: none found; the trigger is one condition and a one-line helper, each part killed by a test.

## Minors (none blocks; for the end-of-file gathering row)

* **m1** (wording): §Verdict says "the servers' CPU was at most 0.06 s a visit", the first rows' bound; the rerun's rows,
  which the verdict now rests on, give 0.1 s (as §Rerun says).
* **m2**: `docs/lines/client.md` is 6 B under the line-doc limit on the merged tree; the next row touching it trims first.
* **m3**: the whole gate has not run on the merged tree (no WASM build here, no CI run on this commit, §Merges' push to a
  `claude/release-*` branch not made); the coordinator's merge reads CI's gate on `claude/release-v0` after it.

Fixtures and limits of the measurement reviewed: `dbts_b1-q8-g8`, the LTE stand-in (relay, 19 ms each way, 50 Mbit/s,
0.1 % loss), cell X, headless Chromium, one 4-core cloud container; times only between the arms; nothing on a phone.
