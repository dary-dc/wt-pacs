# PAGE-WHOLE-RETURN-FIX-REVIEW: findings (2026-12-26, blind: the fix's status file is by another session)

Read: `claude/page-whole-android` at `80a7ca331`, the row's commits `02d9cb4c3` (fix, workflow `[return]` mode),
`42014eb85` (pre-registration, host check), `2f5a990f4` (host rows, counted commit), `80a7ca331` (results, line doc).
The `[ios]` commits on the same branch are another row's and are not reviewed here.

## Checked
* **Pre-registered before the first counted run** (*measured* from git): the page at `42014eb85` (07:22 UTC); the counted
  run 51915619804 at `2f5a990f4` (07:28). The host's first try (closed at 45.2 s) came before it and is disclosed; the
  bound was raised before any counted run; runs 51914393919, 51915002343, 51921986566 cancelled and named.
* **The rows are what the page says** (*derived*, recomputed from `lab/page-whole/rows/return-51915619804/app.jsonl`):
  fix 1555, 1469, 1534 ms (median 1534); parent 1470, 1512, 2022 ms (median 1512); run order by the relay log's clock
  fix, parent / parent, fix / parent, fix = `random.Random(20261227 + round)` for rounds 1 to 3. Fix: `session 1 ended:
  connection lost: timed out` 45.09, 45.10, 45.14 s after the page's last ask, the next session 16.5 to 16.7 s later,
  open-to-ask 0.24 s and ask-to-frame 0.87 s in round 1. Parent: the ask and the loss in the same millisecond, the new
  session 0.57 to 0.80 s later. Every number in §The return's fix §Results recomputes.
* **The claim stays in its fixtures**: one API 36 emulator, WebView 133, one runner, behaviour and order only; F2 is
  reported refuted, not softened, and the same-day action (PAGE-WHOLE-RETURN-READY and its review) is appended.
* **Claims rerun** (*measured*, this container, `relay_checks.sh` at `80a7ca331`, series-server and loopback-relay
  `--release`, rustc 1.100.1 not the workflow's 1.97.0, node 22.24): 10 of 10 pass, `lost-ends-the-session`
  `closed_ms` 45031 (`rerun-fix.jsonl`).
* **Mutant redone**: the workflow's own `sed` (the `connection.closed()` arm taken out), rebuilt: `lost-ends-the-session`
  fails alone, 9 others pass (`rerun-mutant.jsonl`). The parent arm is that mutant; a one-arm `select!` is the original
  loop's behaviour, so the parent is the true parent.
* **Nothing outside the brief changed**: `lab/loopback-relay/src/lib.rs` (8 lines), the workflow's `[return]` mode (the
  other steps gated off only in that mode), `fill.mjs`'s `UNTIL_CLOSED_S`, one host check, the evidence page, the line doc.
  No line of `client/`.
* **The simpler form**: option 1 was taken, the simplest of the three; nothing smaller gives the behaviour.
  `cargo test -p loopback-relay` and `scripts/comment_budget.sh` green.

## Not run
* `scripts/gate.sh --quick --no-browser`: stops at its prerequisites (`client/transport/wasm/pkg/transport_wasm_bg.wasm`
  missing; building it would install a toolchain); log `gate.log`. CI ran no check on `80a7ca331`.

## Minors (none blocks)
* **m1** `app.jsonl`: all six rows carry `"round": 1`; the round is recoverable only from file order and the relay log's
  clock. The next `[return]` run should write the workflow's round.
* **m2** (*theory*, not measured): `writer.abort()` now also runs when the server closes the connection itself, dropping
  frames already in the 64-deep outbox that the parent would still have handed to the page. The page re-asks what it is
  owed on the new session, so this costs a re-ask, not a wrong picture; no case here shows it.
* **m3** The relay closes the page's socket without a Close frame (the page sees 1006); the downloader re-dials on any
  closure, as the emulator's log shows, so nothing follows from it now.

ready to merge: claude/page-whole-android, 80a7ca331
