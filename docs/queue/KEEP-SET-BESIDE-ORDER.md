state: done
started: 2026-12-22 20:17 UTC
heartbeat: 2026-12-22 20:47 UTC
by: Nwp6szpN
outputs: claude/keep-set-beside-order d7fcae08b, PR 666; protocol, rows, read.txt, diagnostic, gate.log in docs/queue/KEEP-SET-BESIDE-ORDER/

## Resume

2026-12-22 20:43 UTC: run done, rows + read.txt pushed: reopen owed 808 216 -> 115 495, serveKept share 22.4 -> 15.4 % (>= 5 %: (a) not enough); times tie. Diagnostic (records filtered by state, 2 rounds): owed 10 444, share 14.4 %: the looks are no longer the cost. Next: cache-plan.md §11.18, design line, line doc, gate, PR, fix row + review appended.
2026-12-22 20:28 UTC: protocol pushed at 2fbf32930 (docs/queue/KEEP-SET-BESIDE-ORDER/page.md). Series built in the scratchpad (make_series.sh, 600 frames; its digests step needed fetch_xxh3.sh's vendor file). Running: S=<arms> SERIES=<ct.sbnd> OUT=docs/queue/KEEP-SET-BESIDE-ORDER/rows CARGO_TARGET_DIR=/home/user/wt-pacs/target run.sh, parent 170fe89bb vs change 7bee3ca59. Next: read.py, evidence cache-plan.md §11.18, line doc, PR.
2026-12-22 20:23 UTC: 7bee3ca59 pushed: option (a) in serveKept and test S15 (owed on a 200-frame reopen: 1 795 vs the parent's 120 200; fails on the parent; mutants unsorted order, no in-hand merge, no early stop each fail). Next: cargo build --release (series-server, pack-series), lab/waste-client/make_series.sh, protocol page docs/queue/KEEP-SET-BESIDE-ORDER/page.md, then KEPT-PASS-ON-NEED/run.sh with parent 170fe89bb vs change.
2026-12-22 20:18 UTC: branch claude/keep-set-beside-order pushed at 170fe89bb (the parent). Next: option (a) in serveKept, the S15 owed-count test on a reopen, then the interleaved count run.
2026-12-22 20:17 UTC: claimed. Next: the brief.

## Result

Done. Option (a) built and measured; short of its own 5 % target, so a fix row is appended. PR 666 (draft, into `claude/release-v0`), `claude/keep-set-beside-order` at `d7fcae08b`, from `claude/kept-pass-on-need` `170fe89bb`.
Change: `serveKept` walks `order`, now kept in the want's order, and stops at the decoders' take; frames in hand merged in by place. Test S15 (200-frame reopen: 1 795 looks, the parent 120 200) fails on the parent; mutants unsorted order (S8), no in-hand merge (test 1), no stop (S15) each fail; S1–S14 green.
Measured (protocol `2fbf32930` pushed before the run; rows, read.txt beside it), interleaved, 5 count rounds, 7 time pairs: reopen `owed` 808 216 → 115 495 (*measured*), `serveKept` 22.4 % → 15.4 % of the downloader's busy samples; cold unchanged (600; 0 %); wire frames, decodes, reads equal; first picture and fill a tie, the slowdown rule met by no cell.
Verdict: below the parent but not below 5 %: (a) not enough by the protocol. A diagnostic variant (not pre-registered, 2 rounds: in-hand frames picked by state) at 6 looks a pass still shows 14.4 %: the looks are not what is left, so option (b) would not remove it. KEEP-SET-BESIDE-ORDER-FIX and its review appended: locate the rest (the pass's own scans over records and queues, or the reads it starts), then bound or explain it.
Evidence: cache-plan.md §11.18; design.md's cache line; docs/lines/client.md PR row.
Gate: `--quick` stops at its prerequisite (the WASM client not built here); comment budget, personal paths, links (the parent's 3), the transport and view unit tests run by hand, green (`gate.log`).
Limits: one 600-frame 512² 12-bit lossless HTJ2K CT-like series, loopback, a 4-core container, headless Chromium, default preset; counts between arms on one machine, no phone time.
For the owner: on a second visit the downloader used to re-check the whole series for stored frames every time anything happened; now it looks only at the next few. That cut the checking by 86 % and the time spent in that step by about a third, with no change in how fast pictures appear. What remains is something else in the same step, which the next row will pin down before changing anything.
