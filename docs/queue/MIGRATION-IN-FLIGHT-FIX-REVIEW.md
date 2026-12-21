state: done
started: 2026-12-21 15:58 UTC
heartbeat: 2026-12-21 16:01 UTC
by: NtMWh4fH
outputs: findings in docs/queue/MIGRATION-IN-FLIGHT-FIX-REVIEW.md on claude/work-ledger (d88d6be44); PR 579 not merged

## Plan

Decided: a blind review of MIGRATION-IN-FLIGHT-FIX (claude/migration-mechanics a5638b470, bfb3a29e2) against
docs/queue/MIGRATION-IN-FLIGHT-REVIEW/findings.md; theory only, nothing run, nothing merged.
1. For each of B1, m1-m3, n1-n3: find its closure in §5 of docs/transport/evidence/migration-mechanics.md; closed, partly, or not.
2. Server and client claims re-read on claude/release-v0 at the commit named (f76188be3): link.rs lines cited,
   docs/adr/stream-shape.md, client/transport/downloader.js, consumer.js.
3. quinn claims re-read at the Cargo.lock pin (pto_count, BbrConfig initial window); derivations (3R + d band, t0 + R/2) redone.
4. Labels (theory / derived / measured), fixtures and limits checked; diff since the reviewed commit checked for anything else changed.
Rules out: a measured claim; edits to the work. Checked by: each verdict citing file:line at a commit.
Findings and verdict in this status file.

## Findings

Blind review, 2026-12-21 16:00-16:20 UTC, of `claude/migration-mechanics` `a5638b470` (§5) and `bfb3a29e2` (line doc)
against `docs/queue/MIGRATION-IN-FLIGHT-REVIEW/findings.md`. Nothing run; a reading of documents and code.
`git diff ced06ed09 bfb3a29e2`: `migration-mechanics.md` (summary (5), §5, §Fixtures, plain words) and `docs/lines/codecs.md`
only; nothing outside the findings changed. quinn-proto 0.11.18 / 0.11.19 re-fetched from crates.io (sha256 `a9746dbde176`,
`0e750cca55fe`, as the file gives).

Closures, each re-read (code by commit and line):
* **B1 closed.** Release `f76188be3` (an ancestor of `claude/release-v0`'s tip): `link.rs:46` "A uni stream a frame, every
  ask's ranked above every fill's."; `send` opens a uni and sets its rank, :131-134; `fill_priority` :203 and
  `take_ask_priority` :215 quoted verbatim; no `stream_mode.rs`; `docs/adr/stream-shape.md` :6-10 quoted verbatim;
  `tuning.rs:15-17` `#[default] Bbr`. Client: `downloader.js:569` issues the next fill on `to`, `nextRun` :542 from
  `min(wanted)`; `landed` :291-295 drops a second copy. Re-derived (*derived*): run k..to, k's tail lost, `to` lands in
  the first round trip, next run is k alone; its new stream ranks below k's old one (later `seq`), so the old stream's
  retransmission lands first and the new copy is dropped: a delay and a re-send, nothing breaks. (b), (c), §Fixtures,
  summary (5) and plain words all read the release; `shared` is said apart once in (c).
* **m1 closed.** 0.11.18 `connection/mod.rs` :224, :1691, :1835 (`2^pto_count`, capped at 16, :4056), :1502-1503,
  :1561-1562 as cited; the reset's guard `peer_completed_address_validation` is always true on a server (:1873), so the
  stated condition is exact. `1 024 x 2^3 = 8 192` ms reproduces.
* **m2 closed.** `migrate` (:3057) runs at the end of `process_payload` (:2748), after `Frame::Ack` (:2817).
* **m3 closed, and its correction of the review holds.** `BbrConfig::default` is `200 x 1200 = 240 000` B
  (`bbr/mod.rs:534`, :648; `BASE_DATAGRAM_SIZE` 1200, `congestion.rs:105`); the release's factory overrides it only when
  `--initial-window-bytes` is given (`tuning.rs:28-32`). `n = ceil(log2(262 144/240 000 + 1)) = 2`; `3R + d` cells
  147-186-333 / 99-111-144 ms and `6R + d` cells reproduce. Pacing (1.25 windows per RTT, `pacing.rs:92`) does not change
  `n` = 2 here: the first window leaves in 0.8 R, before the first ACK (*derived*; still *theory* as the file labels it).
* **n1, n2 closed.** `connect` :846-847 quoted; `quietMs` doubled at :601, set back only in `start` (:786). **n3** moot
  with B1, as the review said.
* Labels kept: theory / derived / source code / measured, each where the claim sits; fixtures (one phone, one carrier,
  one place, one host, eight rounds) stated with the band.

New:
* **m1. MIGRATION-IN-FLIGHT's own Result is not corrected in place.** `docs/queue/MIGRATION-IN-FLIGHT.md` still says
  "our single stream keeps them in order" and "re-sends bytes under `per-frame` only"; the correction sits only in the
  fix's Result. A reader starting from that file (MIGRATING-CLIENT-DESIGN names it) gets the retracted claim. One line
  there pointing to the fix closes it.
* **n1.** §5(a) third bullet: old-path packets below the client's highest are lost on arrival only when 3 or more below
  it or sent at least 9/8 of the old RTT before; the rest wait on the time-threshold timer (`:1695-1727`). A clause.
* **n2.** Plain words "a tenth to a quarter of a second" is the mobile band (98-247 ms); back to Wi-Fi it is 66-121 ms.
* **o1 (not this work; the release's docs).** `claude/release-v0` `docs/defaults.md:39` gives `--initial-window-bytes`'
  default as "quinn's 12 000", while the default controller is BBR (`:34`) and quinn's BBR default is 240 000 B, which
  this fix's code reading shows. That line is the release's, and only true under `--congestion cubic-restart`.

Gate: not run (docs only; the container lacks the WASM build); no CI check runs on `bfb3a29e2` (PR 579's base is
`claude/migration-official`).

**Verdict:** no blocker. B1, m1-m3, n1-n3 closed; nothing else changed. One new minor (the original Result), two nits,
one observation on the release's defaults table. Not merged.

## Resume

2026-12-21 15:58 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: blind review of MIGRATION-IN-FLIGHT-FIX (claude/migration-mechanics a5638b470, line doc bfb3a29e2, PR 579): no blocker; not merged. Theory only, nothing run.
B1 closed: release f76188be3 re-read (link.rs :46, :131-134, :203, :215; stream-shape.md :6-10; tuning.rs default Bbr; downloader.js :542, :569, :291-295); the overtake and the one re-send re-derived; the verdict "delays, at worst re-sends one frame, breaks nothing" holds on the release.
m1-m3, n1-n3 closed, each at quinn-proto 0.11.18 (crate re-fetched, same sha256): pto_count carried, reset only on newly acked (always validated on a server); ACKs processed before migrate; BBR's default window 240 000 B (the fix's correction of the review is right); every table cell reproduces. Nothing outside the findings changed.
New: m1 MIGRATION-IN-FLIGHT's own Result still states the retracted "single stream keeps them in order" (correct it in place); n1 a clause on which holes are lost at once; n2 the plain-words band is the mobile one. o1, outside this work: the release's docs/defaults.md:39 says the initial window is quinn's 12 000, but under the default BBR it is 240 000 B.
Fixtures: documents and code at the commits named; RTT band from one phone, one carrier, one place, one host, eight rounds. Gate not run (docs only, no WASM build here); no CI runs on the branch.
For the owner: the corrected study now describes the server you actually release, and its conclusion survives: a network switch can make a picture late, or have one picture sent twice, but the viewer never shows anything wrong. Separately, the release's defaults table understates the server's starting send window (it says 12 000 bytes; the code starts at 240 000) and should be corrected by the release line.
