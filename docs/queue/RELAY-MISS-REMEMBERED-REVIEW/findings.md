# RELAY-MISS-REMEMBERED-REVIEW: findings (2026-12-26)

Blind review of draft PR 1003, `claude/relay-miss-remembered` `b8d46921c`, against its parent `7268ee38d`
(`claude/app-relay-one-endpoint`, PR 1001). The reviewer wrote none of it.

## Reruns here (*measured*, this cloud container, loopback)

Fixture: `relay_checks.sh` as on the tip (series of `gen_live_cell_fixture.sh`, 64 frames of 256 KiB; the server's UDP
dropped by one `iptables` rule); `series-server` and `loopback-relay` built `--release` from the tip. One run per arm, a
behaviour check, no time quoted. Rows beside this file, one folder per arm; the script is `mutants.sh`.

| Arm | Checks false |
|---|---|
| tip `b8d46921c` | none (12 of 12) |
| parent `7268ee38d` (its `lib.rs`, the tip's script) | `udp-passed-back-to-quic` |
| no-forget, no-probe (the author's) | `udp-passed-back-to-quic` |
| forget-unanswered (the author's) | `udp-dropped-3`, `udp-dropped-asked-once` |
| not-remembered (the author's) | `udp-dropped-2`, `udp-dropped-3`, `udp-dropped-asked-once`, `udp-passed-back-to-quic` |
| probe awaited, not spawned (this review's) | `udp-dropped-2`, `udp-dropped-3` |

The author's summary is reproduced exactly. `cargo test -p loopback-relay`: 2 passed. Comment budget: ok on both files.
Nothing outside the brief changed: `lib.rs` (the probe, `dial` split out, `&Shared` → `Arc<Shared>` for the spawn, one
test line reflowed by rustfmt), `relay_checks.sh`, the evidence page, its rows, the line doc; `native_client` untouched.
CI: no check run on `b8d46921c` (read by `gh api`); the gate was not run by this review.

## B1: the relay does not probe beside the session that missed; the browser does

`client/transport/downloader.js` `dialEither` (on the tip), verbatim:

```
    next = await (await carrier(other)).connect(dial.url, dial.certHash, options).catch(() => { throw e; });
    overWebSocket = !overWebSocket;
    if (first) void remember(host, overWebSocket);
  }
  if (first && overWebSocket) void probe(host, webTransport);
```

The page whose own dial just fell back has `overWebSocket` true when it reaches the last line, so it probes at once. The
relay's `probe` is spawned only in the `contains(&network)` branch: the session whose dial timed out inserts the network
and goes over TCP with no dial beside it. A reader moved to TCP by one slow handshake (the brief's case, the 4 852
sessions) therefore spends **two** sessions on TCP before QUIC (the miss, then one session that probes), where the
browser's rule spends one (*derived* from the code; the rows show session 4 probing, session 1 not:
`tip-1/relay-dropped.log`). The page says "(a) the browser's rule", "This is the rule the browser viewer already keeps",
and lists two differences, not this one. The brief's plan (a) reads "once a session is up over TCP one QUIC dial in its
background", which covers the session that missed.

A variant with `tokio::spawn(probe(session, shared.clone(), network));` also after the `insert` was run here through the
tip's checks: 12 of 12 (`scratch`, rows not kept: no check tells the two apart). So the fix is one line, and it needs a
check of its own. Fix rows appended: RELAY-MISS-REMEMBERED-FIX and its review.

## Minors (for the gathering row)

* **m1** `udp-passed-back-to-quic` counts on session 3's probe staying unanswered after the rule is removed: session 3
  ends in about 60 ms (`tip-1`), the rule goes, and its probe still has most of its 1 s. It holds because quinn's first
  Initial retransmit comes at its PTO from the 333 ms initial RTT, at about the deadline (*theory*, quinn's defaults, not
  read in this review's run). A longer `QUIC_DEADLINE` would let it answer, send session 4 over QUIC and make the check
  false (`tcp` 3). A line in the script, or counting from the log's "forgotten" line, would say so.
* **m2** PR 1003 into `claude/app-studies-gather` (`789a547ae`) carries PR 1001's commits: 1001 is open and not in the
  target. Merge 1001 first.
* **m3** The relay probes on every session the memory sends over TCP, the browser once per page: on a network that drops
  UDP that is one unanswered 1 s dial in the background per visit (*theory*; the page says it). No change asked.
