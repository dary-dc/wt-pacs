state: done
started: 2026-12-23 06:43 UTC
heartbeat: 2026-12-23 07:32 UTC
by: ewjAkxn9
outputs: claude/viewer-across-drops 1ae4e062b, PR 721

## Resume

2026-12-23 07:22 UTC: counted run 51273372010 at d4ad37cc7 in its rounds since 07:14 UTC. Next: on completion, artifact to lab/redial-after-drop/rows/counted/, summary.py into rows/counted/summary.txt, results and verdict in the page, fix rows appended.
2026-12-23 07:11 UTC: counted run pushed at d4ad37cc7 (page at ddaf7fde0, pre-registered b4296c847), 18 rounds on macos-26. Setup 2 seen: Chrome 3s R+2.09s, 20s R+0.71s; Safari 3s R+2.89s, 20s R+19.0s, its control stalled 13 s with no cut. Next: wait for the run (gh api actions/runs?branch=claude/viewer-across-drops), commit rows to lab/redial-after-drop/rows/counted/, write results, append fix rows.
2026-12-23 07:01 UTC: setup run 1 (51269629676): Chrome refused the keychain leaf from the viewer (certificate unknown), Safari ran: removed-3s R+0.20s, removed-20s R+18.94s, control's steps stalled after frame 2 (WebGL2 context lost at 15 s). Fixed rig at e3e8d880d: Chrome pins by hash, server logs asks written, screenshots. Next: read setup run 2, then --rounds 3 for the counted run.
2026-12-23 06:49 UTC: rig pushed 4e473e118 (lab/redial-after-drop/, .github/workflows/redial-after-drop.yml); setup run (1 round a cell) on macos-26 in flight. Next: read its artifact (gh api actions/runs/<id>/artifacts), fix the rig if needed, then set --rounds 3 and push for the counted run.
2026-12-23 06:47 UTC: page pre-registered at b4296c847 on claude/viewer-across-drops (docs/transport/evidence/redial-after-a-drop.md). Next: rig lab/redial-after-drop/ (run.sh, drive.py, summary.py) and workflow redial-after-drop.yml, a setup run, then the counted run.
2026-12-23 06:43 UTC: claimed. Next: the brief.

## Result

done. Page `docs/transport/evidence/redial-after-a-drop.md` on `claude/viewer-across-drops`, pre-registered at `b4296c847` (§3 as run at `ddaf7fde0`); counted run 51273372010 at `d4ad37cc7`, one macos-26 runner, Chrome 159 and Safari 27.2, 18 rounds (1 void); rows `lab/redial-after-drop/rows/counted/`; draft PR 721 into `claude/short-drops`.
Measured (behaviour, loopback): the product's viewer, on demand, a reader stepping every 500 ms across a removed address. Chrome paints the frame on screen R+2.06 s after a 3 s loss (3 of 3) and R+0.35–0.76 s after 20 s; the control paints at once. Outcome (b) against the pre-registered 1.5 s. Every re-dial (11 of 11) re-asked the four frames the reader had left, ahead of the one on screen.
Safari: its control stalled with no cut (one step painted, none in 60 s, 3 of 3; asks written about 16 s later; "WebGL2 context lost" at 15.4 s). So its cut cells (R+2.93 s; R+18–19 s) are not read as the re-dial's alone.
Actions appended (the same-day rule): REDIAL-AFTER-DROP-FIX (the re-dial and the re-ask, rerun on this rig) and SAFARI-STEPPING-STALL (the cause first), each with its review.
Gate: `scripts/gate.sh` cannot run in this container (the WASM client's pkg is missing and there is no wasm-pack; `docs/queue/VIEWER-ACROSS-DROPS/gate.log`), and gate.yml does not run on this branch. The branch adds lab/, docs/ and one workflow; the comment budget passes, and every line doc is within 12 288 bytes on the merged tree (this branch holds `claude/short-drops`).
Owner: Chrome takes 2 s after a 3 s drop to show the picture again, and the reconnect first re-fetches pictures already passed. The fix is queued. Safari's viewer stalls stepping even with no drop. That is queued for diagnosis first.
