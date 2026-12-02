state: done
started: 2026-12-02 07:06 UTC
heartbeat: 2026-12-02 07:47 UTC
by: TrsL6N8Q
outputs: PR 453 reviewed (findings in its body) and merged --no-ff into claude/eval-release: f4357887 (merge),
  d15ef333 (docs/lines/client.md, release.md); probe and timing rows in docs/queue/WINDOW-REFETCH-DIAGNOSIS-REVIEW/;
  rows WINDOW-REFETCH-DECODING and -REVIEW appended
## Resume
Done. Nothing left.
## Result
* **No blocker; merged** on the tip holding PR 458 (one conflict, docs/lines/client.md, both sides kept). The new
  test fails with the tip's downloader.js. Seven of eight mutants caught (M1-M5, M7, M8 by window/downloader tests and
  the dispatch rig); **M6, the predecessor-in-hand clause, by none**.
* `scripts/gate.sh --quick` GATE OK in 674 s on the merged tree (skips by name: ingest build, numpy, GL, nginx,
  Firefox; --quick's rebuild and absence checks).
* **Timed again** (measured; the author's stand-in, 6 ABBA rounds, merged tree against the tip): 300 and 100 ms dwell
  identical; 50 ms forward 34 against 58 frames, ~0.71 against ~11.39 s waited, 0 against 4 failed. No slowdown.
* **Major, not a blocker**: a group **still decoding** when the want moves is asked again from its keyframe (16, 17
  twice on the probe; the parent alike, so older than PR 453). An uncommitted remedy (a wanted frame itself held
  counts as taken on) closes it with every test green: row WINDOW-REFETCH-DECODING. Minors m2 (ARCHITECTURE's rule
  omits a cache read) and m3 (a want unserved for 1.5 s on the probe) go with it.
* Fixtures: synthetic 1x1 frames, 50 a series, G = 8, W = 15, stand-in transport and decoders in node and headless
  Chromium; no coded series, no link, no phone; one 4-core container.

*For the owner:* the fix that stops the viewer re-asking the server for a group of frames still arriving is now in
the release. I broke it eight ways on purpose; seven were caught, and one small part of the rule has no test yet.
It changes nothing when the link keeps up, and when you scroll faster than the link it sends about 40 % fewer frames
and none fail. I also found a related case it does not cover: if the frames have arrived but are still decoding when
you jump, the group's first frames are asked for again (the old code did the same). A one-line remedy works in the
simulator; it is queued as its own row, with a review.
