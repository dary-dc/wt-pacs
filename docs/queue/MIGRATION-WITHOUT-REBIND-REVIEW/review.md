# Review of `lab/migration/` (PR 1104, `claude/migration-without-rebind` at `18be98800f`)

Blind: this session wrote none of the work. Run first, then read.

**Fixture** (all rows here): one cloud container, Linux, 4 cores, iproute2 6.1 installed for the run, root; veth, no
loss, no delay, IPv4; debug build of `lab/migration` with its own lock (quinn 0.11.11, quinn-proto 0.11.19, quinn-udp
0.5.16, the release's versions). Behaviour only: no time here is a phone's.

## 1. As written (*measured*, 2026-12-30)

`cargo build && ./run.sh`: 25 of 25 pass in 8.7 s ([`rows/as-written.txt`](rows/as-written.txt)). `moves` at 2.01–2.11 s,
the same port on `10.2.0.2`; `silent-keep-alive` at 2.50–2.54 s; the controls as the README says.

## 2. Each cause removed (*measured*; mutants built from a scratch copy by [`rows/mutants.py`](rows/mutants.py), run with `BIN=… ./run.sh`)

| cause removed | case | result | caught? |
| --- | --- | --- | --- |
| the address bound (wildcard → `10.1.0.2`) | `moves`, `silent-keep-alive` | 10 of 10 FAIL: no new address, timed out | yes |
| the keep-alive dropped | `silent-keep-alive` | 5 of 5 FAIL: timed out | yes |
| a keep-alive added | `silent` | 5 of 5 FAIL: moves at 2.50–2.52 s | yes |
| `Endpoint::rebind` to a new wildcard socket 2.5 s in | `stays` | 5 of 5 FAIL: moves, new port | yes |
| the same rebind | **`moves`** | **5 of 5 pass**, `10.1.0.2:38677 -> 10.2.0.2:34929`: a new port | **no** |
| the pause dropped (`SILENT_SERVER_QUIET` empty), 20 runs | `silent` | 13 of 20 FAIL (moved 2.05–2.10 s, an owed ACK) | yes, by the 5-run suite all but (7/20)^5 ≈ 0.5 % of the time (*derived*) |
| the same, 20 runs | **`silent-keep-alive`** | **20 of 20 pass**, though 9 of 20 moved at 2.02–2.10 s, by an owed ACK, not the keep-alive (3.52–3.59 s in the other 11) | **no** |

Rows: [`rows/mut-*.txt`](rows/).

**Two gaps.** (a) The brief's mechanism is "on the same socket and port", and the program prints the port but does not
assert it: `moves` passes with a rebind added, so the case that is the point of the work cannot tell its claim
("without rebind") from the mechanism it rules out. (b) `silent-keep-alive` must show "nothing arrives until the client's
keep-alive leaves; then it moves"; the program asserts only "it moves", so with the pause dropped it passes on an
ACK-driven move. Both are one-fact assertions on data the server already holds (`Seen.from/last` ports, `moved_after`).

## 3. A pass without a migration, or by an uncounted second connection

None found (*read*, `src/main.rs`). `new_address` is a change of `remote_address()` within one accepted connection,
which quinn-proto makes only by `migrate` (below); a second connection is accepted by the same loop and counted
(`handshakes = seen.len()`), and the server's 100 numbers after the move are read by the client on the stream opened
before the cut, closing with code 0 only when none skipped or restarted. The accept loop waits 2 s after a connection
ends, so a connection later than that would go uncounted, but then the client's stream could not have finished on the
first one and the case's other facts fail.

## 4. What can be taken out with the proof intact

Nothing the table needs is missing; these serve no row of it (*read*):
* `src/main.rs:241`, `:244`: the client's two `println!("ended: …")`; `run.sh` reads only `connected` from `client.txt`.
* `src/main.rs:155`: `server's 0..{sent}` and the `sent` counter (`:188`, `:212`, `Seen.sent`): printed, never asserted.
* `run.sh`: the `BIN`, `RUNS` and case-name knobs (convenient; this review used `BIN`); the two `until` loops have no
  bound, so a client that never connects hangs the run instead of failing it.
* `moved_after` and its `at X s` serve only the README's narrative today; gap (b)'s assertion would give them a use.
`NO_MOVE_BY`/`NEVER_MOVED` serve: without them the "`wifi` never deleted" mutant never ends.

## 5. Each sentence about quinn or the kernel (*source*, checked in the registry copies of the locked versions)

All hold: `local_ip` "only populated for the server case" (`quinn-proto connection/mod.rs:142–144`); `local_ip: None`
at connect (`endpoint.rs:382–385`); `src_ip: self.local_ip` at `:881`, `:1015`, `:1073`; quinn-udp sets a source only
`if let Some(ip) = &transmit.src_ip` (`unix.rs:639–640`); the migration condition at `:3043–3045`; a client drops a
packet from a new remote (`:1131`, `remote_may_migrate` is `false` for a client, `:3825–3829`); the keep-alive timer is
set only on an authenticated packet received (`:1938`, `:1995–2000`) and on its own firing (`:1205`). "quinn drops a
failed send and goes on": quinn 0.11.11's tokio socket calls `UdpSocketState::send`, which logs any error but
`WouldBlock` and returns `Ok(())` (`quinn-udp unix.rs:207–219`). One nit: `Connection::local_ip` is a private field,
not a method.

## Verdict

Does not hold as asserted: the observations are right and the sources are right, but two causes the brief names (a
rebind, the pause) can be removed without the case that rests on them failing. One fix row and its review appended:
MIGRATION-WITHOUT-REBIND-FIX, MIGRATION-WITHOUT-REBIND-FIX-REVIEW. Nothing merged.
