state: done
started: 2026-12-26 06:44 UTC
heartbeat: 2026-12-26 07:07 UTC
by: W1rbGytS
outputs: claude/sitting-c-tools, 7fe193cac, PR 965

## Resume

2026-12-26 07:02 UTC: all items pushed: B1 69d2102cf, m1 daf23667b, line doc 7fe193cac; ledger: mutants, m1/m2 wording, B14 ids from run 51911433721 (7fe193cac) on PHONE-SITTING-C.md; waiting on CI gate run 51911437896, then ledger.py done
2026-12-26 06:49 UTC: B1 69d2102cf, m1 daf23667b, line doc 7fe193cac (merged size 12 286); mutants logged on ledger; gate here stops at prerequisites (no WASM build: would install a toolchain), its steps for this change run by hand green; next: sitting-c-server run on 7fe193cac, its ids and m2 on PHONE-SITTING-C.md
2026-12-26 06:47 UTC: B1 at 69d2102cf, m1 tests at daf23667b (each mutant fails); next: m2 and B14 ids on PHONE-SITTING-C.md from sitting-c-server's run on the tip, mutants log in docs/queue/SITTING-C-TOOLS-FIX/
2026-12-26 06:46 UTC: B1 fixed at 69d2102cf (note_sent adds whole, tests 4800, README limits); next: m1 boundary tests in lab/phone/link_facts_test.py, m2 on PHONE-SITTING-C.md, mutants log, B14 ids from sitting-c-server run
2026-12-26 06:44 UTC: claimed. Next: the brief.

## Result

B1 fixed on `claude/sitting-c-tools` at `69d2102cf` (PR 965, draft, not merged): `note_sent` adds each `on_sent` whole; `call_bytes` and the same-now branch are removed. Source, quinn-proto 0.11.19 `connection/mod.rs` 934–937: "`self.path.congestion.on_sent(now, buf.len() as u64, last_packet_number);`", called once per `poll_transmit`, after its last packet. Both cc tests now assert 4 800 B for three calls of 1 200, 2 400 and 1 200 B. Mutant "same-now growth subtracted" (`9ffb88d6b`'s code) fails both tests.
`lab/phone/README.md`'s limits are rewritten from the source. All three err high: ack-only packets are counted, though quinn counts them as 0 bytes in flight (`packet_builder.rs` 221–224); a lost MTU probe leaves quinn's count with no congestion event (1734–1737, 1825–1828); one send time is kept per `now`.
m1 at `daf23667b`: four boundary tests, and each mutant fails (bound `<`, wake `>=`, quarter `>=`, no min-RTT guard). Logged in `docs/queue/SITTING-C-TOOLS/mutants.md`. m2 and m1's quarter are reworded, with dates, on `PHONE-SITTING-C.md` to match the reader.
B14 was rebuilt at `7fe193cac` (run 51911433721). Its tag and ids are recorded in place on `PHONE-SITTING-C.md`: amd64 `sha256:905bdc13…`, arm64 `sha256:0de81502…`. I checked that the SHA256SUMS pass and that each config blob hashes to its id and names its arch.
Checks: `cargo test -p cc-classify -p server-telemetry` and `-p series-server --features telemetry` green; lab/phone tests OK; comment budget ok; the merged line doc is 12 286 B. The local gate stops at its prerequisites: building the WASM client would install a toolchain, so it was not built. CI's gate run 51911437896 on `7fe193cac` is green (product, lab, native, deploy, parts).
Fixtures: made rows and unit calls only. Nothing ran on a phone, the lab host or a live server.
For the owner: the server's count of bytes in flight, used to decide whether a delay sample is "quiet", could undercount by up to about 29 kB. It no longer does. The tool now counts each send exactly as the network library reports it, and its remaining errors only make it stricter about what counts as quiet. The test server image was rebuilt with this fix. SITTING-C-TOOLS-FIX-REVIEW is next.
