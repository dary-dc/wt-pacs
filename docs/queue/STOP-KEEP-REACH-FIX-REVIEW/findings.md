# STOP-KEEP-REACH-FIX-REVIEW: findings (2026-12-22)

Blind review of `claude/stop-keep-reach` `a50e1e4c8` (draft PR 664 into `claude/jump-wait`) against STOP-KEEP-REACH-FIX's
brief, `docs/queue/STOP-KEEP-REACH-REVIEW/findings.md` and §Reviews of `docs/queue-measure-2026-12-22.md`. The reviewer wrote
none of the work.

## What was checked, and held

* **B1, the downloader without the call.** `git diff c795c2248 a50e1e4c8 -- client/transport/downloader.js` is byte for byte
  `lab/jump-stop-viewer/no-stop.patch` (the two lines of the `stopFrames` call and its comment). `keepReach()` is gone
  (inlined back: no difference left from `c795c2248`); `waitedOn` keeps its other caller (`serveKeep`'s priority), so nothing
  is left dead in the downloader. The session's `stopFrames` (`client/transport/ts/frame-session.ts`, built `session.js`) and
  `client/contract/clauses.ts` are unchanged, as the brief says.
* **The tests removed test only the stop.** `downloader.test.mjs` on `a50e1e4c8` is byte-identical to `4bb4789f9~1` (before
  the stop). The three removed tests each assert `stopFrames`' predicate; the one other check among them (the jump's head
  asked) is held by `heldFramesEndARun` (line 650) and `aHeadPastTheRunsNextIsAsked` (line 693).
  *Measured* here: the branch's tests green (downloader, consumer, cache with the committed `wasm/built`, so the keep-ahead
  tests ran; controller 77/77, window, voi, the viewer's); the mutant direction for a removal — `c1f4a5123`'s test file run
  against `a50e1e4c8`'s downloader — fails exactly the three removed tests ("3 failed"), so the call is really gone.
* **Nothing else changed.** `c1f4a5123..a50e1e4c8` touches seven files: the two above and five docs (the page, design T3 and
  its Open line, `docs/CLIENTS.md`, `docs/WIRE.md`, the transport line). CLIENTS and WIRE are not named by the brief but
  each said the downloader calls the stop, which became false: they had to follow. Comment budget ok.
* **The page's correction in place.** §8's *What lands* is rewritten with a dated *Corrected 2026-12-22* clause quoting
  the retracted words, as `docs/adr/disk-access.md` §2 models; the change paragraph names `1c52edcab` and that the cap went
  with the call; the plain-words paragraph follows. Design T3 gives the rule's outcome (+328 ms, +4 of 16, *measured*)
  before the reading (22/48 vs 24/48, *derived*), matching the first review's recomputation.
* **m2** closed: the line doc gives §8's outcome first (worse beyond the A/A gap), the derived reading second. **m1**
  closes with B1 (the test is gone with the call).
* PR 664's owner line ("Nothing asked … this branch removes the call") and PR 632's (updated 12-22, "not proposed", PR 664
  removes the call) read by `gh api`.
* Gate: `scripts/gate.sh --quick --no-browser --brief` stops at its prerequisites in this container (no
  `client/transport/wasm/pkg`; nothing installed, by the procedure): `gate.log`. No CI check run on `a50e1e4c8`.

## Notes (none blocks)

* **n1.** The line doc drops the owner's choice on PR 632's second commit (`d6959ad1c`, late arrivals stopped too) and the
  WASM client's stop. That follows (both extend a stop no longer called) but was not measured on the viewer; a word, not a fix.
* **n2.** `docs/WIRE.md` now says the WASM client "cannot" stop such a stream where it said "does not": it has no such
  method, so true as read; "has no such stop" would be plainer.

## Verdict

No blocker. Line doc updated on the branch (`f22af802d`, docs only). Ready to merge: `claude/stop-keep-reach`, `f22af802d`
(not merged).
