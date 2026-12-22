state: started
started: 2026-12-22 15:27 UTC
heartbeat: 2026-12-22 16:10 UTC
by: vM8xuBoG
outputs: claude/waste-transport 88eadf574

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
