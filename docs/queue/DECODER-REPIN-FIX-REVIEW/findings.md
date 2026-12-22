# DECODER-REPIN-FIX-REVIEW: findings

Blind review (this session wrote none of the work: DECODER-REPIN `by: 1WhujNCY`, DECODER-REPIN-REVIEW `by: xA7ox2uG`,
DECODER-REPIN-FIX `by: 1LSF3hjS`) of `claude/decoder-repin` `0f9e7e204..585c0c96b` (draft PR 657, base
`claude/release-v0`) against `docs/queue/DECODER-REPIN-REVIEW/findings.md` and DECODER-REPIN-FIX's brief. 2026-12-22.

## Verdict

Every finding the fix row was given (M1, m1, n1, n2, n3, n5) is closed as the findings state it; n4 left, as they allow.
Nothing else changed: the diff is `docs/decode/evidence/emscripten-6-pin.md` and `docs/lines/codecs.md` only, text only.
No blocker. **Ready to merge: `claude/decoder-repin`, `585c0c96b`** — not merged (the brief: the branch carries the
6.0.11 build, which is not the pin).

## What was checked (this session)

Fixtures: the committed rows of run 51143006908 under `lab/decode-bench/emsdk/raw/repin/` (GitHub `ubuntu-24.04`,
4 vCPU, Chromium 141, 10 rounds, arms `del`/`delA`/`em6`), read with the branch's `summary.mjs` and a ten-line script
that prints delA's trimmed band (lowest and highest ratio dropped, as `summary.mjs --aa` does). Nothing was timed here.
Every number below is **derived** from those rows.

* **M1, closed.** The owner paragraph's sentence is kept struck and corrected in place: three 1× frame cells faster
  beyond A/A by 2–6 %, short of 8 of 10 rounds, none slower beyond it. Recomputed: 931×2124 (`dbt12_c`) ×0.982, band
  ×0.987–1.011, 2/10; synthesized 2D ×0.977, ×0.978–1.019, 3/10; full-field ×0.940, ×0.948–1.045, 7/10. All match the
  page and the findings. The verdict paragraph carries the same three cells; the verdict is unchanged.
* **m1, closed.** The cold-ask cell `dbt12_c` 50 Mbit 1×: em6 ×0.992 above delA's trimmed band ×0.944–0.991; delA under
  ×0.992 in 9 of 10 rounds. The page now gives its direction (slow side) and reads it as the runner's bias. Matches.
* **n1, closed.** The stray last line is gone.
* **n2, closed.** `g512` fills: `VOID` 26, 25, 14, 13 of 30 a cell (the page's 13–26); strict 50 Mbit 4× ×1.020 on 6
  pairs, round-paired ×1.001 on 10. Both match. The bar is cited where it is written: `docs/decode/README.md`
  §An ask behind the decoders ("over 20 % `VOID` is dropped and said, and both readings are reported"), and the two
  readings at `docs/av1/queue.md` §Protocol; both sections exist and say so.
* **n3, closed.** Run 51140787368: `eec2a3ceb`, created 18:49:26, cancelled 18:49:38 UTC (`gh api`), as the page says.
* **n5, closed.** No queue row name left on the page (`grep` for the row names: none).
* **Line doc and codecs row.** `docs/lines/codecs.md` names the correction. `docs/codecs/README.md`'s row did not repeat
  M1's sentence ("nothing worse beyond A/A") and is unchanged: right.
* **PR 657** body names the correction at `585c0c96b`; still draft, base `claude/release-v0`.
* **Not run: `scripts/gate.sh`** (no wasm-pack or wasm32 target in this container, as both earlier rows found; the change
  is text only). Run instead on `585c0c96b`: `scripts/check_links.py` 3 unresolved, the same three as `claude/release-v0`;
  `comment_budget.sh` ok. No CI run fires on this commit (the branch's workflow did not trigger on a docs-only push).

## Nits (none blocks; no fix row)

* **n1.** The verdict paragraph's new sentence (the three faster cells) is added without the *Corrected* mark the two
  other corrections carry; it adds to a true sentence rather than replacing one, so `docs/adr/disk-access.md` §2's rule
  is not broken.
* **n2.** The line doc still says "its fix review next"; this review does not push to the branch (not its output), so
  the next writer on the line updates it.

## Owner (plain prose)

The corrections are in and right: the page now says the newer compiler is a few percent faster on three single-frame
measurements, slower nowhere, and still short of the rule's bar on every image set, so the decoders stay on the old
compiler. Every number was recomputed from the committed rows. Whether to adopt the newer compiler for its 6 KB smaller
download alone is still your call.
