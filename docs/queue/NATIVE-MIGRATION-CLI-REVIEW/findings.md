# NATIVE-MIGRATION-CLI-REVIEW: findings on `lab/switch-client/` (PR 585, `claude/native-migration-cli` at `d86ab0b3a`)

Blind review, 2026-12-21. Read whole: `src/{main,run,path,wire,netlink,rows}.rs`, `emulate.sh`, `README.md`, the line doc.
Checked against the NATIVE-MIGRATION-CLI brief and against the protocol it is to run, `docs/native/evidence/native-migration.md`
on `claude/native-migration-theory` (§4 arms, §5.1 I1–I7, §5.2). Labels: *measured* (run here), *read* (source read, not run),
*theory*.

**Fixtures and limits.** The cloud container (root; iproute2 installed for the namespaces; no `netem`/`tbf`), debug builds,
quinn 0.11.11 / quinn-proto 0.11.19 / wtransport 0.7.2 as `lab/Cargo.lock` pins. Emulated switch: `emulate.sh` as pushed, a synthetic
series of 64 frames of 256 KiB random bytes, unshaped veth, one run per cell. Loopback runs: the product server `--raw-quic` on
127.0.0.1, a synthetic series of 8 frames of 64 KiB. Nothing here is a time beyond "the rows show it"; no device; the Android
build was not redone.

## What was re-run

* `cargo test -p switch-client` (in `lab/`): 5 pass.
* `emulate.sh`, the worker's 7 cells (pace at 50 ms, frames 0-63): all 7 `ok`, every frame whole, rows in `rows/` here. Each shows
  what the README's table says (`change`, `move socket=1` or `closed conn=0` / `dial conn=1 socket=1`, `answered socket=1`;
  `0rtt_unavailable` for `--zero-rtt`). *Measured*: it works, as the worker found.
* Mutants of my own, 8 (`mutants.txt`): 2 fail a test (no rebind in migrate; no close in reconnect), **6 survive** (M3).

## Whether the two modes differ only in the move

Yes in the code path, with two exceptions, neither large. Both modes share the endpoint, the client config, the bound socket per
change, the rows and the triggers; after the new socket is bound, `migrate` calls `rebind_abstract` and stops, `reconnect` closes
the old connection, rebinds, dials on the same endpoint and asks again what is owed (the brief's design). The exceptions:
(a) only `reconnect` blocks the event loop while it dials, which mis-stamps `ask` rows (M1); (b) `reconnect` closes the old
connection *before* the rebind, so its CONNECTION_CLOSE most likely leaves from the new socket (*read*: `run.rs:192–195`; quinn
0.11.11 transmits from the driver, which handles the `Rebind` event first) — harmless, but not "the old connection abandoned".
quinn's `rebind_abstract` sends `ConnectionEvent::Rebind`, whose handler calls `local_address_changed()` = `update_rem_cid();
ping();` (*read*, quinn-proto 0.11.19 `connection/mod.rs:3141–3144`), so a migrated idle connection probes the new path at once.

## Blocker

**B1. `--trigger stall` fires a change on every ask when `--pace-ms` exceeds `--silence-ms`, with no network change** (*measured*).
`last_heard` is the last media byte (`run.rs:136,140`); the silence check (`run.rs:97`) is `owed() && last_heard.elapsed() >
silence`. At a pace longer than the silence, the moment an ask makes a frame owed, `last_heard` is already older than the silence,
so the next 10 ms tick calls `change`. Loopback, no change of any kind, `--pace-ms 500` (default `--silence-ms 300`), frames 0-7:
`migrate` logged 6 `change silence` rows (6 rebinds), `reconnect` 7 and ended `conns=8` — one connection per frame
(`rows/loopback-*-stall-500.tsv`). The protocol runs E-err at 937 ms ("asks one at a time every 937 ms (the phone's pace)",
native-migration.md §5.2), so every E-err round would be this, not a switch. No test drives the stall trigger (mutants R2, R8
survive). Fix: count the silence from the later of the last media byte and the write of the oldest owed ask (or reset
`last_heard` when an ask is written while nothing was owed); a loopback test at pace > silence with no change, mutated.

## Major

**M1. An `ask` row carries the pace tick's deadline, not the time it was written** (*measured*). `run.rs:91–94` passes
`pace.tick()`'s instant to `send`; `redial` holds the `select!` loop for the whole handshake (`run.rs:200,208`), so a tick due
during it is written after it but stamped before. Re-run `reconnect-0rtt-os-pace`: `ask 1 conn=1` at 56 968 µs, `handshake conn=1
0rtt_unavailable` at 60 072 µs, though `wire::open` returns only after that handshake. The README says `ask` is "an ask was
written". This is the interval the protocol measures (change to first ask answered on the new connection). Fix: stamp at the write
(`Instant::now()`), and a test that every `ask conn=N` follows `handshake conn=N`.

**M2. Two arms the pre-registered protocol runs are not in the tool** (*read*). (i) C0, "do nothing: the connection is left
alone; the socket stays unconnected and unbound" (§4; I1, I7): every socket here is bound to the route's source (`path.rs:30`),
so C0 cannot be run. (ii) E-err's error signal, "`rebind` when the wrapped socket reports a send error" (§4; I4 expects
`ENETUNREACH` at the ask): the tool's `write_error` is the control stream's `write_all` (`run.rs:124`), which quinn completes into
its send buffer and fails only on a closed stream or connection, so it never sees a path's send error; `FirstIn::try_send`
(`path.rs:49`) passes errors through unrecorded. The CLI's brief asked for "the knobs that row will need"; the protocol was written
the same day by another row, so this is a gap between the two, to close before any run. Also for that row: its D1 says "a new
endpoint on a socket bound to the new network"; the tool redials on the same endpoint (better for "only the move differs", but the
protocol should say which).

**M3. The triggers, the resume point and 0-RTT have no test** (*measured*, `mutants.txt`). Surviving: R1 any netlink message
moves the session (OS trigger's source comparison removed); R2 silence counted while nothing is owed; R3 a stale connection's
close triggers a change; R4 a reconnected fill resumed from the first frame of the range, not the first missing one — the claim
of the test named `a_reconnected_fill_resumes_from_its_first_missing_frame` itself, which never checks the fill's `from`; R7
`--zero-rtt` ignored on the redial; R8 `last_heard` not reset at a change. The worker's 8 mutants covered other lines.

## Minor

* **m1. A refused frame is asked again every tick and the run never ends `done`** (*measured*): `Refused` removes the frame from
  `asked` (`run.rs:151`), so the pace arm's next frame is `first + asked.len()`, the refused one again: frames 6-9 of an 8-frame
  series asked frame 8 58 times in 3 s and timed out; a refused fill names only its first frame and also times out
  (`rows/loopback-refused-*.tsv`). Out-of-range input only, but the tool should end with the refusal.
* **m2. A failed redial under `--trigger os` is not retried** (*read*): `self.source` is updated before the dial (`run.rs:189`),
  so no later rtnetlink message differs from it; the run waits to `--timeout-s`. The dial also blocks the loop for quinn's
  handshake timeout if the new path is dead (*theory*).
* **m3. `udp_rx` can count a connection twice** (*read*): after a failed redial the old session stays, and the next change adds
  its bytes again (`run.rs:191`).
* **m4. The emulated pace cells switch while nothing is owed** (*measured*): the script moves the route at the first
  `last_byte`, and at 50 ms pace the next ask comes after the move in every pace cell (pushed and re-run), so they show the
  move or reconnect, not an in-flight frame recovered; the fill cells and the loopback tests (pace 1 ms) do.

## Notes

* **n1.** No gate step or CI job builds or tests `lab/switch-client` (the lab workspace); the gate here stops at its prerequisites
  (no WASM pkg; `gate.log` here, `--brief --quick --no-browser`), as for the worker; no check runs on `d86ab0b3a`. Comment
  budget: `scripts/comment_budget.sh` ok over the branch.
* **n2.** `0rtt_unavailable` is confirmed by source, not only observed (*read*): the server builds its TLS with wtransport 0.7.2's
  `build_default_tls_config` (`server/src/transport/server.rs:286`), which sets no `max_early_data_size`, and quinn-proto says
  "If `max_early_data_size` is not set to `u32::MAX`, the server will not be able to accept incoming 0-RTT data."
  (`crypto/rustls.rs:435–436`). Once it can: quinn says of a rejected 0-RTT, "the existence of streams opened and other
  application data sent prior to the handshake completing will not be conveyed to the remote application"
  (`quinn/src/connection.rs:99–101`); the redial's re-asks would be lost and, under `--trigger os`, the run would wait to its
  timeout (*theory*; untested, M3 R7).
* **n3.** Under `--trigger os` any change of the route's source address counts, an IPv6 temporary address's rotation included
  (*theory*).
