# QUIET-WIFI-PAGE-KEEPS-ASKS-REVIEW: blind review of `claude/quiet-wifi-page-keeps-asks` at `c63ecd139` (PR 979)

Reviewer wrote none of the work (row's `by:` mJmBeJp9, this session nS8xu5Jy). 2026-12-26.

## Code (`client/transport/downloader.js`, its test)
* `resume` loops while anything is owed; `tries` now bounds only an idle re-dial (`idle && n < tries`) and the first dial.
  `redials` and the failure path are gone; `redialledAt` spaces dials `redialMs` apart and is reset by `arrived`. Read
  against `live`, `toWire`, `fail`, `addToFill`, `serveKeep`: fills on the wire stay in `wanted`, so `anythingOwed` covers them.
* Tests rerun: `node client/transport/downloader.test.mjs` 17 of 17 runs pass, `node --test` 6 of 7 (the first, cold, run
  failed once with its output not kept; not reproduced in 24 more runs). The new tests time windows of 100–400 ms.
* Mutants redone, each killed: (1) owed frames failed once the tries are spent → 3 checks fail; (2) the wait only after a
  failed dial → "76 dials" in 400 ms; (3) `redialledAt` kept across a frame → "after a frame, the re-dial is at once" fails.
* Simpler form: option 1 (stay owed, wait for a network event) has nothing to wake it at a Wi-Fi gone silent with no event;
  option 2 as built removes a counter and a failure path. No simpler form found.
* Dead network: nothing ends the wait; dials go on 1 s apart (the browser's throttle slows them) while the page is open.
  Stated in the evidence's plain-prose paragraph and the row's Result.

## Measurement (`a-frame-lost-in-an-outage.md` §Owed past the re-dials)
* Protocol `85aae7fb3` (08:14) before the counted run 51922837107 at `9416ca18a` (08:37); the protocol text unchanged after.
* Arms interleaved: the 60 tries' order equals the seed-20261226 plan, 15 rounds of 4 (`tries.jsonl` header).
* Recomputed from `tries.jsonl` independently of `pages.py`: read fix 13/0, read release 13/6, fill fix 12/0, fill release
  13/10 (10 with no result, "not done in 120 s"); dials a fix try 6–11, median 10; waits match the table.
* **Minor**: voids are **9** of 60, not 10 (tries 32–40: rounds 8 and 9 whole, counted from 0, and the first of round 10);
  13+13+12+13 = 51. The page's "10 of 60" and the row's Result say 10.
* Claims stay inside the fixtures (emulator, one runner, behaviour only). Release arm is the release `2c2fc1849`, the branch's base.

## Merged tree
`claude/release-v0` (`2c2fc1849`) + `c63ecd139` --no-ff merges clean. `scripts/gate.sh --quick --no-browser` stops at its
prerequisites (no WASM client here; log beside this file). Run by hand there: comment budget ok; link check 3 unresolved,
all outside this change; line docs within 12 288 bytes; downloader, consumer and cache node tests pass. CI did not run.

ready to merge: claude/quiet-wifi-page-keeps-asks, c63ecd139
