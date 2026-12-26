state: done
started: 2026-12-26 05:34 UTC
heartbeat: 2026-12-26 05:41 UTC
by: xu8jEk7J
outputs: docs/queue/ASKED-FRAME-STEPS-REVIEW/findings.md on claude/work-ledger 6abd567c8; reviewed claude/ring-fewer-notices cd1853763 (PR 940), not merged

## Plan

Blind review of ASKED-FRAME-STEPS (claude/ring-fewer-notices cd1853763, PR 940; by u9uc6tBe, not this session).
1. Pre-registration: `docs/native/evidence/asked-frame-steps.md`'s protocol commit precedes every counted run (run head SHAs vs commit times).
2. Rows: download each run's artifact; the page's numbers recomputed from them with the page's own scripts (losses.py, read.py) and by hand for a sample.
3. Per-ask windows: the counts are read before and after each ask, inside its window (code of the sampling, and the rows' timestamps).
4. Runner: the A/B (bbr vs bbr-bound) arms interleaved in one job on one runner; the protocol reruns not compared across runners.
5. Code: the change's diff stays in the brief; tests rerun and mutated; the simpler form looked for.
6. Claims inside fixtures (one emulator, loopback, rmem_max 262 144); any arm below its best.
Outcome: "ready to merge: branch, commit" or fix rows (-FIX, -FIX-REVIEW) appended, with rows needing this review re-pointed.

## Resume

2026-12-26 05:38 UTC: rows recomputed (losses.py reproduces all four counted files byte for byte); found: sent-a-byte-needed is a median of medians (totals 1.15-1.23 under bbr-bound, S2 refuted by totals); /proc/net/udp per-ask counts bleed into the previous ask (t stamped before cat); next: tests rerun and mutated, then findings
2026-12-26 05:35 UTC: pre-registration checked (every prediction set pushed in the commit its run ran on, none changed after); next: losses.py rerun on the two counted runs' visits, windows, runner
2026-12-26 05:34 UTC: claimed. Next: the brief.

## Result

Done, with two blockers and their fix row: the finding stands (the server's bbr overruns the Rust QUIC client; bbr-bound removes the steps), two numbers of it do not. Findings: docs/queue/ASKED-FRAME-STEPS-REVIEW/findings.md.
Held (checked): every prediction set pushed in the commit its run ran on, none changed after; losses.py reruns all four counted files byte for byte; every loss, drop, wait and step count on the page matches; the per-round A/B claims hold; quinn's losses all fall inside their ask's window; each A/B and the journal's corrected verdict judged within one run, interleaved in the seeded order; the carrier's SO_MEMINFO test and losses_test.py rerun, 8 mutants caught.
B1: "sent a byte needed" is the median of the visits' median per-ask ratio, unnamed; by the asks' sums the bound sends 1.20x (not 1.09) and 1.17x (not 1.07) in the A/Bs, the Rust arms 1.16-1.21x decode off: S2 (under 1.15x) is refuted by the sums; the verdict, plain words, design.md's line and RUST-CLIENT-DRAIN's brief quote the median.
B2: android.sh stamps the /proc/net/udp read before the cat (~20 ms here), so in 36-58 of 600 asks a socket's drops land in the previous ask's window; setup run 1's "agree in every carrier ask" is false (21 of 120). No verdict number moves (sums, server and carrier counts are in-window).
m1: ring-fewer-notices.yml keeps CONGESTION: bbr-bound. m2: a rounding note.
Appended ASKED-FRAME-STEPS-FIX and -FIX-REVIEW; LINKS-PHONE-KIT and APP-PAGE-AFTER-THE-NIGHT now wait on the fix review; a note on RUST-CLIENT-DRAIN's brief. Not merged.
Fixtures: one GitHub runner's android-36 x86_64 emulator a run, WebView 162, rmem_max 262 144, loopback, dbts_a1; nothing on a phone or Wi-Fi.
scripts/gate.sh --quick --no-browser could not run here (missing the WASM client's build; gate.log beside the findings); no CI check ran on cd1853763.
For the owner: the conclusion holds; with the slower-on-loss mode the server still sends about 13-21 % extra in total, not 4-9 %, and the phone-wide drop count sometimes credits one ask with the next one's losses.
