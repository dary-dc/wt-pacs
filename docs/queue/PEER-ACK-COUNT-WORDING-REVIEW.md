state: done
started: 2026-12-27 01:31 UTC
heartbeat: 2026-12-27 01:32 UTC
by: BZLchASZ
outputs: claude/release-next edf816bd5 (reviewed, ready), PR 1021 (draft), CI green

## Resume

2026-12-27 01:31 UTC: claimed. Next: the brief.

## Result

Ready to merge: `claude/release-next`, `edf816bd5d4a` (nothing to merge: it is on the branch; PR 1021 draft, head unchanged). No blocker, no fix row.
* Scope: `7593b506e` touches only the doc comment of `peer_ack_every_ten_cuts_a_quinn_client_s_acks` (`server/src/transport/server.rs:1329`, in `mod tests`) and one sentence of `docs/native/evidence/computer-receive-cost.md` §5.5; `d377e5bb0` and `edf816bd5` touch only `docs/lines/native.md`'s date line (procedure step 7). No code line changes; no other "once in 10" left on the branch (git grep outside `docs/queue*`).
* The number (*derived* from the *measured* rows, `docs/queue/PEER-ACK-TEST-UNDER-DEFAULT-REVIEW/acks.tsv` at ledger `e4ebd3624`, one 4-core cloud container, debug build, loopback only, 3 rounds interleaved): `cubic-restart` at its default, 81, 80, 80 client ACKs for 5 921 datagrams each, 5 921/81 = 73.1 and 5 921/80 = 74.0: "about one in 74" and "80–81 ACKs for 5 921 datagrams" hold. "Less often than one in 10" holds for every `cubic-restart` row (68–81 ACKs, one in 73–87).
* The conclusion (the flag changes almost nothing for a quinn client under `cubic-restart` on loopback) is unchanged and still follows from the rows. The retraction is kept in place ("first written 'about once in 10', corrected 2026-12-27"), the `disk-access.md` §2 form; no row name enters `docs/`.
* CI on `edf816bd5`: gate (product), gate (lab), gate (native), parts, deploy, gate-passed all success (product after a re-run of a transient 503). Not run locally: CI is the gate read here.
* m1 (minor, wording only): the test comment says "packets" where the rows count UDP datagrams (`udp_rx.datagrams`); after the handshake on loopback one 1-RTT packet a datagram is the expected case (*theory, not checked*). m2 (minor): §5.5 now quotes both 80–81 (3 rounds, 12-26 review) and 68–99 (6 rounds, the earlier run) for the same cell; both are right, from two runs. For the end-of-file gathering row; neither needs a fix row.
* Line doc: not touched, so the deployed branch's tip does not move under DEPLOY-CANDIDATE-DOCS (next on this branch).
For the owner: the corrected number is right — the client sends one ACK for about every 74 packets it receives, not one for every 10 — and the commit changes nothing else. It is ready as it stands.
