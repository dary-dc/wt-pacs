# RELAY-MISS-REMEMBERED-FIX-REVIEW: findings (2026-12-27)

Blind review of draft PR 1003, `claude/relay-miss-remembered` `5392578a8`, against `b8d46921c` (the tip
RELAY-MISS-REMEMBERED-REVIEW read). The reviewer wrote none of it. **No blocker: ready to merge: `claude/relay-miss-remembered`, `5392578a8`**
(into `claude/app-studies-gather`, after PR 1001, m4).

## The rule against `dialEither`'s (*derived* from the code)

`client/transport/downloader.js`, verbatim: `if (first && overWebSocket) void probe(host, webTransport);`, reached both
after the page's own fallback and when the memory sent it. `lab/loopback-relay/src/lib.rs` now, verbatim:

```
        if shared.udp_dropped.lock().unwrap().contains(&network) {
            tokio::spawn(probe(session, shared.clone(), network));
        }
        over_websocket(session, page, &shared.upstream, ask).await
```

after the `if !contains` dial block, so it runs after the miss's `insert` and for a remembered network alike: the same
point in the flow as the browser's last line. B1 closed; one spawn, not two; `probe` unchanged. Diff over `b8d46921c`:
`lib.rs` (+4 −2 and the probe's doc line), `relay_checks.sh`, the page, its rows, the line doc. Nothing else moved.

## Reruns here (*measured*, this cloud container, 4 CPUs, loopback)

Fixture: `relay_checks.sh` as on `5392578a8` (series of `gen_live_cell_fixture.sh`, 64 frames of 256 KiB, UDP dropped
by one `iptables` rule, the server paused by `SIGSTOP` for the new check); `series-server` and `loopback-relay` built
`--release`. One run per arm, behaviour only, no time quoted as a reader's. Script `arms.sh`, rows one folder per arm,
`summary.txt`.

| Arm | Checks false |
|---|---|
| fixed `5392578a8` | none (13 of 13) |
| fixed, 4 busy loops beside it, twice | none, none |
| `b8d46921c`'s `lib.rs` | `slow-handshake-next-over-quic` |
| miss-only (this review's: the spawn on the miss path only) | `udp-passed-back-to-quic` |
| no-probe, no-forget | `udp-passed-back-to-quic`, `slow-handshake-next-over-quic` |
| forget-unanswered, not-remembered | `udp-dropped-2`, `udp-dropped-3`, `udp-dropped-asked-once` |

The author's `fix/summary.txt` is reproduced exactly. `cargo test -p loopback-relay` 2 passed, `cargo fmt --check`
clean, comment budget ok, `docs/lines/app.md` 12 280 bytes (≤ 12 288).

**Not timing-bound** (the brief's ask): on `b8d46921c` the new check is false whatever the timing (session 2 is sent
by the memory, `tcp` 2). On the fix its one timing is the dial beside's own 1 s deadline against the script's 0.1 s poll
before `SIGCONT`: answered 84 ms after the miss with 4 busy loops beside it (`fixed-loaded-1/relay-slow.log`), so a
margin of about 0.9 s; the 5 s wait bounds only a failure. quinn's retransmit (the earlier m1) plays no part.

## Not run

`scripts/gate.sh --quick --no-browser` stops at prerequisites: no `client/transport/wasm/pkg` (its build needs a
toolchain target this container lacks; nothing installed, per the procedure). CI: no check run on `5392578a8` (`gh api`).

## Minors (for the gathering row)

* **m1** `until grep -q 'no QUIC answer' …` before `SIGCONT` has no bound: a relay that never logs the miss (its text or
  deadline changed) hangs the script with the server stopped instead of writing a false row.
* **m2** The page's "so its pass does not ride on a timing" overstates by the margin above: say the dial beside has 1 s
  from the miss and answered in under 0.1 s here.
* **m3** A third difference from the browser's rule, not moved by the fix: on a QUIC refusal the relay goes over TCP and
  remembers nothing; the browser falls back only on an unreached dial (`client/contract/clauses.ts`: "a refusal is not").
* **m4** (carried m2) PR 1003 holds PR 1001 (`7268ee38d` is its ancestor); merged onto `claude/app-studies-gather` alone it
  conflicts in `docs/app/README.md` and `docs/lines/app.md`, the same two files as PR 1001 alone. Merge 1001 first.
* The earlier m3 (a probe per TCP session, the browser's per page) stays as the page names it.

## In plain words

The fix does what it should: when one connection attempt is slow, the relay now tries the fast way quietly during that
same visit, so the next visit is fast again, as in the browser viewer. The new test catches the old behaviour and does
not depend on luck with timing. It is ready to merge once the change it sits on (PR 1001) is merged first.
