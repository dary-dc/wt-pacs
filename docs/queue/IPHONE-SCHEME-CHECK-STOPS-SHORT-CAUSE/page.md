# Why the scheme's check fill stops short on the iOS 27.2 simulator

The row's plan is its brief (`docs/queue-measure-2026-12-22.md` §Briefs). Behaviour only; no iPhone's time. Read at
`claude/iphone-named-buffer-link` `3081a97d01` (PR 1080).

## 1. The logs of the stalled visits (*measured*, read 2026-12-28)

Fixtures: the runs' own artifacts, fetched 12-28 (they expire 2027-03-27): run 52171714477 `named-buffer-link-ios27`
(artifact 18002587687), run 52184825008 `named-buffer-link-ios27` (18006467855), run 52178820880
`named-buffer-link-review-ios27` (18005725996). Each holds `host/relay.log` (one line per relay event, Unix seconds) and
`rows.jsonl`; `host/server.log` is empty in all three (the server logs nothing at its default level). A visit's window is
its first shell event (`native.events[0]`) plus its `seconds`. Limits: the relay logs a frame from the server only once
the whole envelope is read, and logs "to the page" once the WebSocket write is flushed; nothing on the runner's CPU, the
carrier's (Swift) side, the page's own send times or the server's writes was recorded.

What the check is: `lab/viewer/hooks.js` gives the check's fill **60 s** from the page's run (`giveUp`), then judges what
it has; "stopped short" is a fill not done in 60 s, not a halt. The page closes a session when no byte has come for
`stallMs` 3 s, the wait doubling at each silent re-dial (`client/transport/downloader.js` `watch`, `lost`, `resume`).

| visit | received | sessions | what the relay saw |
| --- | --- | --- | --- |
| 52171714477 round 2, check-scheme | 28 of 56 | 6 | s15 fill: 16 frames in 11 s, then silent 3.5 s, closed. **s16: the page's four asks reached the relay 12.86 s after the session opened, in the same millisecond as its close**; s17 opened at 26.6 s while s16 was still open, its asks came 3.0 s late and the server sent nothing in 9.1 s; s18 one frame each 1.5 to 2.5 s; s19's asks 5.2 s late |
| 52184825008 round 1, check-scheme | 22 of 56 | 9 | the fill sent frame 0 and then nothing for 3.2 s; every later session got its asks within 0.5 s, and the server's longest silence in each was 2.6 to 6.0 s; eight of the nine closed on it (the ninth was open at the 60 s) |
| 52178820880, check-buffer-slow (one buffer) | 18 of 56 | 7 | the server's silences 3.4 to 11.5 s, asks within 2.2 s |

The relay forwarded what it got at once: frame from the server to "to the page" took a median 6 to 8 ms in all three runs;
in the two stalled scheme visits at most 0.52 s (one frame). So **in every stalled visit the bytes were late upstream of
the relay**: the server's frames came seconds apart where a healthy fill on the same runner carried 56 frames in about
3 s (52171714477, session 14). The ws arm shows the same silences without stopping short: round 1's check-ws in
52171714477 closed two sessions on them (3.1 s, 3.8 s) and then had 15.7 s between two whole frames on a session that
still moved bytes. **The scheme alone also shows asks held between the page and the relay** (s16, s17, s19 above): a cost
the page's own WebSocket does not have.

*Derived:* two causes compound. (a) The server-to-relay leg goes quiet for seconds at a time on the runner, on every arm.
(b) On the scheme, the page's asks of a new session can wait seconds before the carrier sends them, and a session whose
asks wait is silent by the page's rule, so it is closed and re-dialled; each re-dial re-asks and starts its frames over.
Not settled from the logs: whether (a) is the server, the loopback path (losses) or the runner's CPU; whether (b) waits in
WebKit (before the scheme handler starts the `up` task) or in the carrier. A CI job with those stamps decides (§2).

## 2. The run with stamps (*measured*, 2026-12-28)

Protocol, results and verdict: `docs/app/evidence/scheme-check-stops-short.md` on `claude/iphone-scheme-check-stall`
(protocol `ac7176ed6`, run 52192452484 at `f63dc6a3f`, results `01ec13a03`; draft PR 1084 into
`claude/iphone-named-buffer-link`). Three scheme check visits, two short (21 and 18 of 56). Asks on time (182 `up`
within 4 ms of the page); 0 packets lost; the runner at 164 to 281 % of its 3 cores; the server's bytes about 0.2 MB/s in
the slow sessions, while the relay holds each 1.2 MB frame until it is whole, so the page's 3 s rule closes sessions that
are moving and starts frames over. Fix row RELAY-BYTES-AS-THEY-LAND and its review appended. A second run of the job
(52195231955, from the commit that took the page's stamp out) was not waited on and is not read.
