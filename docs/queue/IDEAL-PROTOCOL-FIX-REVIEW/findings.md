# IDEAL-PROTOCOL-FIX-REVIEW: findings

Blind review (2026-12-23) of IDEAL-PROTOCOL-FIX: `docs/design/protocol.md` and `docs/lines/transport.md` on
`claude/ideal-protocol`, `23c194d09..842fa01d4` (PR 763), against `docs/queue/IDEAL-PROTOCOL-REVIEW/findings.md` and
the fix row's plan; code read at the base `claude/release-v0` `f893d7743`. Docs only; nothing built or run. One
blocker, three minors.

## B1 · The bytes judgement compares A's held asks with C's and B's nothing, under a cap that makes them equal

§4 *The two refusals*, first bullet: "Against A, at most the `askDepth` − 1 = 3 asks in hand that the jump leaves out
and the server has not yet written: up to 1 + 3/65 ≈ 1.046 for A against 1.00 for C and B a jump … (derived, an upper
bound …)". The same bullet then finds that C's and B's server would write ahead to the credit, and makes part of C and
B the bound "no more than `askDepth` frames written and unsent, as today's browser keeps asks". Under that bound:

* C and B send up to `askDepth` written frames the new want leaves out: up to 1 + 4/65 ≈ 1.062 a jump, not 1.00
  (derived, the page's own equal-frame window). A's bound is the same `askDepth` asks, written or held. The two upper
  bounds are equal; "1.046 against 1.00" counts A's stale frames and not C's and B's.
* What C and B save over A is only the stale asks A's server still holds unwritten when the jump lands. Today's server
  serves an ask as read then write (`server/README.md` §The loop), and the write returns once quinn takes the bytes,
  up to the receiver's 6 MiB of credit (`docs/WIRE.md` §An ask during a fill: "The ask waits behind the fill already
  written to quinn"; `link.rs` `write_all_chunks(…).await`). So four asks of frames that fit in the credit are written
  as fast as they are read, and the frames A still holds unwritten are about the one being read (theory, read; not
  measured). The saving can be zero when the link is the bottleneck.

The one-screen summary ("drop frames the server holds and has not written") and the owner's paragraph ("it saves
bytes, only on what is not yet sent, and only if the server sends no further ahead than the browser asks today") rest
on that bullet: under the condition the paragraph names, the saving is what A holds unread or unwritten, not a ratio
of 1.046 to 1.00. The direction of B1 of IDEAL-PROTOCOL-REVIEW is right (A keeps the refusal, C and B supersede it for
unwritten frames, the generation sentence answered, the table row and the owner's clause added); the number the team
will weigh it by is not. The decision the fix row names ("whether the team reads the proposal's judgement of the two
refusals … right") turns on it, so this blocks.

*Fix, simplest first:* in that bullet, state the bound as equal under the cap (≤ `askDepth` stale frames a jump under
all three, up to 1 + 4/65 ≈ 1.06 at a 65-frame window, derived), and C's and B's gain as A's asks held and not yet
written when the jump lands, about one frame while the credit has room (theory, read from the loop), so near zero on
today's server; 1.00 for all on `dbts_a1` stays. Carry it to the one-screen row *asks the server holds when the want
moves* if it changes, and to the owner's paragraph ("saves bytes" → "saves at most the frame being read"). Ruled out:
keeping 1.046 against 1.00 unless the page shows C's and B's written stale frames do not cross.

## Minors (wording; gathered at the end per §Rules of this file, no fix row for them alone)

* **m1** B's bytes: §4's cell and the one-screen table and B's advocate say "58–60 B" without `have`; §2's form
  `{"op":"window","at":100,"dir":-1,"count":65}` is 44 + 4 = 48 B (49 at a four-digit `at`), and the fix's own
  "64–65 with `have` `[[0,55]]`" (right: 60 + 4) is 16 B more, not 5. Pre-existing, made visible by m1's fix; carry it
  into FIX-2 since it is beside B1's edit.
* **m2** "the bound holds on latency, and the second scheme holds against B, not C": "the second scheme" reads as a
  third candidate; it means the ADR's second argument ("FIFO is priority-preserving … a second, competing scheme").
* **m3** §4 *Latency*: "The wanted frame passes only the old asks not yet written: at most `(D − 1) · Tf`" does not
  say under which candidate it waits and under which it passes; A waits behind them, C and B pass them.

## Closed, checked

* **B1 (direction)**: §4 says A keeps the refusal and C and B supersede it for frames held and not written; the
  generation sentence quoted verbatim from `reject-server-ordering.md` §2 and answered; a one-screen row added; the
  owner's paragraph carries the clause. The latency bound `(D − 1) · Tf` is the ADR's `saving = (D_min − 1) · Tf`.
* **M1**: `git grep -l "fillFrames\|stream_frames\|end_stream\|endStream\|EndStream" f893d7743 -- ':!docs' ':!lab'`
  gives 35 files; every one the page omits from §5 matches only `SendStream` or `serverClose(…, endStreams)`
  (`client/contract/fake-transport.ts`, `run.ts`, `worker-fake.ts`, `client/native/src/transport.rs`,
  `client/transport/wasm/Cargo.toml`, `server/src/transport/link.rs`, `wire.rs`) or a telemetry count
  (`client/viewer/telemetry.test.mjs`, beside the `viewer.js`/`telemetry.js` the page names). Closed.
* **m1** (the findings' m1): B with `have` 64 B (65 at a four-digit `at`), C's example 96 B without `have`, 111 B with;
  recomputed `${#s}`+4. **m2**: 23 and 59 lab files, recomputed by the command given. **m3**: no queue-row name left
  in the page. **m4**: advocates said to be fresh subagents of the writing session. **m5**: summary, table and owner's
  paragraph say a step and a steady scroll are one message under A too. **n1**: §9.5.1 named (not refetched here;
  the earlier review read it).
* **Nothing else changed**: every hunk of the diff maps to B1, M1, m1–m5 or n1, and the line doc's one entry.
* On a scratch merge onto `claude/release-v0` (`f893d7743`, merge `b21f32c15`): `scripts/check_links.py` 3
  unresolved, the base's 3; every line doc within 12 288 B (`transport.md` 12 267 B). Gate not run: docs only, and
  the earlier rows found it stops at the `client/transport/wasm/pkg` prerequisite here.

Not ready to merge: IDEAL-PROTOCOL-FIX-2 and its review appended.
