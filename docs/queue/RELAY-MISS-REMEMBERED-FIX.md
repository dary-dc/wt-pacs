state: done
started: 2026-12-26 18:18 UTC
heartbeat: 2026-12-26 18:40 UTC
by: xdxKa9LF
outputs: claude/relay-miss-remembered 5392578a8, PR 1003

## Resume

2026-12-26 18:38 UTC: rows and page pushed; next: gate (scripts/gate.sh --brief), line-doc size on merged tree, PR 1003 body/new PR, done.
2026-12-26 18:24 UTC: 753461521 pushed (fix + checks). Running docs/app/evidence/page-whole-android/relay-miss-remembered/fix/run.sh <scratch>/runs (fixed, parent b8d46921c, 4 mutants); next: commit rows to fix/, page + line doc, gate, PR.
2026-12-26 18:20 UTC: plan (a) from the brief: one probe spawn where the miss and the remembered paths meet. Check: the server paused (SIGSTOP) across session 1's dial, resumed on the miss line, so the probe's Initial is queued not dropped (m1 avoided); session 2 must go over QUIC. udp-passed-back-to-quic counted from the log (m1). Building --release now.
2026-12-26 18:18 UTC: claimed. Next: the brief.

## Result

Done 12-26: B1 fixed by plan (a) on `claude/relay-miss-remembered` `5392578a8` (PR 1003, draft into `claude/app-studies-gather`, updated; no new PR). `relay()` spawns the dial beside a TCP session in one place where the miss and the memory meet, so the session whose own dial missed probes too, as `dialEither` does; `probe` itself unchanged, nothing removed or added but the moved `if`.
New check `slow-handshake-next-over-quic` in `relay_checks.sh`: the server paused (SIGSTOP) before session 1 and resumed on the relay's miss line, so the dial misses while the dial beside it is queued, not dropped (m1's retransmit plays no part); it waits on the "answered beside it" line (up to 5 s, bounds a failure only), then session 2 must go over QUIC (one TCP session, not two). m1 answered: `udp-passed-back-to-quic` now asks that the fifth session add no TCP session.
*Measured*, this container, loopback, series of `gen_live_cell_fixture.sh` (64 × 256 KiB), one run per arm, behaviour only: fix 13 of 13; parent `b8d46921c` false on `slow-handshake-next-over-quic` only; mutants no-probe and no-forget false on `udp-passed-back-to-quic` and the new check; forget-unanswered and not-remembered false on `udp-dropped-2`, `-3`, `-asked-once`. Rows and `run.sh`: `docs/app/evidence/page-whole-android/relay-miss-remembered/fix/`. A paused server stands in for a loaded host's slow handshake.
Page corrected in place (§The miss forgotten: table, the first build's gap, the checks; verdict and plain prose). m3 left as a minor (the relay probes per TCP session, the browser per page).
Gate: `scripts/gate.sh` (and `--no-browser`) stops at prerequisites here: no `client/transport/wasm/pkg` and building it needs a toolchain target and binaryen this container lacks (not installed, per the procedure); CI did not run. Run instead: `cargo test -p loopback-relay` 2 passed, `cargo fmt --check` clean, comment budget ok, line docs within size. Merged in a scratch tree onto `claude/app-studies-gather`: `docs/lines/app.md` and `docs/app/README.md` conflict, from PR 1001's commits as on the parent (m2: merge 1001 first); `app.md` within 12 288 bytes on either side.
For the owner: when one connection attempt was slow, the relay used to make the visit that suffered it and the next one take the slower way before trying the fast way again; now the slow visit itself tries the fast way quietly, so only that one visit goes the slow way, as in the browser viewer.
