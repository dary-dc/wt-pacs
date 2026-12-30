state: done
started: 2026-12-30 22:19 UTC
heartbeat: 2026-12-30 23:08 UTC
by: hx6hYv72
outputs: claude/migration-without-rebind 18be98800f, PR 1104

## Plan

Decided by the brief: two namespaces, links `wifi`/`lte`, one Rust program (`server`, `client`) on quinn as the release locks it (quinn 0.11.11, quinn-proto 0.11.19 in `Cargo.lock`), five cases.
1. `lab/migration/` as its own crate (own `[workspace]`, so the lab workspace and the gate are untouched), deps: quinn, rustls, rcgen, tokio, anyhow only.
2. Server: accepts, counts handshakes, records each `remote_address()` change, one bi stream: sends numbered u32 messages each 10 ms, reads the client's; silent cases pause until acked (poll `stats().path` / `congestion window` not usable: use a quiet gap after the client stops reading → server waits for no bytes in flight via `Connection::stats()`), then sends again after the cut.
3. Client: `--bind 0.0.0.0` or the `wifi` address, `--keep-alive`, `--send`; reconnect case dials again from the wildcard after close.
4. The server process asserts the case's claim and prints one line per run; exit status per case.
5. `run.sh`: makes namespaces per case (prefix by case and run), cuts `wifi` 2 s after the client connects, runs 5 x 5 side by side, prints the table; re-execs itself under `unshare` when not root.
6. Mutants: the controls (bound address) and no keep-alive are the mutants the brief names; also try one with `rebind` added to see it still passes (a rebind is not needed, not forbidden) – noted only.
Checked by: all 25 runs pass in ~1 min here; each case's assertion fails when its cause is swapped. README with the plain-prose explanation.

## Resume

2026-12-30 22:52 UTC: 22:52: CI gate (lab), deploy, parts green on 18be98800f; gate (product) still running. Next: ledger.py done.
2026-12-30 22:43 UTC: 22:43: waiting on CI for PR 1104 (18be98800f); result drafted. Next: ledger.py done.
2026-12-30 22:32 UTC: 22:32: PR 1104 draft, branch at 18be98800f; local gate stopped at prerequisites (WASM client unbuilt; installing its tools not done); reading CI on the PR next, then done.
2026-12-30 22:31 UTC: 22:31: lab/migration complete at b68966226e (25/25, mutants recorded in README). Next: docs corrected in place (native quic-part-levers §1.6, native design §2, app decision 'migration' row, app README), line doc, gate, draft PR.
2026-12-30 22:25 UTC: 22:25: lab/migration pushed (program, run.sh), 25/25 pass in 9 s here. Next: mutants, README, line doc, PR. cd lab/migration && cargo build && ./run.sh
2026-12-30 22:19 UTC: claimed. Next: the brief.

## Result

Done. `lab/migration/` on `claude/migration-without-rebind` (18be98800f), draft PR 1104 into `claude/release-v0`.
One Rust program (server, client; quinn 0.11.11 / quinn-proto 0.11.19 as the release locks) and `run.sh` (two namespaces per run, links `wifi` and `lte`, `wifi` deleted 2 s after the connect; without root under `unshare`, tried as `nobody`).
Measured 2026-12-30, one container, veth, no loss or delay, IPv4, all runs side by side in ~9 s: 25 of 25 pass. `moves`: one handshake, the same port on the new address, numbers in order both ways; `stays` and `silent` time out with no new address; `reconnects`: two handshakes, numbers from 0 again; `silent-keep-alive` moves 2.50–2.52 s in (last receipt ~1.0 s + 1.5 s keep-alive). Behaviour only; no time claimed for a phone.
Mutants (2–3 runs each): no cut fails `moves`; the server's quiet second removed makes `silent` move in 1 of 3 (an owed ACK); a skipped number either way fails `moves`; a `rebind` makes `stays` move, from a new port.
Source (quinn-proto 0.11.19): a client's `local_ip` is "only populated for the server case", so the kernel picks each packet's source; the brief's prior measurement was on quinn-proto 0.11.14, this one on 0.11.19.
Timeouts: idle 3 s, keep-alive 1.5 s (README says why). Packet numbers left out (qlog only).
Docs corrected in place: app decision.md and README (quinn moves on a rebind only), native design §2 and quic-part-levers §1.6 (the keep-alive move, theory → measured on a stand-in; the switch client's C0 run still owed).
Gate: local run stopped at its prerequisites (WASM client unbuilt here; its tools not installed); CI on PR 1104 green (gate lab, gate product, deploy, gate-passed) at 18be98800f.
For the owner: a phone app's QUIC connection can survive Wi-Fi going away with no code at all, as long as its socket is not tied to the Wi-Fi address and it sends something after the change; a client that only listens needs a keep-alive shorter than the idle timeout, or it dies silently. README §For the owner reads each output line and gives the ten commands to try it by hand.
