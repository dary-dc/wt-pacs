state: done
started: 2026-12-25 16:43 UTC
heartbeat: 2026-12-25 18:50 UTC
by: DqGcXBHw
outputs: claude/link-ring-lean 4accf0e18, PR 910

## Resume

2026-12-25 18:38 UTC: Counted run 51828059484 (a23144f35): stock arm done, snapshot arms running. Next: rows into Results.
2026-12-25 18:19 UTC: Setup run 3 (51825411708, 77b85574f): every pass on every arm. Counted run: 51828059484 a23144f35 (3 rounds, protocol at 53d75e059). Next: its rows into the page's Results, verdict, design line, PR.
2026-12-25 17:57 UTC: Setup run 2 found two defects (stock: SharedArrayBuffer named where not isolated; snapshot: a decoder's returned SAB object never matched, stall at 13 frames), fixed at 77b85574f, mutant M4 caught. Setup run 3: 51825411708 77b85574f in_progress. Next: its rows, then the counted run.
2026-12-25 17:45 UTC: Setup run 2 (51821606646, c220669d0): built, stock arm ran, snapshot arm running. Next: read its artifact link-ring-lean-android (rows.jsonl), fix, then the counted run.
2026-12-25 17:26 UTC: Setup run 1 failed at the NDK's C compiler for ring (fixed). Setup run 2: 51821606646 on c220669d0. Next: its rows; then the counted run.
2026-12-25 17:22 UTC: Setup run 51820238125 building (android job). Gate local: contract 462/462, downloader/decoder/view tests green after a merge fix; gate stops at 3 dead links that are app-docs-gather's own (docs/av1/queue.md:180, docs/cloud-queue.md:9,230). Next: setup run's rows, then the counted run (a push without [setup]/[skip ci]).
2026-12-25 17:16 UTC: Protocol pushed at 53d75e059 (docs/native/evidence/shared-memory-one-copy.md). Setup run 51820238125 (6806285f3) in progress. Next: read its android job; fix setup failures; then push the counted run (a commit without [setup]); results into the page.
2026-12-25 17:15 UTC: Setup CI run 51820238125 on 6806285f3 (link-ring-lean.yml, ROUNDS=1). Next: evidence page docs/native/evidence/shared-memory-one-copy.md (protocol, copies from code, sources) pushed before the counted run; then a push without [setup] is the counted run.
2026-12-25 17:12 UTC: Rust native part pushed (lab/viewer-shell/android/carrier, 10 tests, mutants R1-R4 caught); page side green. Next: Kotlin glue (Native.kt, Carrier.kt via JNI, MainActivity feature flag picks shared or messages, read on the app port), workflow .github/workflows/link-ring-lean.yml, evidence page docs/native/evidence/shared-memory-one-copy.md pushed before the counted run.
2026-12-25 17:06 UTC: Page side green on the contract (app-shared 70/70, port 74/74, scheme 74/74), mutants M1 early give-back, M2/M3 length caught. Next: Rust crate lab/viewer-shell/android/ring (Places + raw QUIC into the mapped buffer, JNI), Kotlin glue, workflow, evidence page.
2026-12-25 16:56 UTC: Page side pushed (app-session placed frames, downloader give-back, decoder posts at, fake app Places + runSharedMemoryClauses). Next: contract run green (node client/contract/run.mjs transport-app-shared), mutants, then Rust ring crate lab/viewer-shell/android/ring (JNI), Kotlin glue, workflow link-ring-lean.yml, evidence docs/native/evidence/shared-memory-one-copy.md.
2026-12-25 16:44 UTC: Branch claude/link-ring-lean at 9919b1a78 (app-docs-gather + app-trial-no-socket merged, conflicts resolved). Next: read the shared-memory path (MainActivity.kt, downloader.js, app-session.ts), plan the one-copy ring.
2026-12-25 16:43 UTC: claimed. Next: the brief.

## Result

Done: on Android 162 the viewer runs exact over shared memory with one copy after our QUIC (the decoder's into its own memory), the memory held by the downloader's worker, the main thread out of the path after load; the port by the WebView's own flag where it is not offered (stock 133).
How: the shell's native part is now a Rust raw-QUIC client (lab/viewer-shell/android/carrier, JNI) reading each envelope straight into its place; places in write order, given back in any order (the page every envelope told whole, the app every one cut); a full memory stops the QUIC stream, nothing dropped. Arrival by a text notice: Atomics.waitAsync cannot be woken from the app's process (V8 source, quoted).
Measured (behaviour only; one x86_64 Android 16 emulator, dbts_a1 HTJ2K 56 frames): run 51828059484 at a23144f35, protocol 53d75e059, every pass 3 of 3 on stock 133 (messages), 162 messages, 162 shared; 56/56 exact every check. Copies derived from code at a23144f35; no phone, no time.
Setup found two of our defects (SharedArrayBuffer named where not isolated; a decoder's returned SAB never matched, stall at 13 frames), fixed and tested. Mutants caught: early give-back, length misread (two), identity compare; Rust Places/readers four.
Merge fixes on the branch: race references dropped, the downloader's command promise returned (7 tests), build.sh --product two bundles, the messages link's cut-frame clause.
Alpha: androidx.webkit 1.19.0-alpha04; SharedArrayBuffer added in alpha03 (2026-12-02), no stable release; if it goes, the flag reads false and messages run, page unchanged.
Gate --quick stops at 3 dead links of claude/app-docs-gather itself (docs/av1/queue.md:180, docs/cloud-queue.md:9,230), a doc minor for the gathering row; steps after it run by hand, green; CI's gate did not run.
Outputs: claude/link-ring-lean 4accf0e18, draft PR 910 into claude/app-docs-gather; docs/native/evidence/shared-memory-one-copy.md. Owed: the downloader's give-back has no unit test of its own; AV1 decoders not run; a phone.
Owner's decision: may a first Android version rely on an alpha library for its leanest link, or start on the messages link and add shared memory once it is stable?
