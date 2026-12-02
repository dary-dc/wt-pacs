state: started
started: 2026-12-02 09:06 UTC
heartbeat: 2026-12-02 09:08 UTC
by: MeAYhEXW
outputs: (none yet; branch claude/demo-metrics from claude/eval-release)
## Resume
Design (09:40): branch claude/demo-metrics from claude/eval-release d15ef333c, worktree /home/user/dm.
`?metrics=1` shows a panel polled once a second through `view.metrics()` (View → controller, or ViewWorker → CALLS):
the controller counts per arrival (wire time stamped by the downloader, decode from stamps, paint from lastPaint.ms,
frames read from the cache) and asks `client.link()`: the downloader answers {kind:"link"} with the WebTransport
session's getStats() (rtt, bytesReceived, packetsLost/Sent) and the cache's count. No wire message. Next: build,
tests mutated, gate, time the fill interleaved against d15ef333c (metrics off, and on), PR, append -REVIEW row.
## Result
