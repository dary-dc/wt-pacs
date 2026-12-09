state: done
started: 2026-12-09 07:36 UTC
heartbeat: 2026-12-09 07:59 UTC
by: Rza6aQ4v
outputs: findings here; mutant scripts and the gate's steps in docs/queue/V0-SIMPLIFY-CLIENT-REVIEW/; nothing pushed to claude/v0-simplify-client (no blocker)

## Resume

Done. Read: `claude/v0-simplify-client` at `6add0b78d` against `claude/release-v0` `1eb506963` (its merge base, unmoved),
with `docs/queue/V0-SIMPLIFY-SEARCH-CLIENT.md` (S1, S2, S3, R7) and `docs/queue/V0-SIMPLIFY-CLIENT.md`.

## Result

Done 2026-12-09 07:59 UTC. **No blocker.** Each of the four commits does what the search proposed and nothing more; the default path is unchanged.
* **S1 `f0e2a7e07`** (copy buffer): `borrow`, `kept`, each picture's `release` and `decodeFrame`'s `try/finally` gone; `readFrame`
  allocates `new ArrayBuffer(size)` as the default did. No reader of `pic.release` or of `opts.copyBuffer` is left in `client/` or a
  lab driver (`git grep`; the hits left are history: `lab/viewer/rows/frame-copy-follow.jsonl`, the evidence page, the ledger).
* **S2 `5b6d4c90b`** (native pack): the guard in `begin()` is the old one minus `nativePack`. The test now compares against an
  independent reference and still pins the branch (a native copy a row only where it applies): a stronger claim than "native = loop".
* **S3 `fcd3eff86`** (strip): `followsBar` is read once, after `viewer.js:33` sets `tap` once at boot (`matchMedia` never re-read),
  so it cannot go stale; `body.tap #strip` (specificity 1-1-1) still beats `#strip` without `!important`.
* **R7 `e56de3932`**: the paragraph matches `barOnPhones` (seven sizes) and `stripOnAPhone` (Pixel 7). Line doc and evidence §4's
  retirement note true; `docs/client/design.md`'s row loses only "the lab's way back". The phone run card carries no frame-copy arm.

**Run** (*measured*, pass/fail only, nothing timed): `scripts/gate.sh --quick` on `6add0b78d`: **GATE OK in 600 s**, 60 steps
(`gate-steps.txt`). Skipped by name: the decoders' rebuild and absence checks (--quick), the dependency audit, the ingest-build steps,
stacks end to end, the native painter and window, the cross-codec arm and Firefox, the web host's check. Mutants, 10:
* `run.py` (`node client/decode/av1.test.mjs`): never native, native for offset, native for split, range max +1, stride ignored,
  one shared copy buffer, buffer reused when it fits: **each fails**. *Native for signed* **survives**: equivalent, since every signed
  payload here carries an offset, so `!f.offset` already refuses it (the same as at `1eb506963`; FRAME-PACK-DEFAULT-REVIEW's "unpinned guard").
* `strip.sh` (`check.mjs --strip`, `--phones`): the line following the bar on a touch screen too: **fails** (1 of `--strip`, 8 of `--phones`).
  The line never following the bar: **survives**: no check covers the desktop's unfolded bar, before or after this branch.

Minor and nits (none blocks a merge; no fix made):
* **n1** the desktop half of S3 is unchecked (the surviving mutant above). Pre-existing; a desktop case in `stripOnAPhone`'s shape
  (unfold, the line's top above the bar's) would pin it, about 10 lines, if a later row wants it.
* **n2** the signed guard in `begin()` is redundant on reachable payloads; kept is fine (it states the rule), noted only.

Fixtures and limits: the gate's own (a three-frame 16-bit grey HTJ2K series, the contract frames, the unit fixtures); headless
Chromium 4 vCPU cloud container, SwiftShader, Pixel 7 emulated; no phone, no real AV1 series through WebCodecs hardware, nothing timed.
S1 and S2 move no default path by construction (*theory*, read in the diff), so no interleaved timing was owed.

For the owner, in plain words: the branch that removes the two old lab switches, the strip's double placement and the stale README
paragraph is correct and ready for the gather. I re-ran the whole quick gate on it (green) and broke the code on purpose ten ways:
eight of the breaks are caught by the tests. Of the two that are not, one cannot happen with real data (a signed image always carries
an offset, which already sends it down the safe path), and the other is about the desktop strip following the bar when it unfolds,
which no check covered before this change either; it is cosmetic and could get a small check later. Nothing for you to decide.
