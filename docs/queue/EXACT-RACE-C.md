state: started
started: 2026-12-06 01:21 UTC
heartbeat: 2026-12-06 02:43 UTC
by: oPKmTCPh
outputs: claude/exact-race (tip) (from claude/exact-levers 2e5918039), lab only; this file
## Resume

Plan (01:25): C in the lab, the product untouched. Server end: `lab/exact-race/` a Rust relay (lab workspace) that a browser dials once;
it holds one WebTransport session toward the browser with the product's transport tuning, dials the two product servers of
`scripts/demo-pair.sh` on loopback, and maps each client control stream (its first byte names the series: 0 view, 1 exact) to the
matching backend session; every backend media stream is relayed on a browser uni stream that starts with the series byte, the exact
one at a quinn priority above the view's (`--exact-rank`, 0 = unranked). Client end: `lab/exact-race/one-session.ts`, bundled, put in
place of the TS session module by the runner (Playwright route), owner (the view downloader, owns the WebTransport) and guest (the
exact downloader, relayed over a BroadcastChannel). Runner: C arms in `lab/exact-levers/run.mjs`. Floors for C committed before rows.

Done (01:45): relay, session module, C arms in `lab/exact-levers/run.mjs`, `lab/exact-race/floors.py`, README with floors and
predictions, all pushed (`c745477dd`, `817804f3c`). Next: the rig (in this container: `lab/av1/fetch_data.sh dbts_b1`,
`ingest/tools.sh` (needs `pip install meson`), `scripts/demo-series.sh OUT dbts_b1`, `warm.py`, `lab/exact-race/build.sh`), a smoke
load of C, then C against A's base on 18 Mbit/s 46 ms with the 20 and 800 ms queues, every stage against its floor.

01:45: C runs end to end (loopback smoke, then the 20 ms queue cell, base/C/Cunranked, 6 rounds, running; rows pushed as they land in
`lab/exact-race/rows/`). First round: C's press 1 during, wire 1.09 s against its 1.02 s floor; A's base 2.96 s. Next: the 800 ms queue
cell, the same arms plus Cpause; then summaries, the floors' check and the verdict in the README. Runner command in the README.

01:53: the 20 ms queue cell pushed (`lab/exact-race/rows/18m-46-20-1206.*`; 5 rounds during, 6 at rest: the last round's during loads were lost
when this session's ledger checkout swapped the tree under the runner; the ledger is now a separate worktree). C's press 1 during,
wire 1.09 s median against its 1.02 s floor (A's base 3.14 s); unranked 2.08 against 1.98; at rest 1.12 against 1.00. Every C load
of press 1 during cut by the next jump, so `run.mjs --after MS` added; the 800 ms queue cell (base, C, Cunranked, Cpause, 6 rounds,
--after 6000) running. Next: its summary, then a 20 ms rerun of the during loads with --after 6000 for the view's cost, the README.

02:25: the 800 ms queue cell done and pushed (`rows/18m-46-800-1206.*`, 96 rows, all exact). C's press 1 during 1.05 s (A base 4.27);
press 2 during 2.18 s, 1.21x the 1.80 s full-queue floor, and C with the pause 1.74 s (the gap within the rule, not yet explained:
a drop log would show it). Running: the 20 ms cell again with --after 6000 (the view's cost uncut), then loopback (base, C). Then
the README's results, floors check, verdict and plain words; `done`.

02:43: every cell pushed, README results, verdict and plain words (`fbe851c50`), `docs/lines/client.md` (`29dfdaa7a`). Running: `scripts/gate.sh --quick`
(the WASM client built first: `rustup target add wasm32-unknown-unknown`, `cargo install wasm-pack --locked`, `client/transport/wasm/build.sh`).
Then `done` with EXACT-RACE-C-REVIEW appended (in this worktree's uncommitted queue diff until then).
