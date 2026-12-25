state: done
started: 2026-12-25 19:16 UTC
heartbeat: 2026-12-25 19:34 UTC
by: ok7tQLhB
outputs: docs/queue/LINK-RING-LEAN-REVIEW/findings.md on claude/work-ledger; PR 910 not merged

## Plan
Blind review of claude/link-ring-lean 4accf0e18 (PR 910, by DqGcXBHw; this session wrote none of it), §Reviews.
1. Protocol: shared-memory-one-copy.md pushed (53d75e059) before the counted run (a23144f35)? Rows say what the page says; recompute from android-rows.jsonl.
2. Copies counted line by line: Rust carrier (lib.rs, android.rs) -> Kotlin -> page -> downloader worker -> decoder; one copy after QUIC or not.
3. Race writer/reader of a slot: Rust Places write/give-back vs JS reader; memory ordering (Atomics, Release/Acquire), notice after write.
4. Carrier address: taken at launch, not ws://10.0.2.2 compiled in.
5. Mutants redone locally (cargo test in carrier; client tests), claims rerun where the container can; fallback flag test.
6. Nothing outside the brief changed; simpler form looked for. Gate on the branch.
Ends: findings in docs/queue/LINK-RING-LEAN-REVIEW/findings.md; blockers append FIX row + its review; not merged.
## Resume

2026-12-25 19:27 UTC: 2026-12-25 19:27 UTC: rust carrier 10/10, Rust mutants 5 of 6 caught (told_whole set before the last send survives); contract transport-app-shared 70/70 (wasm client not built here, run.mjs's wasm guard lifted in an untracked copy); JS mutants running. Next: findings.md, fix rows.
2026-12-25 19:19 UTC: 2026-12-25 19:19 UTC: code read. Found: server host compiled in (Carrier.kt:49 SERVER_HOST 10.0.2.2, MainActivity.kt:115); a replaced decoder's in-flight shared places never given back (downloader.js replace/again) -> FIFO ring stalls; ring mapping not tied to activity life. Next: rows recomputed, cargo tests + mutants, contract tests, findings file.
2026-12-25 19:17 UTC: 2026-12-25 19:17 UTC: claimed, plan pushed; protocol 53d75e059 unchanged to counted run a23144f35 (diff empty). Next: rows recomputed, code read (carrier lib.rs, android.rs, app-session.ts, downloader.js), carrier address, mutants.
2026-12-25 19:16 UTC: claimed. Next: the brief.

## Result

Done, not merged: two blockers on claude/link-ring-lean 4accf0e18 (PR 910): docs/queue/LINK-RING-LEAN-REVIEW/findings.md.
B1: the server is still compiled in as the emulator's host: Carrier.kt:49 SERVER_HOST "10.0.2.2", used by MainActivity.kt:115, which keeps only wt_url's port. On a phone the app reaches no server (the sitting-A defect moved files, not fixed).
B2 (derived): a replaced decoder (deadline, crash, unreadable message, failed delta) never gives back the shared places of the frames it held (downloader.js dispatch :245 nulls rec.bytes; replace :796 / again :808 give nothing back). Places come back in order, so one lost place stops the ring within 16 MiB, until the page reloads. The emulator run never replaced a decoder.
M1: the ring's SAFETY contract ("mapping alive for the Ring's life") fails if the activity is recreated: the Ring is leaked, onDestroy closes no session.
m1/m2: two mutants survive (Rust told_whole set before the last send; JS a whole frame told after the session's end not given back). m3: native.md is 12 271 of 12 288 bytes. m4: the cache-visit row carries no link frames.
Confirmed: protocol 53d75e059 is unchanged up to the counted run a23144f35; 36 rows recomputed to the page's table; one copy after QUIC's read (the decoder's), counted line by line; no writer/reader race found (Mutex, notice after the writes, give-back after the decoder's copy; cross-process visibility via IPC is theory).
Rerun here: carrier 10/10, 5 of 6 Rust mutants caught; contract transport-app-shared 70/70, 3 of 4 JS mutants caught. Gate --quick stops at the missing WASM client (no wasm-pack here, none installed); bundle pin, TS tests, comment budget and line-doc size run by hand, green; CI's gate did not run.
LINK-RING-LEAN-FIX and its review appended. No line doc changed: a review has no output branch of its own.
