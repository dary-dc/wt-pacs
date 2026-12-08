state: done
started: 2026-12-08 20:16 UTC
heartbeat: 2026-12-08 20:18 UTC
by: ce2b5pvg
outputs: findings in this file. Read: claude/host-first-run-fix cafc29796 (two commits on claude/release-v0 4c07d34da),
  claude/net-check d2fb4ddb1, docs/queue/HOST-FIRST-RUN-FIX.md and HOST-FIRST-RUN-FIX/ at claude/work-ledger 1bcd877c9,
  run 48146274843 (job 147760998700's log). Nothing built, no PR, nothing merged.
## Resume
Done. Claimed 25 min after HOST-FIRST-RUN-FIX's last push; nothing moved there since. No line doc written: the transport
line lives on claude/release-v0, where only gather rows push; the fix's branch already records itself there.
## Result
**No blocker. The fix meets its brief: B1 and B2 are closed, the choice (a) is the simpler and its reason holds.**
* **(a) against (b), checked in the code.** `client/view/controller.js` memoryWindow: VIEW_MEMORY = 256 * 2 ** 20, one byte a
  sample at 8 bits or in colour. usb_cine (docs/FIXTURES.md: 64 x 512^2, 8-bit) is 262 144 B a frame, a window of 1 024 frames
  against 64 (*derived*): the whole series fits, so judge()'s n and its read-backs of frames 32 and 63 are inside it. (b) would
  change check.mjs and the page for a check whose job is the path, as the fix says.
* **B2 closed, checked in the config.** deploy/nginx/wt-pacs.conf.template's `location = /` tests `$arg_series` before the
  list page's index.json test, so a named series always opens the viewer.
* **Rows re-read from the log** (gh api .../actions/jobs/147760998700/logs): run 48146274843 is a push of claude/net-check at
  d2fb4ddb1, success; all 40 check and probe lines of HOST-FIRST-RUN-FIX/net-check-48146274843.txt occur verbatim in the log;
  the region and image line is assembled from the provisioner's header (Region: centralus, Version: 20261129.29.1), as before;
  "net-check: 0 of 18 checks failed" and 18 "every frame complete, exact and drawn". Ranges re-derived equal the status file's:
  fill ts 2 958-3 206, wasm 3 420-4 040, ws 2 782-3 021 ms; first exact on screen ts 2 043-2 190, wasm 2 473-3 002, ws 1 962-2 268 ms.
* **Nothing leaks.** No address, dashed address or host name in the diff, the rows or the transport line's paragraph; the
  kernel line in the rows is the GitHub runner's, not the host's.
* **Nothing else reads the ask**: ask.json is read by lab/net-client/rounds.mjs and is net-check.yml's path filter, whose
  branch filter is claude/net-check alone, so merging the branch into claude/release-v0 fires no check there.
**Minor.** m1: deploy/README.md's setup block sets FIRST but not WHOLE; a reader who runs the two page checks without setting
it sends `?series=` empty, which nginx treats as absent and opens the list page: B2's timeout again. One line beside FIRST
(`WHOLE=usb_cine   # a series whose decoded frames fit the view's window: §The checks from outside`) would close it.
m2: the README names usb_cine as `$WHOLE` but its setup copies "the series, coded elsewhere"; a host without a series under
256 MiB decoded has no `$WHOLE`. Neither blocks: the check the fix changed (net-check) names its series in ask.json.
**For the coordinator**: claude/host-first-run-fix is reviewed and meant for the release; RELEASE-V0-GATHER-3 is already done,
so it waits for a gather row (and m1 is a one-line fix that row or a later one can carry).

**Fixtures and limits**: one GitHub-hosted run (centralus, SwiftShader), usb_cine only (lossy-sourced 512^2 8-bit ultrasound);
re-read, not re-run (the host is not reachable from this session). Nothing said of transport rates, T6, UDP 4434 or a phone.

**For the owner, in plain words**: the fix is right. The outside check now asks for the ultrasound clip, which fits whole in
the 256 MiB the viewer keeps, instead of the large DBT volume, which by design never does; I checked that arithmetic in the
code, and every line of the run's results against GitHub's own log: all 18 openings, over both WebTransport clients and the
WebSocket, got every frame exact. One small gap in the deploy guide: its setup lines never set the series name the check
uses, so someone copying them blindly would hit the old timeout; it is a one-line addition, not a reason to hold the fix.
