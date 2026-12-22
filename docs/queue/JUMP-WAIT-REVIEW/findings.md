# JUMP-WAIT-REVIEW: findings on PR 632 (`claude/jump-wait` at `0e5fd1813`, into `claude/htj2k-transports`)

Blind: this session wrote none of the work (JUMP-WAIT's `by:` is another session). Read against the brief
(`docs/queue-measure-2026-12-22.md` §JUMP-WAIT), the file's rules and §Reviews.

## What holds (checked)

* **The page before the first counted row.** `e939c902b` (page amended, 14:06 UTC) was on the remote by 14:06:16 (the smoke
  run 51077501673 ran at its successor `869b1cc20`); the counted run 51080786196 started 14:21:07 at `e1b08c51a`. Every
  counted row carries `page: e939c902b`. The pilot (51068530014) ran before the page and is not counted, as the page says.
* **The rows are what the page says.** 4 files × 240 visits = 960; 10 rounds × 6 arms × 4 kinds a job; arms change order
  round to round (Williams order); 1 VOID (`c150` run 2), 0 TIMEOUT.
* **The numbers recompute.** `jump_wait_summary.py` on the four `*-run-*.jsonl` gives `summary.md` line for line (sorted:
  the forms print in file order) and all 20 `aa/*.json` byte-identical. The §6 table's medians, ratios and verdicts match it;
  "J at least 0.69 s sooner in every run" holds (696 / 721 / 924 / 769 ms for `WT1`).
* **The code.** `stopFrames` stops a frame's own stream only, keeps what `keep` accepts and any frame an ask waits on, and
  drops it from the fill's owed set so the stop fails nothing; the WebSocket session never registers a stop. Committed
  `dist/` equals a fresh `client/transport/ts/build.sh`. Downloader test passes; contract `transport-ts` 89/89, `transport-ws`
  71/71 (6 not applicable). Comment budget ok. `check_links.py`: the same 3 unresolved links as the base (files the PR does
  not touch).
* **Mutants (redone here), killed:** stop not called (1 fail); the waiter guard removed (2); the stopped frame left owed
  (2); the TS session not stoppable (2); the downloader's call removed (1); `order.has` dropped from `keep` (1).
* **ADR corrected in place** (`docs/adr/reject-server-cancel.md`, a dated block, the model of `disk-access.md` §2);
  the WASM client's difference named in WIRE.md, CLIENTS.md and the page.

## Blockers

**B1 · The scroll is claimed unchanged; the run did not decide it.** `S` is `not conclusive` for `WT1` on both forms
(`aa_rule.py --confirm`, n = 10, mdl 6.55 % against the 5 % bar), not `tie`. Its medians are worse in three of four runs:
`c40` 15.19 / 15.17 s against 14.89 / 14.88 (×1.022 / ×1.018, −294 / −292 ms, the A/A ×0.995 / ×1.003), `c150` run 2
×1.038, which refutes the page's own §4 prediction for S (*above 1.03*). Yet the design's T3 says "the fill and a scroll
unchanged", the page's plain words "no measured cost to a normal load or a scroll", the line doc "fill and scroll …".
Outcome P stands only on the literal reading that *not flagged worse* is *not worse beyond the noise*; at this n the
rule cannot tell a scroll up to about 6.5 % (≈ 1 s) slower. Fix: either decide S (B2) or state it as undecided
everywhere it is claimed, with the medians, and mark P provisional on S.

**B2 · The rule's scroll condition is owed a decision.** A scroll-only rerun, page amended and pushed first: kind
`scroll`, arms `WT0`, `WT0'`, `WT1` (and `WT`, the owner's option), both forms, two runs, 20 rounds a run
(`aa_rule.py`'s `mdl` at the A/A's sd 0.035: 6.55 % at n = 10, 5.0 % at 16, 4.4 % at 20; computed here). Outcome as §1 has it: P confirmed, or W (cost named, stop narrowed).

## Minor

**m1 · `waitedOn` in the downloader's `keep` is untested.** Dropping `|| waitedOn(i)` passes every test. On HTJ2K every
frame is a keyframe, so it is false there; it matters for an inter-coded series. One case: a frame a held successor in
its group needs is not stopped.

**m2 · Two guards of `pumpFramedStream` are untested.** Registering every stream as stoppable (the WebSocket's one stream
included) passes the contract, since the WebSocket rig skips the clause; and the release after each envelope (which keeps
a finished frame's stop from cutting the next frame of a shared stream) passes too. Either a clause each, or the WebSocket
case alone with the shared-stream one named as the mode the server no longer sends.

**m3 · "Count the bytes sent twice" is a proxy.** The brief asks the bytes of a stopped frame asked again; §6 gives the
server→client packets of the whole `back` visit. Say so in §6, or count the re-sent frames' bytes from the rows if they hold them.
