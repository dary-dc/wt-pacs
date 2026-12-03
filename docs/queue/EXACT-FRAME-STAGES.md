state: done
started: 2026-12-03 11:26 UTC
heartbeat: 2026-12-03 11:50 UTC
by: wBAWgQnc
outputs: claude/exact-frame-stages 51066dac3 (lab/exact-stages: ?stages=1, run.mjs, summary.mjs and its test, rows, README §Result; docs/lines/client.md); no PR opened
## Resume
Done. The branch is lab only but for one word in client/viewer/head.js ("stages" added to its list of lab parameters). It opens no PR: this row's
output is rows and findings. If the tool should reach the release, a later row opens the PR after PR 450 (Amendment 8), with its review.
## Result
The exact frame's latency on dbts_b1, split by stage at stamps the client already takes (press, the view worker's ask,
the downloader's ask and last byte, dispatch, decode start and end, the paint, the label). Loopback, 10 loads x 3
presses at frames 25, 12, 48, a fresh browser context a load, every frame exact (measured): press 1 total 275.9 ms
(226-398), press 2 119.5 (85-139). Press 1 slower than both later presses in 9 of 10 loads (predicted >= 8, held).
The excess is the decode and check, 192.0 ms against 59.9 warm (+143 ms median a load); the paint shows none (~29 ms
each); the first ask's wire +13 ms (theory: an idle session's first transfer from quinn's 12 000 B window). Press 3's
page-to-controller 47.9 ms median, unpredicted (hypothesis: the view worker refilling its memory window after the jump).
Derived, not shown on a phone: the phone's C1 pressed once a load, so each press was cold; the cold decode x3.2 on its
40.4 ms gives ~130 ms, and with its >= 31 ms wire about 0.18-0.22 s, which fits the 216.5 ms. The phone cell's steps
are in lab/exact-stages/README.md. Mutants: 3 killed on summary.mjs. Gate --quick OK in 561 s (absence checks and
Firefox's nested workers skipped).
Fixtures and limits: one volume (dbts_b1, 50 frames, 10-bit, one dataset), view Q 8 G 8, three frames a load; one
4-core container, headless Chromium on SwiftShader, loopback; a host, not a phone.
In plain words: when you press Lossless the first time after opening a series, the browser decodes its first exact
frame with a decoder that has never run, and that first run is about three times slower than later ones (about 190
ms instead of 60 here). The phone was only ever timed on that first press, which most likely explains why it took
216 ms instead of the 80-130 predicted. Later presses on the same series are about half as long. A fix (warming the
exact decoder once when the series opens) is a product idea for a later row, with its cost of one more frame
downloaded and decoded per session. No owner decision now.
