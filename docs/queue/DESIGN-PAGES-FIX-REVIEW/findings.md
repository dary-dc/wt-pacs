# DESIGN-PAGES-FIX-REVIEW: findings (for PRs 465 and 469)

A blind re-review by a session that wrote none of the pages, the review or the fix (`by: 4Bs5g4La`). These findings
belong in the PR bodies' §Re-review. The session's GitHub write (the body PATCH and the merge comment) was refused by
its permission layer, so they are kept here.

## PR 465, `docs/design/README.md` (`c7f1caf8a..0192fd8e0`)

* **R1 closed**: row 3 matches WINDOW-V0-TIMED at `e1f56458`: "J1 ... LTE 584 -> 2048 ms x3.51 ..., LOSS 1521 ->
  6981 ms x4.59" and "Verdict by §12.6's rule: refused".
* **R2 closed**: CACHE-BUILD-MINIMAL-REVIEW reads "No blocker; merged" and "no cell differs from the A/A"; its
  fixture is "200 x the contract's 160x160 16-bit HTJ2K frame".
* **R3 closed**: SIMPLIFY-BUILD-VIEW-REVIEW reads "The timed finding: not a blocker" and "B1: 16 files conflict ...".
  On the release, `viewer.js` still reads `q.get("view") ?? "page"`.
* **Rows 1 and 6**: row 6 matches WS-VS-WT-CELLS: "CLEAN (90 Mbit/s, 2 ms): fill W/T 1.046 tie". Row 1's
  FIT-SWITCH is still blocked, with no PR. Every permalink resolves.
* **Minor, fixed after the merge (`86f19817d`)**: row 3's "the fix under review". PR 468 merged at 15:26.
* **Minor, left**: "the cache's three open parts" stays under next week's questions; only their phone halves are next
  week's.

## PR 469, `delivery.md`, `client.md`, `wire.md` (`686dd95d2..a0083616e`)

**wire.md: W1-W4 closed.**

* **W1**: `ARCHITECTURE.md` L1400-1401, "In a browser the dial was 3.0 round trips and is 2.1–2.5 with early
  SETTINGS".
* **W2**: `av1/README.md`, "(0.51–0.77)".
* **W3**: `ask-during-a-fill.md` L130-131, "+45 ms (strict +54) ... +14 ms (round-paired only)".
* **W4**: `disk-access.md` §5, "Three hosts, three answers".
* The new WS-VS-WT-CELLS lines match its status file.

**delivery.md: D1-D4 closed.**

* **D1**: Amendment 3's rule, then the build's "One level per series".
* **D2**: link profiles §5, "*G*_V 77, *G*_R 97, *G*\* 357".
* **D3**: link profiles §5 is the one source; its LTE row reads "V 6.9 · E 31.8".
* **D4**: "A hardware decoder hands the browser an image, not samples", with cell 4.

**client.md: C1-C6 closed.**

* **C1**: the permalink `2bc18d9f0` resolves (25 rows).
* **C2**: WINDOW-V0-TIMED's ×3.51 / ×4.59, ×0.73 / ×0.57 and J2 all match.
* **C3**: the CACHE-INV-* rows are due 12-03 04:00.
* **C4, C5**: they match §12.3.
* **C6**: it matches the diagnosis at `2bc18d9f0`.

Every nit the fix says it took checks out. Every permalink resolves.

**Minors, fixed after the merge (`86f19817d`)**:

* **client.md L88**: it still called the ×1.26 cloud fill "SIMPLIFY-BUILD-VIEW-REVIEW's call or the owner's".
  That review had already judged it not a blocker.
* **Stale after the pages' 15:10 state**: PR 468 merged at 15:26 and the swap was refused (PR 472). PR 471
  merged at 16:16.
* **Section pointers**:
  * The dial is in §The session open (the native client's in §Other clients).
  * "0.08 at 600" is in link profiles §2.
  * The glass is in `frame-integrity` §4.
  * "~83" is in `phone-decode-route` §4, which does not say 11-22.

**Nits left**:

* The timed cells' fixtures `dbts_b1-q8-g8` and `dbts_c1-q8-g8-cut` are unnamed (wire §5, client L138).
* ×0.73 is LTE and ×0.57 is LOSS; the page does not say which.
* "stand-in" names two rigs.
* "full size" is the source's "all-sample".
* Two lines run past the wrap.

## Verdict and merge

No blocker. Both PRs merged `--no-ff` into `claude/eval-release`: PR 465 as `6a55ed45b`, then PR 469 as `7506d6988`;
the minors went in as `86f19817d`. GitHub shows both PRs merged. The `docs/lines/release.md` conflicts keep both
sides.

`scripts/gate.sh --quick` was **OK in 729 s** on the identical merged tree. Its prerequisites, run first: wasm-pack
from npm, the transport WASM build, `fetch_openjph.sh`, `fetch_xxh3.sh`. Its named skips: numpy and the ingest
build, the stacks end to end, the cross-codec arm and Firefox, nginx. On the tip, `check_links` reports 0
unresolved.

Fixtures and limits: a reading review; nothing measured. The fixtures are each page's own.
