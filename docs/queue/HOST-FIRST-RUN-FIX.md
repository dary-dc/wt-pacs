state: done
started: 2026-12-08 19:46 UTC
heartbeat: 2026-12-08 19:51 UTC
by: g3uA7Cih
outputs: claude/host-first-run-fix cafc29796 (from claude/release-v0 4c07d34da: lab/net-client/ask.json, deploy/README.md
  §The checks from outside, docs/lines/transport.md); claude/net-check d2fb4ddb1 (ask.json only); net-check run 48146274843,
  its rows in docs/queue/HOST-FIRST-RUN-FIX/net-check-48146274843.txt. No PR, nothing merged.
## Resume
Done. For HOST-FIRST-RUN-FIX-REVIEW: the branch is two commits on claude/release-v0 4c07d34da; the run's log is
gh api repos/dary-dc/wt-pacs/actions/jobs/147760998700/logs. Gate not run (a JSON ask and documents only; the comment budget ok);
no test reads ask.json or the README's check lines (searched scripts/ and .github/).
## Result
**The choice: (a), the ask names a series inside the window**, not (b), the check judging a windowed fill. Why (a) is the
simpler: judge() in client/viewer/check.mjs also reads back frames n/2 and n-1, checks the strip's and the metrics' counts
against n and the page picks the frames it reads back; teaching it the window touches the page and the check together, for a
check whose job is the link, not the window (the window has its own tests). (a) changes one JSON value and two README lines.
* lab/net-client/ask.json: series null -> "usb_cine" (64 x 512^2, 8-bit, 16 MiB decoded, docs/FIXTURES.md), six rounds.
  B2 is closed with it: a named series never lands on the list page.
* deploy/README.md §The checks from outside: the two page checks ask `?series=$WHOLE`, a series whose decoded frames all fit
  the view's 256 MiB window (memoryWindow), usb_cine named as one, dbts_b1's 15 of 50 named as the window's by design.
* **Re-run, measured** (run 48146274843, claude/net-check d2fb4ddb1, one GitHub-hosted runner, Azure centralus, TCP connect
  about 143 ms to the host, headless Chromium on SwiftShader): **0 of 18 checks failed**; 6 rounds x ts/wasm/ws, every one
  64/64 received, 64 exact, routes htj2k 64, readbacks 0, 32, 63 at worst |delta| 0. Fill: ts 2 958-3 206 ms, wasm 3 420-4 040,
  ws 2 782-3 021; first exact on screen: ts 2 043-2 190, wasm 2 473-3 002, ws 1 962-2 268 (rows in the file above).
  These are not a transport comparison: one runner, one small series, software GL, arms in rotated order but one region;
  the host's 50 Mbit/s is not approached (16 MiB coded far less, in about 3 s). UDP 4434 (the exact server) not exercised.
* Not checked: dbts_b1-q8-g8 (FIRST) under any decoder; the review's M2 (the kernel job's copy) is the coordinator's.

Fixtures and limits: usb_cine only (lossy-sourced ultrasound, 512^2, 8-bit); one run, one region, one host (2 vCPU, about
1 GB); nothing claimed about rates, T6 or a phone.

**For the owner, in plain words**: the test was asking the viewer for something it is designed not to do (keep a whole DBT
volume of 850 MB in memory), so it failed on a page that worked. It now opens the ultrasound clip, which fits whole; over
the real internet, from GitHub's machine to your host, all 18 openings got every one of the 64 frames exact, by both
WebTransport clients and the WebSocket, the whole clip in about 3 to 4 seconds. The host and its ports are proven; the next
step is numbers that mean something about transport, which need bigger series or slower links than this.
