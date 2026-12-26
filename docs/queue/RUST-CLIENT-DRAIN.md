state: done
started: 2026-12-26 05:42 UTC
heartbeat: 2026-12-26 06:45 UTC
by: C5TKs87Q
outputs: claude/rust-client-drain 5e5813c64, PR 967

## Resume

2026-12-26 06:42 UTC: Counted run 51907504565 rows pushed. Lost packets in 100 asks: wt 8057, quinn 35392, own-runtime 31781, until-empty 41998: no arm within 2x. Next: results+verdict on the page, take back Drain/quinn patch/drain loop/workflow (cite 9f8380282), design.md line 97, line doc, done.
2026-12-26 06:32 UTC: Counted run 51907504565 at 9f8380282: series and kit done, android running. Next as before: download rust-client-drain-android, losses.py on out/drain, rows, results, verdict.
2026-12-26 06:12 UTC: 9f8380282 pushed: setup run 51905225097 rows (property reaches the carrier; own-runtime thread seen), metric = server lost packets (GRO batches). Counted run 51907504565 running (5 rounds, wt/quinn/own-runtime/until-empty, bbr, decode off). Next: download rust-client-drain-android, losses.py on out/drain, rows to docs/native/evidence/rust-client-drain/run-51907504565-9f8380282/, results+verdict, design.md line 97, docs/lines/native.md, ledger done.
2026-12-26 05:50 UTC: 44884b245 pushed (arms, page with predictions, workflow); draft PR 967 into claude/ring-fewer-notices; setup run 51905225097 running. Next: read setup (gh api runs/51905225097, artifact rust-client-drain-android), check quic-endpoint thread in own-runtime samples, then a non-docs push without [setup] for the counted run; then results into docs/native/evidence/rust-client-drain.md.
2026-12-26 05:44 UTC: Branch claude/rust-client-drain from claude/ring-fewer-notices cd1853763 (local, not pushed yet). Next: carrier reads debug.wtpacs.drain (none|runtime|read); android.sh DRAIN_ROUNDS A/B (wt, port x3, decode off, bbr); patched quinn recv bound switch; workflow rust-client-drain.yml; predictions page docs/native/evidence/rust-client-drain.md pushed before the counted run.
2026-12-26 05:42 UTC: claimed. Next: the brief.

## Result

Done: neither client-side change brings the Rust QUIC client within twice Chromium's lost packets; neither is kept.
Protocol pushed at 44884b245 before any run; setup run 51905225097 (behaviour only); counted run 51907504565 at 9f8380282: one ubuntu-24.04 runner, android-36 x86_64 emulator, WebView 162.0.8232.0, rmem_max 262 144, server on bbr, decode off, 5 rounds, wt / quinn / own-runtime / until-empty in a seeded order, 1 GiB a visit, 20 asks each.
Server's lost packets in 100 asks (measured): wt 8 057; quinn 35 392 (4.4x); own-runtime 31 781 (3.9x, under quinn in 4 of 5 rounds); until-empty 41 998 (5.2x, over quinn in 4 of 5). Asks in a step 28 / 65 / 51 / 74; sent a byte needed (sums) 1.11 / 1.44 / 1.40 / 1.52.
D1 refuted as worded (4.4x, not 5x), D2 and D3 refuted, D4 holds. The arm took effect: the quic-endpoint thread is in every own-runtime visit's samples and in no other.
Verdict: the decision's second row. Where quinn's drivers run explains about a tenth of the gap, its read bound none, and over a visit the carrier's QUIC threads use 4-5 % of a processor. What is left (theory, not measured): the delay from socket readable to the endpoint running, against a loopback sender faster than the client. The fix is the server's loss bound (asked-frame-steps.md, 1.16-1.21x by the sums). No fix row appended: its default is already the owner's open item (docs/transport/design.md §Open).
Taken back after 9f8380282: the carrier's Drain switch and its test, the quinn recv-bound patch, android.sh's DRAIN_ROUNDS, the workflow. Kept: losses.py's per-arm sums (tested, 2 mutants caught). The test of own-runtime (2 mutants caught) went with the arm.
Outputs: docs/native/evidence/rust-client-drain.md and its rows, one line of docs/native/design.md, docs/lines/native.md (trimmed to 12 271 B); claude/ring-fewer-notices merged in (483587898); draft PR 967 into claude/ring-fewer-notices.
Gate: --quick --no-browser stops at its prerequisites here (no built WASM client); CI's gate did not run on the PR. Scope: one emulator, a loopback, nothing about Wi-Fi or a phone.
Plain words: the app's own network code loses about four times as many packets as Chrome's when the server sends faster than it reads, on the test machine. A thread of its own helped by a tenth; reading longer per wake made it worse. The server's gentler mode is the fix.
Owner decision: whether bbr-bound becomes the default (docs/transport/design.md §Open), now with this cell.
