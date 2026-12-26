state: done
started: 2026-12-26 13:38 UTC
heartbeat: 2026-12-26 13:49 UTC
by: pprc3A3J
outputs: claude/host-serves-probe-page 1a96ec486, PR 986

## Resume

2026-12-26 13:46 UTC: 1a96ec486 pushed: fix, tests, 4 mutants killed (incl. one the first test missed), smoke.mjs passes, docs; next: gate --quick --parts lab (full gate needs the WASM build, absent here), then done
2026-12-26 13:40 UTC: a439eeada pushed (B1 bound, B2 per-connection handshake, m1 asserts, tests pass); next: mutants, smoke.mjs, gate --quick, docs, PR 986 note
2026-12-26 13:38 UTC: claimed. Next: the brief.

## Result

Fixed on `claude/host-serves-probe-page` at `1a96ec486` (PR 986 updated), in `serve.py` and `probe_page_test.py` only, plus lab-host.md §5 and the line doc.
B1: `/frame/<bytes>` answers 404 past `FRAME_MAX_BYTES` (4 MiB; the page asks 262 144). B2: the listening socket stays plain; `TlsServer.finish_request` does the handshake in each connection's own thread under a 30 s socket timeout, a failed handshake dropped silently.
m1: the job's whole output holds no `TLS_DIR` path; `$RESULTS` holds only the stubs' log.
Tests (measured, this container, loopback, `docker`/`ss` stubbed, Python 3.13): five pass; a 400 MB frame refused; with a silent TCP peer held, a page fetched under 1 s and the 3 s job ended within 1 s of its time.
Mutants, each killed: bound removed; handshake back on the listening socket; the path echoed (first survived, as the test read only the lines after the URL; fixed); the key written to `$RESULTS`.
`node smoke.mjs` passes (a rerun within 60 s fails on the echo port's TIME_WAIT: pre-existing, not this change).
Gate `--quick --parts lab` green (log in docs/queue/HOST-SERVES-THE-PROBE-PAGE-FIX/); product and native not run here (the WASM build is absent); CI's run on PR 986 owed a read.
Not done (minors left to the gathering row): m2 (IPv4 only) and m3 (the Server header). Nothing on the lab host or a phone.
For the owner: the page server the phone test will reach on the public host could be made to eat all memory with one request, and one silent connection froze it for everyone. Both are closed now: big asks are refused, and each visitor's connection waits on its own, so a stray scanner cannot stall the page or keep the job running past its time. The review row decides whether it merges.
