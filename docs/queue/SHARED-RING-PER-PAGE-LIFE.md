state: done
started: 2026-12-27 21:06 UTC
heartbeat: 2026-12-27 21:37 UTC
by: VpSyyJrd
outputs: claude/shared-ring-per-page-life, 768b60a389, PR 1078

## Resume

2026-12-27 21:37 UTC: results a912183f40, parent merged in 768b60a389 (conflict on route-a-process-gone.md resolved); next: gate log to ledger, PR body updated, done
2026-12-27 21:25 UTC: waiting on run 52172501933 (ring-per-process, e70a239eae); next: its artifact rings-android into docs/app/evidence/ring-per-process/52172501933/, results, line doc, done
2026-12-27 21:14 UTC: build e70a239eae pushed (Ring::reset, ringReset, MainActivity Link, 3 Rust tests each mutated, ring-per-process.yml + ring_maps.sh); next: read the ring-per-process workflow run on e70a239eae (gh api actions/runs?branch=claude/shared-ring-per-page-life), commit its rows to docs/app/evidence/ring-per-process/<run>/, results; gate --quick meanwhile
2026-12-27 21:11 UTC: protocol 463bf88220, draft PR 1078 with the proposal; next: build Ring::reset + ringReset JNI + MainActivity link, Rust test + mutant, workflow ring-per-process.yml + ring_maps.sh
2026-12-27 21:08 UTC: branch claude/shared-ring-per-page-life at origin/claude/route-a-process-gone 4003359539; next: the proposal as a draft PR, then the build (Rust Ring reset + one ring per process in MainActivity)
2026-12-27 21:06 UTC: claimed. Next: the brief.

## Result

Done. The Android shell's shared link now holds one ring per process: the ring, its journal and their mappings are made once and posted to each new page life after `Native.ringReset` drops the dead life's places and zeroes the journal header. Rust refuses the reset while any session still holds the ring, and a give-back from an ended life is dropped. Freeing the ring was ruled out: androidx.webkit's `SharedArrayBuffer` has no unmap (*read*, 1.19.0-alpha04 source).
Measured, run 52172501933 at `e70a239eae`. Fixture: `android-36` `google_apis` x86_64 emulator, snapshot WebView 162, `dbts_a1`, parent and branch interleaved in seeded order. Branch: one 16 MiB `carrier` mapping after each of 3 deaths, 3 of 3 arms. Parent (Android code as at `4003359539`): 32, 48, 64 MiB. The reset dropped 3.8 to 5.1 MB at the fill's death, so it is needed. Recovery: 9 of 9 back, as on the parent.
Mutants: each of the 3 new Rust tests fails on its mutant. On the device, a refused reset, a late give-back and the journal reset were not exercised.
Limits: emulator only; behaviour and mapped bytes, no times and no phone memory limit.
Gate: `--quick` stopped at a missing prerequisite (wasm-pack). The carrier's tests, clippy, fmt, the comment budget, links and line-doc size pass. CI's gate did not run.
For the owner: each crash used to cost the app another 16 MB it never gave back. Now one block is cleared and reused, and the viewer still comes back to the right slice.
