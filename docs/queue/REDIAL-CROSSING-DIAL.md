state: done
started: 2026-12-23 08:42 UTC
heartbeat: 2026-12-23 08:55 UTC
by: iH6th5ds
outputs: claude/redial-crossing-dial 0b5210361, draft PR 729

## Resume

2026-12-23 08:53 UTC: 08:58: rows of run 51289803223 in lab/redial-after-drop/rows/crossing/ (05ffef0a4): H-dead held, 13 of 18 cut rounds past 1.5 s, up to R+4.22 s. Next: §5 results and verdict (option 1), design.md line 143, line doc, draft PR into claude/redial-after-drop-fix
2026-12-23 08:45 UTC: 08:45: rig 18e651a67, §5 pre-registered 96d5ff920 (08:44:39), counted run 51289803223 at 599bfb563 (08:44:55). Next: fetch its artifact into lab/redial-after-drop/rows/crossing/, summary.py, crossing.py, netlog.py; §5 results and verdict; design line, line doc; draft PR into claude/redial-after-drop-fix
2026-12-23 08:42 UTC: claimed. Next: the brief.

## Result

done. Pre-registered at `96d5ff920` (08:44:39) before counted run 51289803223 at `599bfb563` (08:44:55): Chrome 159, one macos-26 runner, the fix page, losses 1.0–5.0 s in 0.5 s steps plus a control, 2 rounds a cell, seed 1226, 20 rounds, none void; rows `lab/redial-after-drop/rows/crossing/`; `redial-after-a-drop.md` §5.
Measured: in all 18 cut rounds the dial in flight at R never heard the server (the server did receive its packets and logged its end), and Chrome ended it at 4.0–4.1 s of age; the frame painted 0.04–0.16 s later: R+0.54 to R+4.22 s, past 1.5 s in 13 of 18 (1.0–2.5 s and 4.0–5.0 s losses). H-heard refuted, H-dead held (the 4.0 s cell ran 4.18–4.25 s, just past the second dial's start). Why the server's answers miss the dial is not determined. The re-ask of left frames: 0.00–0.04 s.
Outcome (b), option (1): nothing in code; `docs/transport/design.md` says the wait is Chrome's own 4 s timer. (2), a second dial, ruled out by the browser's handshake throttle (derived: about ten failures over 20 s, each dial from the eighth held 0.64–1.9 s); (3) cannot be read on a loopback alias, a phone's. No fix row appended.
Rig: `drive.py` takes any loss length timed from the cut; `crossing.py` reads the crossing dial; workflow `redial-crossing-dial.yml`.
Scope: loopback alias as the loss (a stand-in), Chrome alone, two rounds a cell; no time here a phone's.
Not run: `scripts/gate.sh` (no WASM pkg here, log at docs/queue/REDIAL-CROSSING-DIAL/gate.log); comment budget and the line-doc size pass on the merged tree (target unmoved, cae9bbf35). This row has no review row (the prior review's m5).
Outputs: `claude/redial-crossing-dial` 0b5210361, draft PR 729 into `claude/redial-after-drop-fix`.
Owner: we cut the network for every length from 1 to 5 s. When it comes back, Chrome's connection attempt already under way never hears the server again, and Chrome gives up on it 4 s after it began; only the next attempt works. So the picture returns between half a second and just over 4 s later, depending on when in that 4 s the network returns — over our 1.5 s aim in 13 of 18 tries. A second attempt alongside would make Chrome slow every attempt after long cuts, so we leave it as Chrome's timer and say so in the design. Whether a real Wi-Fi or mobile network does the same needs a phone.
