state: started
started: 2026-12-30 22:19 UTC
heartbeat: 2026-12-30 22:52 UTC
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
