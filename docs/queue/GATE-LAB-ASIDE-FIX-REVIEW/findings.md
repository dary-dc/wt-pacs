# GATE-LAB-ASIDE-FIX-REVIEW: findings on `claude/gate-lab-aside` 884933186 (PR 676)

Blind (the fix's `by:` is ijZw9iqW, the work's PaENfLYG, the first review's mSY2twrf; this session bRiDd9Gq wrote none).
Read: `git diff 3e1ccc0fc 884933186` (gate.yml, README, release line doc, gate-parts.sh and its test) against the brief,
`docs/queue/GATE-LAB-ASIDE-REVIEW/findings.md` and the page's 2026-12-22 fix section.
Fixture: this cloud container, 2026-12-22 23:53 to 2026-12-23 00:15 UTC; no gate part run (gate-parts.sh and its test
are the only code touched, and run here); no CI run of the new workflow (none fires on this branch).

## B1: closed (measured)

* The five new `gate-parts_test.sh` cases fail on 3e1ccc0fc's `gate-parts.sh` (each prints `["product","lab"]`) and pass
  on 884933186.
* Mutants redone here: each of the five new `native` entries removed in turn: 5 of 5 caught, each by its own case.
* Looked for more: what the native part runs (`gate.sh` `if part native`) reads, by `CARGO_MANIFEST_DIR` paths, the
  crate's path dependencies and the painter scripts' imports and file reads: `client/contract`, `fixtures/us_cine_smoke`,
  `lab/fixtures/window_grey16`, `lab/scripts/gen_frame_pnm.py` (through `client/paint/cells.mjs`), `ingest/tools.sh`,
  `common/`, `server/`, `client/paint/`. All in the set now; nothing else found.

## B2: closed (derived, sources re-read)

GitHub's workflow syntax, re-read 2026-12-22, quoted verbatim: "you can specify `cancel-in-progress` as an expression with
any of the allowed expression contexts"; "The expression can only use github, inputs and vars contexts."; "By default,
any existing `pending` job or workflow in the same concurrency group will be canceled"; "the new queued job or workflow
will take its place."; "The combination of `queue: max` and `cancel-in-progress: true` is not allowed". The page's quotes
match. The brief's simplest form alone would still let a pending push run be replaced (the third quote), so the group
also carrying the push's commit is the least that closes B2; a push run is then alone in its group, and each push's
change is diffed once (`github.event.before..sha`) by a run that finishes. Pull requests diff against their base, so
their cancelling loses nothing. The YAML parses; the expression uses the `github` context only. Not run in CI.

**Cost recomputed** (measured, `gh api .../workflows/gate.yml/runs?event=push`, pages of 100, read 2026-12-23 00:05;
rows `gate-push-runs.jsonl`): completed push runs created before 12-22 23:42: 277, 94 cancelled, success median 16.8 min,
cancelled median 0.8 min, total 3041 min. The page's 94 of 276 and its ~1300-minute upper bound hold.

## Minors: closed

m1 README now reads "--parts product skips ..."; m2 the 165 s setup per extra job named in README and the page; m3 named
in README and the page.

## Nothing else changed

Five files: the three the findings name, the test, and the release line doc's PR 676 row. Comment budget ok; the one
new gate.yml comment is a single line with a pointer.

## Nit (no fix row)

* n1: the page's "72 of 192 on `claude/release-*`" counts `claude/eval-release` too (a substring match): on
  `claude/release-*` alone it is 63 cancelled of 157. The page is the ledger's, not `docs/`; the headline 94 of 276 and
  the bound do not move. Correct in place when the page is next touched; nothing in the branch changes.

## Verdict

ready to merge: claude/gate-lab-aside, 884933186 (into `claude/release-v0`, at the owner's word; not merged here).

For the owner: both holes the first review found are closed. The native client's tests now run whenever the test data
they read changes, and a quick second push can no longer cancel or replace the first push's run, so every push's
change meets the lab and native checks it needs. The price is runner time: pushes that used to be cut short now run to
the end, at most about four tenths more over the last ten weeks' pushes. Nothing to decide but the merge.
