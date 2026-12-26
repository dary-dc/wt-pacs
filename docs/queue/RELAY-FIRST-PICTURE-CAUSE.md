state: done
started: 2026-12-26 16:35 UTC
heartbeat: 2026-12-26 17:02 UTC
by: n5ttPSgh
outputs: claude/relay-first-picture 576abb791, PR 1002

## Resume

2026-12-26 16:48 UTC: Run 51977163871 building (demo series step). Next: on completion download artifact relay-first-picture, commit rows, write Results.
2026-12-26 16:43 UTC: Draft PR 1002 into claude/page-whole-phone-kit. Run 51977163871 in progress; next: wait (gh api runs/51977163871), artifact, results.
2026-12-26 16:43 UTC: Trace code pushed 43775fe40; run 51977163871 (relay-first-picture.yml) in progress. Gate not runnable here (no wasm-pack: client/transport/wasm/pkg missing). Next: wait for the run, download artifact, commit rows under docs/app/evidence/relay-first-picture/run-51977163871, write Results.
2026-12-26 16:42 UTC: Protocol pushed c2124fd4b (claude/relay-first-picture). Next: gate --quick, then push the trace code + .github/workflows/relay-first-picture.yml (fires the run), read its artifact.
2026-12-26 16:36 UTC: Reading the source; branch claude/relay-first-picture at 35379e6c1 (not yet pushed). Next: theory page, then traced run.
2026-12-26 16:35 UTC: claimed. Next: the brief.

## Result

Theory from the source, then one traced run (run 51977163871, `43775fe40`; protocol pushed before it at `c2124fd4b`): arms (a) relay and (b) the web view's own WebTransport, one Android 36 emulator, software paint, 4 interleaved rounds, 8 of 8 visits counted, all frames exact. Emulator times, (a) − (b) only; none a phone's.
The dry run's 0.8 to 1.0 s gap is not reproduced: first picture (a) − (b) −212, −4, +384, −421 ms (under 0.3 s in 3 of 4, the pre-registered "not reproduced"). The page's start and the software paint each swing 0.3 to 0.6 s between visits of either arm: that was the dry run's gap.
The relay's one cost, one sign in every round: the segment to frame 0's last byte, +29 to +145 ms (mean 79), its store-and-forward of the whole 1.21 MB frame (theory ≈ 0.12 s). Its QUIC dial connects 3 to 5 ms after the page's socket: the dry run's 0.98 s between relay and server logs was the two clocks.
Corrected in place: the cost page's first picture is timed from the page's connect, not its load.
Action: RELAY-FORWARD-AS-READ (forward each read as it lands, removing the whole-frame buffer) and its review appended to queue-measure-2026-12-22.md.
Gate not run here (the container lacks the WASM client's build); CI's gate does not run on this branch. Lab code only.
Outputs: docs/app/evidence/relay-first-picture.md and its rows; claude/relay-first-picture 576abb791; draft PR 1002 into claude/page-whole-phone-kit.
