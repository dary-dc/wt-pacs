state: done
started: 2027-01-02 12:25 UTC
heartbeat: 2027-01-02 12:31 UTC
by: HNzmfsv7
outputs: claude/websocket-unsent-mark, 15d4a82ce5, PR 1119

## Resume

2027-01-02 12:30 UTC: 2027-01-02 12:30 UTC: c78abd6b47 code+test, 15d4a82ce5 line doc on claude/websocket-unsent-mark, draft PR 1119 into claude/ordered-list-only; gate log pushed (product part's prerequisite missing here, server steps green by hand). Next: read CI, then ledger.py done.
2027-01-02 12:27 UTC: 2027-01-02 12:27 UTC: c78abd6b47 on claude/websocket-unsent-mark: UNSENT_LIMIT set in accept, test asserts 128 KiB, both mutations fail it. Next: loopback SIOCOUTQNSD test (optional), gate, line doc, draft PR into claude/ordered-list-only.
2027-01-02 12:25 UTC: claimed. Next: the brief.

## Result

**Done.** `TCP_NOTSENT_LOWAT` = 2 × `SHALLOW_SEND_BUFFER` (128 KiB, `UNSENT_LIMIT`, u32) on each accepted WebSocket socket in `websocket.rs` `accept`; no setting, no flag. `room()`'s comment, `docs/WIRE.md` §The list and the glossary (*unsent limit*; "mark" is already the page's check) corrected. Draft PR 1119, `claude/websocket-unsent-mark` into `claude/ordered-list-only` (c78abd6b47 code, 15d4a82ce5 line doc).
Lines: product +8 −2 (websocket.rs +7 −1, link.rs +1 −1), test +3 −1, docs +6 −2 (line doc trimmed to stay under 12 288 B).
Checked (measured, loopback, this container, kernel 6.18.44): `an_accepted_socket_probes_a_silent_peer` reads 131 072 back; mutated, the line removed reads 0 and the value halved 65 536, both fail. Server tests default (206) and telemetry (212), no-io_uring and lab-levers checks, comment budget, personal paths green; links: the same 3 unresolved as before, none in a changed file.
Not run: the gate's product part stops at its prerequisite here (the WASM client is not built; building it downloads toolchains); no CI runs on a PR into `claude/ordered-list-only` (none appeared on 15d4a82ce5). Log: `docs/queue/WEBSOCKET-UNSENT-MARK/gate.log`.
Optional loopback SIOCOUTQNSD test not built: the review's §5 rerun already measured the bound (mark + one segment); the test checks the value only.
For the owner: on the lists-only branch, the server now tells the kernel to keep at most about 128 KiB of a WebSocket reader's frames waiting unsent, instead of up to 4 MiB; so when the reader jumps, the new frame waits behind about a tenth of a second of old data at 20 Mbit/s rather than up to a second or more. Today's product is untouched; whether it gets the same line is yours.
