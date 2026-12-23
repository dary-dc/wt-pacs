# APP-TRIAL-PAINT-UNDER-PAGE-REVIEW: findings

Reviewed blind (2026-12-23): `claude/app-trial-paint-under-page` at `b4c042aba` (draft PR 776 into `claude/app-trial-no-socket`),
against its brief, its plan and its protocol `docs/native/evidence/paint-under-page.md` at `9f3996188`. Nothing merged.
Not rerun here: the iOS simulator job (this container is Linux); its CI run's artifact was read instead.

## What holds

* **Pre-registered.** The protocol `9f3996188` was pushed 17:14 UTC; the counted run 51423143493 (head `5faa88027`, push,
  success) was created 19:48:57 UTC. Between them the page's text changed only below *Results*
  (`git diff 9f3996188 b4c042aba -- docs/native/evidence/paint-under-page.md`). The code changed after it (the reference
  painter, the verdict's mutant rule, the visit's wait); each is a setup fix, named in the results (see m3).
* **The rows are the run's.** The artifact `paint-under-page-ios` (id 17702026924) holds `rows.jsonl` and `verdict.json`
  byte-identical to the committed `run-51423143493-5faa88027/` ones (`cmp`).
* **Recomputed** with the branch's `under_verdict.py` over the artifact's rows, every non-screen check equals
  `verdict.json`: 6 trial visits, scroll 24 messages / 24 painted / 0 bytes differing, jump to 37 then to 1, 1 message,
  1 painted, 0 differing; painter's paints = expected (25–28); one exact repaint; no show away. Mutants: `--drop 3`
  18/26 and 19/28 (18.6), 17/25 and 18/27 (26.2), caught by check 6; `--opaque` picture-through 0.0, largest 255.
  The table's figures match.
* **The picture is not vacuous**: the 26.2 round-1 screen is the mammogram with "38 / 56", the slider and the button over
  it; the opaque mutant's is the white page; *before* and *return* differ over 50 % of the screen (two slices).
* **Counted**: Swift 166, Rust 248, `build.rs` 7, the page 137 (27 + 110), by `wc -l` at `b4c042aba`.
* **Scope**: the brief's option (1) built; option (2) not needed as the brief rules; no file outside `lab/`, the evidence,
  `docs/native/design.md` Open 4's one line, the line doc and `client/native/build.rs` (7 lines, an iOS-only link) changed.
  `comment_budget.sh` ok. Merged with `--no-ff` onto `claude/app-trial-no-socket` in a scratch tree: no conflict;
  `docs/lines/native.md` within 12 288 bytes (`docs/lines/release.md` is over, 12 676, the parent's, not this change).

## Blocker

**B1. `lab/Cargo.lock` drifts from `Cargo.lock`: the gate's dependency step fails on the merged tree.** The new
`lab/app-painter` resolved fresh: `wgpu`, `wgpu-core`, `wgpu-hal`, `wgpu-types`, `naga` and five more of wgpu's at 30.0.2,
`indexmap` 2.15.0, `allocator-api2` 0.2.22, `android_system_properties` 0.1.7 and `litrs` 1.1.0, all at versions the root
lock lacks (root: wgpu 30.0.1, indexmap 2.14.2). `scripts/dep_audit.py`'s `lab_lock_follows_root()` returns these 14
on the branch and on the merged tree, and none on `claude/app-trial-no-socket`; `gate.sh` prints `DRIFT` and fails where
`cargo-audit` is installed (CI's gate job), which the row's container lacked and this branch's CI does not run. And the
app measured was built on wgpu 30.0.2, not the client's own 30.0.1. *Simplest fix*, checked here in a scratch tree: for
each, `cargo update --manifest-path lab/Cargo.toml -p <name>@<lab version> --precise <root version>` (28 lines of the lock,
`lab_lock_follows_root()` then empty); no manifest change. Because the app's wgpu changes, the counted run is repeated.

## Major

**M1. Checks 2 and 3 do not hold the predicted counts: two verdict mutants survive.** Check 2 is
`messages == last == painted and differing == 0`; a scroll that moved nothing (0, 0, 0, 0) passes. Check 3 never compares
the slice reached with the one asked; a jump to slice 5 passes. (Rows edited in a copy, `under_verdict.checks` run on
them; a differing repaint and a show away are caught.) The run's rows hold 24 and 37 and 1, so outcome A stands; the
check must hold `24` (12 moves × 16 px / 8 px) and `⌊2n/3⌋` then `1` as the protocol predicts.

**M2. The read-backs are deleted, so checks 4 and 5 cannot be recomputed from what is kept.** `under.sh` l. 119 removes
`shots/*.rgba`; only the screens are kept (as PNG). Picture-through 1.0 and the controls' shares rest on the run's own
computation. Keep each read-back as a lossless PNG beside its screen in the artifact (not in the repository).

**M3. A count is wrong: 352 lines, not 422.** `paint-worker.js` 266, `settle.js` 14, `voi.js` 72 (`wc -l`, same at
`claude/app-trial-no-socket`, `claude/app-options`); 422 is 352 + 70, `reference.js`'s length, which the worker does not
import. Corrected in place, as `docs/adr/disk-access.md` §2 does.

**M4. "The painter stops while away" is claimed, not exercised.** No show is sent while the app is away (the driver is
idle between *before* and the return), so `away == 0` holds whatever the guard does. The verdict says what was shown
(one exact repaint on return, nothing asked while away), or the visit sends a show while away and expects "away".

## Minor

* m1: the C header is 12 lines by `wc -l`, the page says 10.
* m2: the protocol counts "the viewer's view, paint and decode modules the page no longer loads"; the result counts only
  the paint worker's three files and names the view worker, controller and store without a count.
* m3: the protocol says the reference is painted "by the same painter"; since `68bdff05b` it is a second painter on
  RGBA. Named in the results' found-on-the-way, not marked there as a change to the protocol.

## Noted, no action

* n1: `Painter::paint` paints into RGBA whatever its painter's format. The row gives its reason for no fix (the native
  path paused by the owner, 2026-11-15); that stands under this file's rules.

Verdict: one blocker; **APP-TRIAL-PAINT-UNDER-PAGE-FIX** (B1, M1–M4, minors at a line each) and its review appended. Not ready to merge.
