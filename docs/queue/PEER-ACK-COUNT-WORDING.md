state: done
started: 2026-12-26 23:47 UTC
heartbeat: 2026-12-27 00:23 UTC
by: w8yZcKNr
outputs: claude/release-next edf816bd5 (7593b506e), PR 1021 (draft), CI green

## Resume

2026-12-27 00:04 UTC: 00:04 CI gate (product) failed on a transient 503 in deploy/seccomp-uring.sh --check; reran failed jobs of run 52028157972; next: read CI, then done
2026-12-26 23:57 UTC: 23:57 CI failed on line-doc size; fixed in edf816bd5d; next: read CI, then done
2026-12-26 23:48 UTC: 23:48 wording + line doc pushed (d377e5bb06); local gate stops at missing WASM build (no wasm-pack here); next: read CI on PR 1021, then done
2026-12-26 23:48 UTC: 23:48 edit pushed on claude/release-next 7593b506ec; next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/PEER-ACK-COUNT-WORDING/gate.log, push log, line doc, done
2026-12-26 23:47 UTC: claimed. Next: the brief.

## Result

Done on `claude/release-next` (PR 1021, draft): `7593b506e` corrects the two sentences, `edf816bd5` the line doc's date.
* `server/src/transport/server.rs`, the doc comment of `peer_ack_every_ten_cuts_a_quinn_client_s_acks`: under `cubic-restart`
  the client "already ACKs less often than one in 10 packets on loopback (about one in 74 measured)"; still one clause.
* `docs/native/evidence/computer-receive-cost.md` §5.5: the same wording with the measured numbers (80–81 ACKs for 5 921
  datagrams, 3 rounds interleaved; one 4-core cloud container, debug build, loopback only), the raw rows cited by the ledger
  commit `e4ebd3624` that adds `acks.tsv`, and the old wording kept as "first written 'about once in 10', corrected".
* Nothing else changed; the conclusion (the flag changes almost nothing for a quinn client under `cubic-restart`) stands.
* Gate: the local run stops at the WASM prerequisite (no wasm-pack in this container; nothing installed); fmt on the edited
  file and the comment budget pass. CI on PR 1021: the first run failed because my line-doc entry pushed `docs/lines/native.md`
  past 12 288 bytes (fixed by moving the note into its date line); the next failed on a 503 fetching Docker's seccomp profile
  in `deploy/seccomp-uring.sh --check` and its failed jobs were re-run ; the re-run passed: CI green at `edf816bd5`.
* Started at 23:47, before the row's 00:15 not-before (ledger.py take handed it out; its needs were met).
For the owner: a number in one test comment and one evidence paragraph was wrong by a factor of seven — the quinn client
sends one ACK per ~74 packets, not per 10 — and is now right; nothing about the server's behaviour or the decision changes.
