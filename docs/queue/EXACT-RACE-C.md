state: done
started: 2026-12-06 01:21 UTC
heartbeat: 2026-12-06 02:59 UTC
by: oPKmTCPh
outputs: claude/exact-race 29dfdaa7a (from claude/exact-levers 2e5918039): lab/exact-race/ (relay, session module, floors.py, build.sh, README with floors, predictions, results, verdict; rows/), the C arms and --after in lab/exact-levers/run.mjs, docs/lines/client.md. No PR (lab, for the race). EXACT-RACE-C-REVIEW appended.
## Resume

Done. Nothing left for this row. EXACT-RACE-C-REVIEW is appended (blind) and due; EXACT-RACE-RUN's needs (EXACT-RACE-C done) are met,
the review first by table order. Gate --quick green at 29dfdaa7a (skipped by the gate, by name: the viewer's cross-codec arm and Firefox,
the stacks end to end, the native painter and window checks, nginx, the decoders' rebuild and absence checks). This container needed:
`pip install meson`, `ingest/tools.sh`, `lab/av1/fetch_data.sh dbts_b1`, `rustup target add wasm32-unknown-unknown`, `cargo install
wasm-pack --locked`, `client/transport/wasm/build.sh`, `client/decode/wasm/fetch_openjph.sh` and `fetch_xxh3.sh`, `pip install -r
ingest/requirements.txt`. To rerun a cell: `lab/exact-race/README.md` (commands at its top).

## Result

Option C built in the lab, the product untouched: `one-session-relay` (lab workspace) makes the two servers of `scripts/demo-pair.sh`
one WebTransport session toward the page, the exact series' media streams at a quinn priority above the view's (`--exact-rank`, 0 =
unranked); `one-session.ts`, served in place of the TS session module by the runner, lets the page's two downloaders share it (the
view's owns it, the exact's is its guest over a BroadcastChannel). Floors and predictions committed before the rows (`817804f3c`).
Measured, 18 Mbit/s 46 ms through the userspace relay, 6 rounds a cell, Williams order, every exact frame exact (wire ms, median):
- first press during a download: 20 ms queue A base 3219, C 1091, C unranked 2080; 800 ms queue 4269, 1052, 2306 (C + pause 1052).
- second press during: 2282, 1009, 2100; 800 ms 3523, 2184, 2492 (C + pause 1744). First press at rest: 1216 vs 1114; 1231 vs 1042.
  Second press at rest equal (1003-1009). Loopback: C +4 to +34 ms wire (the relay's and guest's hops on a CPU-bound host).
- the view's refill: C earlier on the 20 ms queue, -438 [-562,-337] and -322; +126 [+91,+353] on the 800 ms queue's press 1; the
  initial fill within 35 ms of A's on every cell.
- floors: every C wire stage within 1.21x its floor (most 0.99-1.11x); nothing over 1.5x, so the ask stream's unexplained 1.2 s of
  2026-10-22 does not recur. Unexplained within the rule: C's press 2 on the 800 ms queue is 0.44 s faster with the pause; loss is
  not the difference (244 against 231 drops in the logged round).
Verdict (scope: one 4-core cloud host, headless Chromium, `dbts_b1` and its view Q 8 G 1, two queues at 18 Mbit/s and loopback; no
loss cell, no 103/218 Mbit/s cell, no phone, no first-picture or memory timing): C runs at its floor and beats A's base by 2.1-3.2 s on
the first press during a download. It is not the race: A at its best is EXACT-RACE-RUN's other arm (EXACT-LEVERS measured A with all
three levers at 2.23 s on the 20 ms queue's first press), and the pause belongs in C's best on a deep queue.

**In plain words, for the owner.** Today the Lossless button has its own line to the server, which starts slowly every time. This row
built the other design in the lab, with no change to the product: one line for the view and the lossless frame, the lossless frame
always sent first. On a simulated 18 Mbit/s phone link, pressing Lossless while the view downloads took 1.2 s instead of 3.3 s (short
router buffer) and 1.2 s instead of 4.4 s (deep buffer); at rest a tenth of a second less; once both lines are warm, the same. The
view's other slices did not finish later on the short buffer and finished 0.13 s later on the deep one. Every step stayed within 1.21
times what the arithmetic allows, so the gain is the design's and not this build's luck. Not yet a decision: the fair race against
today's design with its own improvements on, and on a lossy link, is the next row. No owner decision asked here.
