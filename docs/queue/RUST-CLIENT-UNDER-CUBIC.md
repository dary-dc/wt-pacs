state: done
started: 2026-12-26 09:55 UTC
heartbeat: 2026-12-26 10:38 UTC
by: 2TESWEcK
outputs: claude/rust-client-under-cubic, fc11fee61, draft PR 982

## Resume

2026-12-26 10:37 UTC: Rows of run 51931368091 pushed; every visit's banner names its controller, no miss. Next: results and verdict on the page, design line, line doc, done
2026-12-26 10:18 UTC: Run 51931368091's android job still running (rounds). Next: artifact, losses.py over out/congestion, scratchpad ab.py for the table, results
2026-12-26 10:09 UTC: Counted run 51931368091 on 0a0e873df still running; analysis script checked against run 51887324138's A/B (reproduces its table). Next: artifact rust-client-under-cubic-android, losses.py over out/congestion, results
2026-12-26 09:58 UTC: Draft PR 982 into claude/rust-client-drain; gate stops at prerequisites here (wasm-pack missing, not installed by rule), lab tests OK. Counted run 51931368091 on 0a0e873df in progress: wait it, then gh api artifacts, losses.py over out/congestion, results
2026-12-26 09:58 UTC: Pre-registered at 0a0e873df (page, android.sh CONGESTION_ARMS, workflow). Next: wait the counted run of rust-client-under-cubic.yml on 0a0e873df, download artifact rust-client-under-cubic-android, losses.py over out/congestion, results on docs/native/evidence/asked-frame-under-cubic.md
2026-12-26 09:55 UTC: claimed. Next: the brief.

## Result

Yes, decode off: under `cubic-restart` a frame asked alone reaches the Rust client without the ~30 ms steps
(`docs/native/evidence/asked-frame-under-cubic.md`, predictions C1–C5 pushed at 0a0e873df before run 51931368091; all hold).
Measured, `port`, 1 GiB, 5 rounds, `bbr` / `bbr-bound` / `cubic-restart` interleaved by seed on one runner, no miss, each
visit's server banner naming its controller: decode off 40.4 / 16.5 / 13.4 ms, visits in steps 4 / 0 / 0 of 5, lost
39 135 / 14 016 / 14 185, sent a byte needed 1.49 / 1.19 / 1.19, fill 10.03 / 8.74 / 7.89 s a GiB. Decode on the bound
is ahead: 33.6 against 39.2 ms in each of 5 rounds, 0 against 2 visits in steps; `bbr` 51.3.
Fixtures: one GitHub ubuntu-24.04 runner's android-36 x86_64 emulator, WebView 162.0.8232.0, loopback, `rmem_max` 262 144;
nothing about Wi-Fi or a phone. No product code changed; `android.sh` gained `CONGESTION_ARMS`; workflow
`rust-client-under-cubic.yml` on this branch only.
Nothing to fix here: the residue all three share (26–31 asks in a step, 1.14–1.21×) is the Rust client's socket, for
which `rust-client-drain.md` found no client change; the default itself is PR 959's decision.
Gate: stops at its prerequisites in this container (no wasm-pack; not installed by rule); link check, comment budget,
lab tests green; line doc within 12 288 bytes. CI's gate did not run.
In plain words: the proposed default fixes the late lone frame as well as the special mode did, so the app needs no
mode of its own and the S23 sitting can use the default; with decoding on, the special mode stays a little faster.
