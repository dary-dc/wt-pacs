# DEMO-METRICS-REVIEW: findings on PR 470

A blind review by a session that wrote none of PR 470, of `cb5cd3abe` (`claude/demo-metrics`) against
`claude/eval-release` at `5d0d454cc` (the tip on 2026-12-02 15:30 UTC, PR 468 merged). **Verdict: not merged; two
blockers, fix loop started** (DEMO-METRICS-FIX, then DEMO-METRICS-FIX-REVIEW). These findings were meant for PR 470's
body; this session's edit of the body was refused by its permission layer, so they live here and the fix copies them
there.

## Verified (measured, this container, Node 22)

* The five unit files pass on the branch: cache, consumer, downloader, controller 49/49, screen.
* Three mutants re-run, each caught: the wire time taken from the ask alone (`downloader.test.mjs`, 41 and 83 ms);
  the Mbit/s without its ×8 (`screen.test.mjs`); a cache read not counted (`controller.test.mjs`, 48/49).
* `scripts/comment_budget.sh`: ok. No wire message: `session.ts` `link()` only reads `getStats`.
* `cache.count()` counts each frame once: `listed`, `pending` and `memory` are disjoint at every await (read, `cache.js`).

## Blockers

* **B1. The PR does not merge onto the release.** `git merge --no-ff origin/claude/demo-metrics` on `5d0d454cc`
  conflicts in eight files: `client/README.md`, `client/transport/cache.js`, `cache.test.mjs`, `consumer.js`,
  `downloader.js`, `downloader.test.mjs`, `client/viewer/check.mjs`, `docs/lines/client.md`. The gate on the merged
  tree cannot run. Fix: merge `claude/eval-release` into `claude/demo-metrics` (no force-push), resolve, full gate.
* **B2. One concept, one name (`CLAUDE.md`), against what the release now carries.** The tip already counts
  `arrivals` (`bytes`, `frames`) in `downloader.js` and the consumer's `cached` (`ahead`, `decoded`, `waitingPeak`,
  from the `cached` message), and the cache has `drop()` (keep-ahead, `?window=v0`). The PR adds `bytesIn` and
  `count()` beside them. Fix: one counter of bytes in (the panel says whether payload or envelope bytes), one count of
  frames cached, from what the tip has where it fits. Under `?window=v0` the panel's *ahead* says whether it counts
  frames decoded ahead, kept ahead in the cache, or both: today it walks `store.has`, decoded frames only, so
  keep-ahead's cached frames are not in it.
  **And its timing:** the parent `d15ef333c` is no longer the parent. Re-time after the merge, interleaved against the
  new parent, both views, and once with `?window=v0` (`lab/demo-metrics/fill.sh`); a slowdown blocks.

## Major

* **M1. The loss shown is not the frames' direction.** The W3C WebTransport draft
  (https://www.w3.org/TR/webtransport/, `WebTransportConnectionStats`), verbatim: `packetsLost`, "The number of
  packets lost on the underlying connection (does not monotonically increase, because packets that are declared lost
  can subsequently be received)."; `packetsSent`, "The number of packets sent on the underlying connection, including
  those that are determined to have been lost."; `smoothedRtt`, "The smoothed round-trip time (RTT) currently observed
  on the connection, as defined in [RFC9002] Section 5.3." QUIC declares a packet lost on its sender's side (RFC 9002),
  so the client's count is the loss of what the client sends: its asks and acknowledgements. **Theory, not measured:**
  the downlink, where the frames travel, loses packets this counter does not see. The panel's "lost X of Y sent" is
  truthful; the two READMEs' "the round trip and loss where the browser counts them" reads as the link's loss. Fix:
  both READMEs say *loss of the client's sent packets (asks and acks), not the frames' direction*; the panel text stays.

## Minor

* **m1.** `pollMetrics` (`viewer.js`) stops for good, with an unhandled rejection, if one `view.metrics()` rejects.
  Catch it, show the error in the panel, keep polling.
* **m2 (checked, no change).** `wireMs` from the later of the ask and the previous frame's last byte is a frame's
  share of a serial wire; with frames interleaved on parallel streams it is the time since any frame's last byte, as
  `client/README.md` says. Accepted as documented.

## Fixtures and limits

Code reading and Node unit tests only; no browser run and no timing by this review (the merged tree does not exist
yet). The PR's own timing: synthetic 200-frame HTJ2K `grey-16`, loopback, headless Chromium 158, a 4-core cloud host;
no phone, no real link.

## For the owner, in plain words

The live panel is sound and its tests catch the breakages tried. It cannot go in as it is because the release moved
under it this morning: the cache and window work merged first, and they already count the bytes coming in and the
frames cached. The panel must use those counts rather than add its own, and then be timed again against today's
release. One wording fix: the "loss" a browser reports is the loss of the few small packets the phone sends (its
requests and acknowledgements), not of the image data coming down, so the docs must not call it the link's loss.
