state: done
started: 2026-12-26 06:47 UTC
heartbeat: 2026-12-26 06:50 UTC
by: 2FpmnHvx
outputs: docs/queue/RUST-CLIENT-DRAIN-REVIEW/findings.md; reviewed claude/rust-client-drain 5e5813c64, PR 967

## Plan
Blind review of RUST-CLIENT-DRAIN (PR 967, claude/rust-client-drain 5e5813c64) by §Reviews and its brief. Decided: read-only review, nothing merged.
1. Protocol pushed before the first counted run: 44884b245's page vs run 51907504565's head commit and start time (gh api).
2. Same runner, interleaved: one job, one runner name, seeded order read from the rows; every arm in every round.
3. Rows are what the page says; recompute the per-arm sums, ratios, asks-in-a-step and sent-a-byte-needed from losses.jsonl.
4. Claim inside fixtures (one emulator, loopback); any arm below its best (own-runtime/until-empty built as the brief names; arm took effect).
5. Code: the kept losses.py change and its test rerun; its 2 mutants redone; the take-back of 9f8380282's arms verified by diff (nothing outside the brief changed); the change kept removes something or says why not.
Ends "ready to merge: branch, commit" or fix rows appended with reviews.

## Resume

2026-12-26 06:50 UTC: 06:58 UTC: findings pushed (docs/queue/RUST-CLIENT-DRAIN-REVIEW/findings.md): no blocker, m1-m4. Next: ledger done.
2026-12-26 06:47 UTC: claimed. Next: the brief.

## Result

Done: no blocker in RUST-CLIENT-DRAIN (PR 967, claude/rust-client-drain 5e5813c64); not merged, as the row says.
Protocol and D1-D4 pushed at 44884b245 before both runs; the counted quantity switched to the server's lost packets before the counted run 51907504565 (diff read).
Same runner, interleaved: one android job (runner 1000012704); each of the 5 rounds ran all four arms in its seeded order (visits' startedAt read).
Every number on the page recomputed from losses.jsonl: lost 8 057 / 35 392 / 31 781 / 41 998 (wt / quinn / own-runtime / until-empty), 4.4x / 3.9x / 5.2x, stepped 28/65/51/74, sent a byte needed 1.11/1.44/1.40/1.52.
Arms took effect (quic-endpoint thread only in own-runtime; the carrier is force-stopped each visit, so the global read bound cannot leak). Take-back verified: only losses.py's three sums and their test remain; 4 mutants redone, all caught.
Minors (wording, for the gathering row; no fix row): m1 wt lost 2.7x its earlier run's count while quinn matched, so "the gap the brief starts from" is wrong (verdict holds either way); m2 "read bound for none" rests on 50 us and 1 s only; m3 a removed patch path left unresolved for check_links (6 vs base 5, already red); m4 host saturation unstated; the kept sums remove nothing and do not say why.
Gate: --quick --no-browser stops at its prerequisites (no WASM build); comment budget, line-doc size, losses tests run green; CI did not run on PR 967.
Scope: one emulator on one runner, a loopback, decode off; nothing about Wi-Fi or a phone.
Plain words: the measurement was done as promised and its numbers check out; neither app-side change is kept, and four small wording fixes are owed on the page.
ready to merge: claude/rust-client-drain, 5e5813c64
