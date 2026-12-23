# STRIP-ON-DEMAND-COUNTS-REVIEW: findings

Blind review (2026-12-23, session xzrbrD2r; the work by ptA6yx1H) of `claude/strip-on-demand-counts` `aea4cd3fa`, PR 760
(draft into `claude/release-gather-2`). Verdict: **no blocker; ready to merge: `claude/strip-on-demand-counts`, `aea4cd3fa`.**

## Read

* The diff against its merge base with `claude/release-gather-2` is 7 files: the fix in `lab/viewer/check-page.js` (9 lines),
  the page `docs/reviews/strip-check-flake.md`, `lab/strip-check-flake/` (two scripts, the lag diff, `rows.tsv`) and one row and
  trims in `docs/lines/release.md`. No client, server or judge (`client/viewer/check.mjs`) line changed: inside the brief.
* The fix: `stripShown(ready)` polls until the title starts `${ready} ready to show ·`, up to 3 s as before, with
  `ready = out.asked ?? n`; the judge's `want` is `r.asked` on demand, `r.n` otherwise (`check.mjs` l. 520), the same number.
  No skip, no retry: a strip that never reaches `want` ready, or reaches it with other counts wrong, still fails the judge.
* The cause: CI's text (`docs/queue/WIRE-ASKS-TRIM-ONTO-GATHER/ci-51365013808-product.log` l. 14) is verbatim the page's quote.
  The old wait's `· 0 on the way` is indeed true of the title before the on-demand steps (1 ready, 2 not asked), so the old
  wait could return on it. Derived; matches the stand-in below.
* Simpler form looked for: waiting on the judge's whole expected text would need the page to know the judge's string; the
  ready count is the smallest condition that excludes the stale title. None simpler found.
* Merged onto `claude/release-gather-2` in a scratch tree: no conflict; `docs/lines/release.md` 12 282 bytes (limit 12 288).

## Rerun (measured)

Fixtures and limits: one cloud container (4 cores, no GPU), headless Chromium via Playwright on SwiftShader, loopback; the gate's
3-frame HTJ2K series of `grey-16.j2c` packed by `lab/strip-check-flake/repeat.sh`; no added load. The lag arm is the page's
400 ms stand-in (`strip-lag.diff`), which isolates the cause and says nothing about CI's runner. Arms interleaved by the
row's own `interleave.py`, seed 4242 (a seed the work did not use), 15 runs each. Raw rows: `rows.tsv` here.

| arm (check, strip) | runs | failed | with CI's exact text |
|---|---|---|---|
| before, lagged | 15 | 4 | 4 |
| after, lagged | 15 | 0 | 0 |
| no wait at all (mutant), lagged | 15 | 15 | 6 (the rest earlier still: 0 ready, 1 on the way) |
| after, real | 15 | 0 | 0 |

The work's table recomputed from its `rows.tsv`: every count matches (120/0; 10/3, 10/0, 10/0; 20/7, 20/0, 20/20; 60/0, 60/0).
`client/viewer/check.mjs --strip` with no preset, `--preset wider` and `--preset on-demand` on the fix: all pass.
`scripts/comment_budget.sh` ok. `scripts/check_links.py`: 3 unresolved, all in files the branch does not touch.
Not run here: `client/viewer/run_check.sh` whole (its `--client wasm` arms need `wasm-pack`, absent from this container and not
installed: procedure step 6); no CI run exists on `aea4cd3fa` (the branch's name matches no gate trigger): CI's gate reads it once
it is in `claude/release-gather-2`.

## Minors (none blocks; for the row that gathers minors)

* **m1.** The page lives in `docs/reviews/`, not under a subject's `evidence/` (`CLAUDE.md` §Docs); `docs/reviews/` holds
  others of its kind, so it follows precedent. `docs/client/evidence/` would be its home by the rule.
* **m2.** On the gate's fixture `asked` equals `n` (3 of 3: frames 0, 1, 2), so `out.asked ?? n` and plain `n` behave the same
  and the `asked` half is not exercised by any run. Theory: right for a series over 3 frames; not measured.
* **m3.** The code comment's "polls a frame at a time" reads as image frames; the page says "once an animation frame".
* **m4.** The "one frame more" mutant survives by design (the wait only delays; the judge decides), as the page says.
