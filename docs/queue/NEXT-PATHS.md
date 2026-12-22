state: done
started: 2026-12-22 22:09 UTC
heartbeat: 2026-12-22 22:17 UTC
by: YgaMv1ca
outputs: claude/work-ledger: docs/queue/NEXT-PATHS/page.md 76a32e791; rows cb8ce4ceb; line doc 1fd8bcf17

## Resume

2026-12-22 22:16 UTC: page.md pushed at 76a32e791 (claude/work-ledger); next: append FRAMES-OVER-HTTP3-DESIGN, FIRST-VISIT-ROUND-TRIPS, ON-DEMAND-FROM-KEPT + reviews to docs/queue-measure-2026-12-22.md, then ledger.py done
2026-12-22 22:13 UTC: docs survey back (40 paths); queue-results survey running; next: verify quotes, write docs/queue/NEXT-PATHS/page.md on claude/work-ledger, append three rows+reviews
2026-12-22 22:10 UTC: claimed 22:10; surveying line docs (release-v0 524e57ed0) and queue results for shelved/next-release/owed paths; next: write docs/queue/NEXT-PATHS/page.md on claude/work-ledger, then append three rows+reviews to docs/queue-measure-2026-12-22.md
2026-12-22 22:09 UTC: claimed. Next: the brief.

## Result

Done: `docs/queue/NEXT-PATHS/page.md` on `claude/work-ledger` (76a32e791); a reading at `claude/release-v0` 524e57ed0, the ledger and `claude/http3-switch-emulated` 77730d9ae; nothing run.
One list of 19 paths by gain over cost (judgement), each with what is known (quoted, labelled), its one deciding question, the cheapest answer and the gain; 15 refuted or withdrawn paths in one line each with their refutation.
Revived on a new fact only: frames over HTTP/3 `GET` on our own server. The emulator run of 12-22 (behaviour only, a quinn stand-in) moved the fetch through 20 of 20 switches while WebTransport died; nginx's refusal (12-21) was nginx's, not the path's.
Already queued, not repeated: the video element, the WebSocket fallback, a WebSocket on fast links, one downloader, the pacer and start window, disk at scale, dav1d on need, HTTP/3 and HTTP/2 fills under loss.
Firm no for the next release without a new fact: prefix-then-rest (blocked upstream), tiles (failed their rule), 0-RTT and Careful Resume, keeping late arrivals, the colour view as written.
Appended to `docs/queue-measure-2026-12-22.md` (cb8ce4ceb), each with its review: FRAMES-OVER-HTTP3-DESIGN (after NEXT-PATHS-REVIEW), FIRST-VISIT-ROUND-TRIPS, ON-DEMAND-FROM-KEPT. None needs a phone or the lab host.
Fixtures and limits: documents only. Every number is its source's, on that source's fixtures (the lab host's path, one emulator, S40's rig, the relay, headless Chromium, one phone). The gains do not add up, and none is a phone reader's wait.
In plain words: the paths put aside were sorted. One stands out because of today's finding. On Android, an ordinary HTTP/3 download keeps going when Wi-Fi drops, while our session dies and the reader waits 1.6–2.7 s. It is also never slower on the lab path. It would mean a second way of sending frames, so the next row is a design with a CI test, not a build. The page host can now speak HTTP/3, which should save about one round trip on every step of a first visit (measured before on a rig); a row checks that on the release. Your idea for fast scrolling from kept copies gets a timed test.
Owner: whether a GET path beside WebTransport may be designed at all (the row waits for NEXT-PATHS-REVIEW).
