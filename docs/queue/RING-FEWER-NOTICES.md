state: done
started: 2026-12-25 21:53 UTC
heartbeat: 2026-12-25 23:34 UTC
by: 1Asq5gwE
outputs: claude/ring-fewer-notices ee48c6c97, PR 940, runs 51855478130 51858124745

## Resume

2026-12-25 23:30 UTC: Counted run 51858124745 done, rows committed ce0068619. Next: results/verdict on the page, fix row for the carrier's ask wait appended to the queue file, design line, line doc, done.
2026-12-25 23:02 UTC: Counted run 51858124745: android job still running (rounds). Next as before.
2026-12-25 22:46 UTC: Counted run 51858124745 at 93d36e816: kit green, android job running (~50 visits of 1 GiB). Next as before: commit its artifact, results, verdict, design line, line doc, done.
2026-12-25 22:34 UTC: Setup run 51855478130 rows committed dbc80d2a4 (no miss). Counted run 51858124745 at 93d36e816 (5 rounds, 1 GiB, 5 arms) running. Next: wait (gh api actions/runs/51858124745), commit its artifact under docs/native/evidence/ring-fewer-notices/run-51858124745-93d36e816/, results, verdict, design line, line doc, done.
2026-12-25 22:23 UTC: Draft PR 940 into claude/app-docs-gather. Setup run 51855478130: series, kit green (Kotlin and Rust for both ABIs build); android job running. Next: read its artifact (gh api runs/51855478130/artifacts), then the counted run.
2026-12-25 22:11 UTC: Protocol pushed f3acf9fd5 before any counted run. Setup run 51855478130 at 9d20306ad (1 round, 256 MiB). Next: wait for it (gh api runs/51855478130), fix what it shows, then the counted run by a non-doc push without [setup].
2026-12-25 22:09 UTC: Code pushed 695f2ebf4 [skip ci]: journal (page, fake, Rust, Kotlin), cost page arm journal + asks, wakes.py, workflow ring-fewer-notices.yml. Next: protocol page docs/native/evidence/ring-fewer-notices.md pushed, then a [setup] push to run one round, then the counted run.
2026-12-25 22:04 UTC: Page side done b27e2b865 (journal reader, fake, contract 74/74, mutants). Next: Rust Journal in carrier lib.rs + JNI ringOpen(ring, journal) + dial id; Kotlin few link; then protocol page, workflow.
2026-12-25 21:57 UTC: Merged at ed95de972 (pushed): lean Carrier kept, posting from its own thread; contract app-shared 72/72, app-port 75/75 (wasm stubbed in a scratch way). Next: read lib.rs Places/at notices, design the wake-on-sleep journal, protocol page before any counted run.
2026-12-25 21:54 UTC: Started: branch claude/ring-fewer-notices from app-docs-gather, merging link-ring-lean then link-total-cost (12 files conflict: Carrier.kt, MainActivity.kt, Shell.swift, serve.sh, app-session.ts, contract). Next: resolve, push, then the few-notices ring.
2026-12-25 21:53 UTC: claimed. Next: the brief.

## Result

Done. `docs/native/evidence/ring-fewer-notices.md` on `claude/ring-fewer-notices` (draft PR 940 into `claude/app-docs-gather`, at ee48c6c97); link-ring-lean and link-total-cost merged in (ed95de972). Protocol pushed at f3acf9fd5 before the counted run 51858124745 at 93d36e816; setup run 51855478130; raw rows committed (ce0068619).
Built: the at-notices as records in a second shared memory (the journal), a `wake` posted only when the page's reader has said it sleeps; the reader looks once more before sleeping; records carry the page's dial number, so an ended session's are given back. V8's source read: `Atomics.wait` cannot be woken from another process (futex-emulation.h at f9ea745002cc), so a message stays the waker.
Tests: contract transport-app-journal 74/74 (the no-second-look mutant hangs its clause by name); Rust carrier 14/14; wakes.py 4/4; 10 mutants caught, one equivalent named.
*Measured*, one ubuntu-24.04 runner, android-36 x86_64 emulator, WebView 162, dbts_a1, 1 GiB, 5 rounds, five arms interleaved, 50 visits, no miss; ratios only, runner saturation not known.
Processor s a GiB × the local socket, decode off/on: journal 0.42/0.78, shared 0.47/0.78, port 0.60/0.87, wt 1.05/1.05. Journal posts 0.16–0.31 of shared's texts, its UI thread 0.41–1.00 of shared's.
A frame asked alone, decode off: journal 67 ms, shared 71, port 55, ws 24, wt 20 (on: 58, 58, 65, 62, 39).
Predictions: P1, P2 refuted; P3 held; P4 refuted decode off (the wait is the carrier's on every app link); P5 held.
Verdict by the pre-registered rule: the second outcome, provisional: the journal replaces the per-write ring and costs under the socket, but a lone asked frame comes later through the app's carrier. CARRIER-ASK-WAIT and its review appended to find and remove that hop.
Gate: --quick stops at prerequisites (no WASM client; nothing installed); the steps after it run by hand, green but for the 3 dead links app-docs-gather already has; CI's gate did not run (a PR not into the release). Line doc within size on a scratch merge.
In plain words: the app now tells the page "wake up" only when the page is asleep instead of after every piece of a frame; that cut the messages to about a fifth, and the shared memory now spends well under the local socket's processor time. But a single frame asked on its own still takes about three times longer through the app's native part, on every app link; the next row hunts that delay. Until it is gone, the recommendation to use the shared memory on Android stays provisional.
