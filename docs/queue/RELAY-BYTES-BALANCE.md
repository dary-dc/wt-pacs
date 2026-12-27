state: done
started: 2026-12-27 04:17 UTC
heartbeat: 2026-12-27 04:40 UTC
by: K9JUH2UD
outputs: claude/relay-bytes-balance b934dbec1, PR 1057; ledger docs/queue/RELAY-BYTES-BALANCE/page.md 31fec5d54

## Resume

2026-12-27 04:31 UTC: Code and rows pushed 1824e8b1a; gate --quick running (wasm-pack installed per README prerequisites); next: line doc, draft PR, page Results, done.
2026-12-27 04:28 UTC: Visits done (rows/relay-bytes-balance.jsonl; drop-log visit copied to the ledger); pages corrected dffbd8027; next: gate --brief, line doc, draft PR into claude/first-flight-pause-short-queue, page Results, done.
2026-12-27 04:23 UTC: Cause and recomputation pushed (docs/queue/RELAY-BYTES-BALANCE/page.md); lab fix ab9c0bf0c on claude/relay-bytes-balance (udp bytes line, sentPerNeeded = four counts, kernelDrops). Next: mutant of the new check, one visit (next arm) with the three counts, correct the three pages in place, draft PR into claude/first-flight-pause-short-queue.
2026-12-27 04:18 UTC: Cause read in source: toClientBytes and s2c sent both count after the queue's drop (link_impair.py Pipe.offer returns before Link.count), so run.mjs's sentPerNeeded is delivered per needed; rows recomputed (derived, 1 452 B a drop): cellular v0/g13 1.5-2.0, cubic-restart 1.06-1.13. Next: page.md, lab fix on claude/relay-bytes-balance (udp bytes line + run.mjs sent = all four counts), one visit.
2026-12-27 04:17 UTC: claimed. Next: the brief.

## Result

Neither count was wrong: both are bytes *delivered* past the relay's queue (`Pipe.offer` drops an overflow before `Link.count`; `sent` in the udp tally counts packets leaving the relay). `run.mjs`'s `sentPerNeeded` was delivered per byte needed, misnamed. A dropped packet is not in it; its resend is.
- Measured (one container, userspace relay, cellular link, `edf816bd5`, 64-frame synthetic series, one round; behaviour and bytes only): drop log, the relay's new bytes line and its packet line agree exactly (1 852 / 2 689 104 B under `cubic-restart` open; 28 561 under `bbr`); kernel `RcvbufErrors` 0. Sent ÷ needed: `cubic-restart` 1.06 open, 1.13 jump; `bbr` 1.82, 1.51 (delivered 1.02, 1.09–1.13).
- Derived from every row on file (1 452 B a dropped packet, the drop log's size): `cubic-restart` 1.02–1.18 sent (was quoted 1.02–1.11); plain Cubic v0/g13 on cellular up to 2.01 and 1.99, `bbr` up to 1.97 (were 1.02–1.18). No verdict between the three first flights moves.
- Corrected in place: RELEASE-NEXT-WHOLE, FIRST-PICTURE-UNDER-CUBIC-RESTART, FIRST-FLIGHT-PAUSE-AND-SHORT-QUEUE pages and status files (`dffbd8027`); `docs/queue/RELAY-BYTES-BALANCE/page.md` (`31fec5d54`).
- Fix (`lab/` only) on `claude/relay-bytes-balance` `b934dbec1`, draft PR 1057 into `claude/first-flight-pause-short-queue` (merges clean onto its new tip `62de23b00`; the check passes on the merged tree): the udp plane prints its byte counts; `sentPerNeeded` = accepted + dropped bytes, `deliveredPerNeeded` kept, `kernelDrops` per visit; `summary.py` shows both. The new check's mutant fails it.
- Gate: `--quick` stops at `check_links.py` on three links in `docs/av1/queue.md`, `docs/cloud-queue.md`, failing the same on `claude/release-next`; neither changed file is in the gate. CI did not run.
- No fix row: the waste (slow start overrunning the queue) is the controller's, CUBIC-ON-A-DEEP-QUEUE's subject.
For the owner: the rig counted what reached the phone and called it what the server sent, leaving out packets the simulated network threw away and the server sent again. Counted properly, the candidate's controller sends ~6 % more than the picture needs on a fresh visit and ~13 % on a jump (not 2 % and 9 %); the older controllers up to twice what is needed on the simulated cellular link.
