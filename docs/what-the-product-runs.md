# What the product's code runs

**Question (the owner, 2026-12-25).** Unused mechanisms keep turning up after several simplification studies: are the
studies doing their job, and how entangled is the code? Every study so far searched the text. This one runs the product
and looks at what executes.

**Decides** what share of what we ship the product really runs, and what stops a finding from waiting again.

**Outcomes and what each leads to.**

* Most lines of `client/`, `server/src` and `common/` run on the reader's and the operator's paths, the rest is error
  handling: the studies did their job; the guard (§Guard) is enough.
* A large share is a second way, a lab arm or dead: the fix rows (§Fix rows) remove them, and the guard stops new ones.

**Prediction (theory, before any run):** under half of `server/src`'s lines run on the deploy's paths (the planner's lab
arms, io_uring's fallback, the relay and HTTP/3 pieces are reached only by flags the deploy does not set); about 60–70 %
of the page's JavaScript runs. *Refuted* if `server/src` runs over 70 %, or the page under 40 %.

## Pre-registered (2026-12-25, before the first counted run)

**Fixtures.** The contract's 16-bit grey HTJ2K frame (`client/contract/frames/grey-16.j2c`) three times, as
`client/viewer/run_check.sh` builds it; and a synthetic 12-bit ultrasound-like set, 24 frames of 256 × 192 (a
gradient and a moving disc), ingested by `scripts/demo-series.sh` into its exact HTJ2K series, its level series and its
AV1 view at Q 8 G 8 paired with the exact one. *Limits:* no real study; one size; no colour series; no DBT stack; the AV1
view's frames are small, so WebCodecs and dav1d each decode a picture far under a real one.

**Builds.** The server built with `-C instrument-coverage` (rustc's source-based coverage, its LLVM tools), counters
mapped so a killed server keeps them (`-runtime-counter-relocation`, `LLVM_PROFILE_FILE=%c…`). The page under V8's
precise block coverage in headless Chromium, every page and every worker (`lab/coverage/browser-coverage.cjs`), read
off the page's own files as served. Tests and lab pages are excluded from the totals, never from the run.

**Visits**, each run once, interleaving nothing (coverage, not time):

1. *The viewer's page check as the gate runs it*: `client/viewer/run_check.sh` whole: both clients, a cine, on demand,
   the strip, the phone widths, a page left, the cache across tabs, the level preview, a finger, several series, the
   WebSocket fallback. It runs with `?check=1`, whose own code is named as such.
2. *A reader's visit* (`lab/coverage/visit.mjs`), no `check` parameter, the server as the deploy starts it
   (`deploy/server-start.sh` with `EVERY_SERIES`: `--root` from `scripts/series-root.sh`, `--websocket`, client `ts`), on
   each series of the synthetic set: open; ten wheel steps and five arrow steps; a jump by the slider to the end and to the
   middle; play two seconds and stop; a window drag, a pan, a zoom, `r h v i 0`; on the AV1 view, `l` lossless and back;
   another tab in front for three seconds and back; the server killed and started again on its port (a lost
   connection); the same series with `WebTransport` removed, over the WebSocket; `?preset=on-demand` stepped; a series
   the host does not have (`?series=` an unknown id).

**Classes**, for each function or branch never run: *error handling* (what triggers it), *another browser or system*
(named), *a lab arm* (the flag that reaches it), *a second way* (of something the product does another way), *dead*
(nothing reaches it). *Not reached by the visits* is not a class: such code is read and put in one of the five.

**Checked by:** a function known to run and one known not to, shown right by each tool; ten "dead" verdicts attacked by
hand.
