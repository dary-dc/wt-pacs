# ENGINE-FIXES-FOR-THE-APP, reviewed blind (2026-12-25)

Reviewed by a session that wrote none of the work, against the brief, §Reviews and the row's page
(`docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md`), at `claude/engine-fixes-for-the-app` `9ae84c806` (draft PR 897).

## Checked

* **Page before the counted run** (read from git and GitHub's API): protocol `704f6ae56` committed 15:49:10 UTC, setup
  run 51809960758 created 15:51:00 at `eb49102a6`; amendment `ab3bdeea4` committed 16:18:27, counted run 51813380560
  created 16:18:39 at `c6e40c2bc`, both jobs 16:18:42 to 16:39:53. The setup run is reported and not counted, as the page says.
* **The rows are what the page says**: `mac-paint-steps.sh` shuffles the 6 loads of each round with `random.Random(1224 + round)`;
  3 routes × 2 arms × 3 rounds on each of `macos-15` and `macos-26`, 18 rows each in `held.jsonl`, no VOID.
* **Recomputed**: `steps_table.py held.jsonl server.log` on each image's committed rows reproduces `steps.txt` byte for
  byte. Every number in the Results table and text is in those lines: M-app 0.12–0.48 s (15) and 0.12–0.74 s (26), M-net
  0.12–0.38 s and 0.12–0.23 s, Safari 15.04–15.40 s and 15.03–15.54 s, 2 of 7 steps every Safari round, the last
  frame 12.35–16.56 s after the last step, two macOS 26 M-app `500ms` rounds at 6 of 7. `versions.txt` gives the WebKit builds quoted.
* **Outcome rule as pre-registered**: both app routes Pass on both images while Safari Fails on each, so "item 1 waits" is
  the outcome the page named in advance.
* **The workflow** (§Rules, *CI machines*): new file, push to its own branch only, `contents: read`, no secret, actions
  pinned by commit, no existing workflow changed. The diff touches only `lab/devices/features-probe/`,
  `lab/devices/mac-shell-probe/`, the workflow, its rows and one line of `docs/lines/native.md`.
* **The list covers the brief**: PR 796 (1), the restore (2), the stall and `recycleAtBytes` (4), the start-loss re-dial (5),
  `safari-*` and `where-safari-holds-the-asks.md` (4, 9), the oldest WebView (10). Each verdict follows from its row's evidence.
* **Arms at their best**: the same viewer, preset and bound on every route. On macOS 15 the app routes ran on the page's
  WebSocket (no WebTransport in that WebKit); that is not what separates them, since Safari's hold shows over the
  WebSocket too (`docs/client/evidence/where-safari-holds-the-asks.md`, row `ws-500ms`, 15.06–15.54 s).
* **Gate**, on a scratch merge onto `claude/release-v0` `bbf271030` (no conflict): stops at its prerequisites here (no
  WASM client; the container has no wasm32 target and nothing is installed), `gate.log`. Run by hand: comment budget ok,
  links show the base's same 3 unresolved, shell and Python syntax ok. **The line-doc size step fails** (m1). CI did not run on PR 897.

## Blockers

None.

## Minors (for the gathering row; no fix row)

* **m1** `docs/lines/native.md` on the merged tree is 12 577 bytes, over 12 288: the release's is 12 282 and the branch adds one
  line of about 300. The branch alone is 12 125, which is what its Result quoted. Trim it when it is merged (shorten the added line or fold an older one).
* **m2** The page's times: the amendment's heading says 16:25 UTC and the Results 16:28–16:40, while the commit is 16:18:27 and the run
  16:18:39–16:39:53. The order holds by the commits; only the stamps are wrong.
* **m3** "*Measured* (each load's process list)": `procs-*.txt` is a `ps -axo comm` set taken while Safari's processes still run
  in the background. That the app's GPU process is the system WebKit's is *derived*: that process shows only in app loads.
* **m4** The verdict's macOS 15 line should say that the app ran on the WebSocket there, and cite the Safari `ws-500ms` hold for
  why that does not explain the difference.
* **m5** Item 1's cell, "That run holds: PR 796 goes on for the app", reads as a result. It means "if that run holds".
* **m6** `ios-shell.md`'s iOS 27.2 WebKit `8625.2.8.10.7` and `probe.md`'s 1.87 s are on `claude/ios-page-threads-run` and
  `claude/app-features-by-route`, not in the release. The page should name those branches.

ready to merge: claude/engine-fixes-for-the-app, 9ae84c806 (m1 trimmed at the merge; not merged by this row, as its brief says)

## For the owner, in plain words

I checked the other session's work. It wrote its plan down before the test, the test did what the plan said, and
I get the same numbers from the saved raw data. The main finding holds. On GitHub's test Macs, Safari freezes our
viewer for about 15 seconds every time. Our viewer inside a Mac app's own web view never froze. So the Safari-only
fix can wait until the iPhone 27 simulator test says otherwise. A few small things need tidying (two wrong
timestamps, some labels and pointers). One of them must be done when the work is merged: the native line's notes file
goes 289 bytes over its size limit.
