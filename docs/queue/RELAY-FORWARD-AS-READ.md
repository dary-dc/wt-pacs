state: done
started: 2026-12-26 18:17 UTC
heartbeat: 2026-12-26 19:02 UTC
by: 46BDBmVq
outputs: claude/relay-forward-as-read 1f27e25e1, PR 1017

## Resume

2026-12-26 18:54 UTC: waiting on run 51991858629 (64 KiB messages, 2931c4b34); next: its rows, §Rerun 2, line doc, done
2026-12-26 18:44 UTC: rerun 1 (run 51989314751) refuted, rows and section at c6075c3f7; 64 KiB messages at 2931c4b34 pushed, its run (relay-forward-as-read.yml) next; then rows to docs/app/evidence/relay-first-picture/run-<id>/, §Rerun 2 results, line doc, done
2026-12-26 18:35 UTC: waiting on CI run 51989314751 (relay-forward-as-read.yml, fb13e22ac); local gate stops at prerequisites (no wasm-pack in the container; not installed by rule); next: artifact rows to docs/app/evidence/relay-first-picture/run-51989314751/, §Rerun results, line doc, done
2026-12-26 18:24 UTC: draft PR 1017 into claude/relay-first-picture; gate running locally; CI run 51989314751 (relay-forward-as-read.yml) in progress at fb13e22ac; next: download its artifact, commit rows to docs/app/evidence/relay-first-picture/run-51989314751/, write §Rerun results
2026-12-26 18:23 UTC: protocol 49144fc2d, change+tests+job fb13e22ac pushed; next: open draft PR into claude/relay-first-picture, read run of relay-forward-as-read.yml (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/relay-forward-as-read), commit its rows to docs/app/evidence/relay-first-picture/, write §Rerun results
2026-12-26 18:17 UTC: claimed. Next: the brief.

## Result

Done 12-26. `lab/loopback-relay` now forwards each frame as it lands: a media stream holds the page's socket from its envelope's head to its end, the head first, then 64 KiB messages; the whole-frame buffer, its copy and the writer task removed. Two tests, each mutated (the old whole-envelope read fails the first, a socket taken per message fails the second).
Protocol pushed before any run (49144fc2d), in `docs/app/evidence/relay-first-picture.md` §Rerun. Fixtures: one Android 36 x86_64 emulator on a standard runner, `dbts_a1`, 4 interleaved rounds per run, 8 of 8 visits counted, all frames exact; behaviour and order only.
Rerun 1 (run 51989314751, a message per quinn read, *measured*): refuted. The page fell 117 to 782 ms behind the relay and (a)'s fill took 1.2 to 2.2 s longer, so the form was changed the same day.
Rerun 2 (run 51991858629, 64 KiB messages, *measured*): not refuted. The tail after the relay's last read is 4 to 13 ms (it was 25 to 46). Dial to last byte, (a) − (b), averages −27 ms, under the 30 predicted. The fill matches (b)'s. The under-10 ms half of the prediction missed in 2 of 4 visits.
Nothing more is to be done on the relay for the first picture. A limit (*theory*, in the evidence file): a stream waiting for the socket holds connection credit, so the relay could stall only if 15 MiB of asked frames landed while one envelope was mid-way. The server's priority order bounds this, and the review checks order across streams.
Gate: CI does not run on this PR. The local gate stops at its prerequisites (no WASM build in the container). The crate's tests, clippy, rustfmt, links and line-doc size were run. Gate log: `docs/queue/RELAY-FORWARD-AS-READ/gate.log`.
Outputs: `claude/relay-forward-as-read` 1f27e25e1 (`claude/relay-first-picture` 471d87fbf merged in), draft PR 1017 into `claude/relay-first-picture`. RELAY-FORWARD-AS-READ-REVIEW is next.
In plain words: the in-app relay no longer waits for a whole picture. It passes each 64 KiB piece on as it arrives, and the page now gets the last byte about 4 to 13 thousandths of a second after the relay instead of 25 to 46. Passing on every tiny network read was tried first and was worse.
