state: done
started: 2026-12-21 21:17 UTC
heartbeat: 2026-12-21 21:40 UTC
by: ArAUUJEu
outputs: claude/app-shell-probe 737ec1e88, PR 584 (draft)

## Plan

Decided by the brief: extend `lab/devices/app-shell-probe/` on `claude/app-shell-probe` (pulled first) so one phone run
measures LOCAL-LINK-COST's §5 predictions (`claude/local-link-cost` at `dab24ea08`, after its fix) for every Android link;
the run is the phone session's; nothing timed is claimed from the desktop dry run.
1. A new page `links.html` (button "Local links, timed"), separate from the three isolation loads, so their rows keep
   their meaning. One ask protocol for every link: the page sends a text ask "<frames> <frameBytes> <messageBytes>
   <busyMs>", the app answers with binary; the existing echoes answer only ArrayBuffers and are unchanged.
2. Links: loopback WebSocket (64 KiB messages, as the relay), the app's scheme (`/frame/<bytes>`, one response a frame;
   `/held/` for S1t), the reply proxy idle and with the UI thread busy 10 ms before each frame, the message port, and
   the shared-buffer message where `WEB_MESSAGE_SHARED_ARRAY_BUFFER` is offered (needs androidx.webkit 1.19.0-alpha04).
3. Timing: the app stamps each frame's first write (`System.nanoTime`); the page maps it to its clock through
   `probeApp` (min-bracket offset, resynced each visit); CPU: the app process's `Process.getElapsedCpuTime` per visit
   (it holds WebView's browser side and network service); the renderer's is not readable from the app.
4. Simplest first: no new carrier in the product; W1r's read sizes are the network service's and not visible to app or
   page: the run sets its condition and names the net log as its source, unanswered otherwise.
Checked by: the build reproduced (both flavours, unit tests); `smoke.mjs` extended and run in desktop Chromium; new
tests mutated; README and `docs/lines/native.md` updated; the same draft PR.

## Protocol (fixed before any run, 2026-12-21)

Fixture: one Android phone, on charge, screen on, nothing else in front; `links.html` under `/dip/` (isolated). Rounds:
5. Each round visits the links in an order rotated by one per round (ws, scheme, proxy, proxy-busy, port, shared); a
visit is 40 frames of 262 144 B asked one per 0.94 s, then one fill of 130 frames (34 078 720 B) asked at once.
Per link: 200 paced frames, 5 fills. Frame time = the app's first write of the frame to the page's last byte of it
(scheme: the page's `fetch` start to the body's end, the band counting the request); fill = ask to last byte.
Verdict per link against §3's slow end (dab24ea08): median frame over it, or median fill over it, refutes;
under the fast end: the band's terms too slow, reported. WebSocket: frame 6.54 ms (§5 W1t: 7), fill 190 ms; scheme:
frame 2.78 ms, fill 246 ms; reply proxy idle: frame 0.87 ms, fill 74 ms; busy: frame up to 10.87 ms; port and
shared buffer: no band, reported only. S1t: 64 KiB seen before the 2 s pause, the rest only at the end; all 100 KiB
before the end refutes. p90 and the clock-sync bracket reported beside every median.

## Resume

2026-12-21 21:39 UTC: pushed 737ec1e88 (README, smoke rotation check, line doc); build, 8 unit tests, smoke green; 8 mutants caught; next: gate --quick, PR 584 body, done
2026-12-21 21:27 UTC: links page, app sources and smoke pushed (d8d66dc03); build and smoke green; next: mutations, README, line doc, PR
2026-12-21 21:19 UTC: plan and protocol pushed; next: the app and page changes on claude/app-shell-probe
2026-12-21 21:17 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: the app shell probe's checks extended to the local link cost study's predictions (PR 593 at `dab24ea08`), on `claude/app-shell-probe` (d8d66dc03, 737ec1e88), draft PR 584. Nothing run on a phone; no timed claim.
Built: *Local links, timed* (`page/links.js`, `Ask.kt`): every Android link (loopback WebSocket, the app's scheme one response a frame, reply proxy idle and behind a 10 ms UI-thread spin, message port, shared-buffer message where offered) at 262 144 B frames and a 34 MB fill; `/held/` for S1t; app-side write stamps mapped to the page's clock; the app process's CPU per visit (the renderer's is not readable).
Protocol fixed in §Protocol above before any run: 5 rounds, links rotated, 40 paced frames (940 ms) and one 130-frame fill a visit; medians against §3's slow ends.
Checked (measured, cloud, function only): both APKs build (JDK 21, Gradle 8.14.3, API 37); 8 unit tests pass; desktop smoke exit 0 with the links page shortened; 7 mutants caught (one only after the smoke gained a rotation check). Gate --quick stops at the WASM prerequisite, as on earlier rows (log in this folder).
Limits: androidx.webkit is now 1.19.0-alpha04 (the shared buffer needs it); the app's Kotlin ends of four links and the clock mapping run only on a phone; W1r's read sizes need a WebView net log outside the probe; iOS not probed.
Owner, in plain words: the test app can now time, on your phone in one 25-minute run, each way the page could get pictures from a native part of the app, and the run is set up in advance to say whether the study's predictions hold. It has not run yet: it waits for its review, then the phone session runs it. No decision asked.
