state: done
started: 2026-12-22 16:20 UTC
heartbeat: 2026-12-22 16:23 UTC
by: c8ahLPAw
outputs: claude/waste-transport, 3574a5314, PR 631

## Resume

2026-12-22 16:23 UTC: corrections pushed on claude/waste-transport 3574a5314; next: gate (scripts/gate.sh --quick --brief), PR 631 body note, ledger.py done
2026-12-22 16:20 UTC: claimed; plan is the brief's; next: recompute B1/B2/m1 numbers from lab/transport-waste/rows, then correct docs/transport/evidence/transport-waste.md, design.md, lines/transport.md on claude/waste-transport
2026-12-22 16:20 UTC: claimed. Next: the brief.

## Result

Corrected in place on `claude/waste-transport` 3574a5314 (PR 631), each a dated note where the text was; no new run.
B1: §6 *Memory held* rescoped: a fresh server's first loopback session rises 15.3–16.3 MB (exact) and 8.8–10.9 (view), against 16.1 and 11.3 through the relay, and a one-frame session 2.6 (`idle.jsonl`), so the held memory is not the slow link's; theory now "wherever the server writes faster than the reader takes"; the 5 000-session products marked as resting on an unmeasured assumption; the lever's memory effect measured through the relay only, on a fast link unmeasured; plain words, `design.md` and the line doc say the same.
B2: the relay's fixture named: 46–77 % (view), 58–64 % (exact) of datagrams declared lost, 1 473–1 665 / 2 101–2 205 datagrams a MB, MTU 1 200 in 33 of 36 visits.
B3: `send_window` quoted verbatim from quinn-proto 0.11.19 `config/transport.rs`, with "Slices of larger allocations…".
m1 loopback loss reported (6 of 24 counted WT visits, 17 of 36 split QUIC visits; up to 1.40× the datagram floor). m2 floor 1 411–1 430 bytes, 699–709 datagrams a MB, sendmsg 29.1–29.5, ACKs 350–355; the sendmsg prediction's ratio 1.84–2.08. m3 WS's 2–9 ticks a visit stated. m4 the quinn path named as 0.11.11 plus its patch. m5 code-reading attributions labelled theory. m6 the CPU answer moved to `design.md` *Decided*; the memory alone under *Open*.
Checked: `summary.py` reproduces every quoted median (memory, counted, split); every new range recomputed from the rows; `scripts/comment_budget.sh` ok. Gate not runnable in this container: stopped at prerequisites (no built WASM client; log `docs/queue/WASTE-TRANSPORT-FIX/gate.log`); docs only, no code changed.
Plain words: the page claimed the server's wasted memory came from slow links; its own fast in-machine runs show the same waste, so the claim is narrowed, the test link's heavy loss is now stated, and whether the existing lever helps on a fast link is marked unknown.
