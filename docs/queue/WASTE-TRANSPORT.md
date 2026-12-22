state: done
started: 2026-12-22 15:27 UTC
heartbeat: 2026-12-22 16:11 UTC
by: vM8xuBoG
outputs: claude/waste-transport 3c0a0e7a4, PR 631

## Plan

Decides: which of the transport's costs above their floor get a fix row (at most three), and why a WebTransport MB costs
the server 5 to 7 times a stock HTTP/2 MB of CPU (session-cost.md §5).
1. Theory first, from the code and the RFCs: the floor of one reading session on the wire and in the process (bytes,
   packets, ACKs, sendmsg/recvmsg, AEAD seals, copies, wake-ups, memory held a session), each derived, on the page.
2. The page (decision, outcomes, predictions, what refutes each) at docs/transport/evidence/transport-waste.md, pushed
   before the first counted run.
3. Counted on the product: release server + the product's viewer in headless Chromium on loopback, one scripted session
   (open, scroll, jump, fill, stop) on a synthetic DBT-sized series; per session the server's own path row (datagrams,
   sendmsg), strace -c -f (syscalls), /proc ticks and VmHWM. Arms WT and WS (?client=ws: the same server over TCP+TLS,
   the stand-in for HTTP/2's transport class: its page says what it lacks), seeded interleaved order.
4. One table: resource, floor, counted, ratio; every ratio over 1.2 explained to its function: needed or waste.
5. Waste with a clear fix: a fix row and its review each (at most three), appended to the queue file.
No perf in the container: CPU per function by code reading and syscall counts only, said so.

## Resume

2026-12-22 16:10 UTC: 16:10 results + design.md at 88eadf574. Next: gate --quick, line doc, draft PR, done
2026-12-22 16:01 UTC: 16:01 §6 drafted (uncommitted until exact memory rows land); fix rows WINDOW-FOLLOWS-CWND-FIX(+REVIEW) appended at e375e2bd1. Next: exact memory numbers into §6, design.md, line doc, push, draft PR, done
2026-12-22 15:55 UTC: 15:55 memory run: view done, exact running (rows land in lab/transport-waste/rows/memory.jsonl, unpushed until done). Next: §6 results, design.md Open line + T3, line doc, fix row WINDOW-FOLLOWS-CWND-FIX + review into queue-measure, PR
2026-12-22 15:50 UTC: 15:50 amendment 4 at b2f0a814f; memory run: ROUNDS=6 SERIES=view,exact ARMS=WT,L-on,L-cwnd TRACED= FRESH=1 RELAY='--rate-kbit 20000 --delay-ms 20' OUT=lab/transport-waste/rows/memory.jsonl node lab/transport-waste/run.mjs. Next: §6, fix rows
2026-12-22 15:46 UTC: 15:46 split rows + amendment 3 at 5bcd5d601; idle run: ROUNDS=6 SERIES=exact ARMS=WT,WS TRACED= IDLE=3000 OUT=lab/transport-waste/rows/idle.jsonl node lab/transport-waste/run.mjs. Next: §6 results
2026-12-22 15:42 UTC: 15:42 amendment 2 at 508389a3f; split run going: ROUNDS=6 SERIES=exact,view ARMS=WT,WS,L-on,L-off TRACED= OUT=lab/transport-waste/rows/split.jsonl node lab/transport-waste/run.mjs (needs target/levers build). Next: §6
2026-12-22 15:39 UTC: 15:39 counted rows pushed at 1a99ddacb. Next: amendment 2 (user/system split, a GSO-off cause arm from the lab-levers build), its run, then §6
2026-12-22 15:35 UTC: 15:35 rig + smoke + amendment 1 at a28b16173. Next: counted run: ROUNDS=6 SERIES=exact,view NODE_PATH=$(npm root -g) node lab/transport-waste/run.mjs (OUT rows/counted.jsonl), then §6 table
2026-12-22 15:32 UTC: 15:32 page pushed at 8f15a43d2 (protocol, not run). Next: rig lab/transport-waste (series.py, session.html/js, run.mjs), smoke, then counted
2026-12-22 15:27 UTC: claimed. Next: the brief.

## Result

Done. Page `docs/transport/evidence/transport-waste.md` (protocol 8f15a43d2, amendments 1–4 each before its rows; results §6), rig and rows `lab/transport-waste/`, design.md Open moved; draft PR 631 into `claude/release-v0` at 3c0a0e7a4.
Measured (synthetic dbts_b1-sized series, loopback and a 20 Mbit/s userspace relay, 4-core container, headless Chromium, the product's downloader not its viewer, no perf; 6 interleaved rounds an arm, no misses):
- datagrams at the floor (701 a MB); sendmsg 1.9–2.1x its floor, ACK-clocked (browser acks every ~10 datagrams), 3.0–3.8 us a call = 2–3 % of CPU: needed.
- WebTransport 3.3–5.1 ms CPU a MB vs the same server's WebSocket 0.81–0.98 (4.1–5.3x), half user, half kernel: QUIC's per-packet work at 1452 B vs TCP's 64 kB segments; needed. WS sits beside session-cost.md's HTTP/2 0.84 (another rig: order only).
- idle sessions cost nothing; a session's start ~20–33 ms (handshake, slow start): needed.
- waste: memory held a session on a slow link: 16.1 MB exact / 11.3 MB view (10 MB send_window) vs 12.0 / 3.7 MB with the existing lever --send-window-follows-cwnd, fill time unchanged. Fix row WINDOW-FOLLOWS-CWND-FIX + review appended (e375e2bd1).
Misses reported: bytes 1.02 (session re-asks frame 12), recvmsg calls (recvmmsg batches), loopback HWM ~0 after first session, exact memory above 12 MB.
Gate: not run here (prerequisites stop: no wasm-pack; nothing installed); no product code changed; comment budget ok.
Plain words: the server sends what frames need and burns CPU only where QUIC itself must (every 1.4 kB packet handled in our process); nothing to fix there. The one waste is memory: each slow session parks up to 10 MB of frames in the server; the window-follows-cwnd lever cuts it by a quarter to two thirds here.
Owner: the default for that lever waits on your word on T3, after its fix row's interleaved run.
