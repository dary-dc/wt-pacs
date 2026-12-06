state: done
started: 2026-12-06 07:38 UTC
heartbeat: 2026-12-06 08:11 UTC
by: fTo4RtfW
outputs: findings in this file (read at claude/exact-race-run 3aa0d7bcc); the mutants' rows, relay logs, scripts and diffs in docs/queue/EXACT-RACE-C-REDIAL-REVIEW/; nothing merged, nothing pushed to the run's branch
## Resume

Done 2026-12-06 08:11 UTC. No blocker, so no fix loop. EXACT-RACE-LOSS's needs are met; two of its run settings are recommended below (M1).

## Findings (blind: this session wrote neither C nor the re-dial)

Fixtures and limits: `dbts_b1` (50 frames, 2560 x 3328) and its view `dbts_b1-q8-g1`, made again here by `scripts/demo-series.sh`;
one 4-core cloud container, headless Chromium, the userspace link; arm `Cpause`, **one round a load** (a load during and a load at
rest, two presses each). Every load not interleaved, no A, no `base`. Nothing here is a race row.

**The three faults are the lab's, not C's** (read in the code):
- Fault 1: `FrameSession.lastByteAt` (frame-session.ts) is "the last byte any stream delivered: what a dead path stops moving", and
  the downloader's `watch` reads it as the session's silence. A product C has one session, so exact bytes are bytes on it. The
  guest's bytes bypassing the owner was the lab's hop.
- Fault 2: the product's `pumpFramedStream` fails nothing when a stream errors, and the closure names what was owed. A clean end
  is read as *truncated*, a loss `lost()` does not resume. Telling the guest `cut` restores the product's semantics.
- Fault 3: the relay's backend connections are a lab hop (a product C has none). A 5 s keep-alive on loopback, outside the
  shaped link, costs the measured path nothing.
- `gone` once: both callers (`transport.closed`, `pumpUni`'s `finally`) go through `gone`, and the first wins. The guest is still told
  `closed`, because nothing else sets `closedReason` on the owner. An `end` skipped after the closure is covered by `closed`, which
  errors every open stream.

**No counted race cell moved** (*derived* from the six counted files): `Cpause`'s exact frame was at most 1 766 ms on the wire
(press to label 1 927 ms), under the 3 000 ms stall, so the mark could not have changed a counted row. No counted load failed, so
neither the cut nor the idle timeout touched them.

**Does the mark quiet a stall A would also take? No** (theory from the code). In A the paused view's owed asks keep moving on their
own connection. In C ranked they wait behind the exact stream, by design of the rank. A dead path stops both series and the mark
with them. So the mark makes C's watch what a one-session product's watch is, and does not favour C in EXACT-RACE-LOSS.

**`this["lastByteAt"]` is sound today**: TypeScript allows bracket access to a `private` member, and at runtime it is the same
property. It is fragile, though: `build.sh` bundles with esbuild, which type-checks nothing, and the gate does not type-check
`lab/exact-race`. A rename in frame-session.ts would bring fault 1 back silently (m1).

**The mutants** (*measured*; press to *✓ Lossless*, ms; every frame exact unless said; `mutants.diff`, `mut.sh`, `mut2.sh`, rows here):

| build | loopback `--freeze 4000` | 1 % loss (18 Mbit/s 46 ms 20 ms) | other | killed |
| --- | --- | --- | --- | --- |
| the fix | 4327 330 / 4158 93 | 5964 7155 / 6982 7072 | `--rest 40000` loopback: 309 345 / 182 113, no session ended | - |
| A: mark removed | 4251 280 / 4148 97 | 5297 8221 / 7160 12874; again 5254 7008 / 6697 6683, no session ended in the relay log | | **no** |
| B: `cut` read as a clean end | 4274 327 / 4153 102 | 5998 6707 / 7487 7805 | | **no** |
| C: keep-alive off | 4296 320 / 4141 134 | 6211 7262 / 4817 6925 | `--rest 40000` loopback: rest load **failed**, relay "session ended: connection timed out" | **yes** (40 s rest) |
| A and B | | **both loads failed** (frame 26 never exact; the relay logs the page closing the session twice) | | **yes** |

**M1: the README's shown loads do not show that any one fix is needed.** Each fix alone survives both of them. The keep-alive is
needed only past 30 s of an idle exact backend: no shown load reaches that (the rest press came at most 30.6 s after boot here),
and a 40 s rest load kills mutant C. The cut is needed only once a session closes under an exact stream; the pair A and B shows that.
The mark is not shown needed: without it, two 1 % loss rounds had no re-dial. So the README's "none: with fault 1 fixed the session
did not stall" states a cause that one round cannot carry. Not a blocker: each fix is right by the code, none biases a cell, and
the fixes together are what the diagnosis found. It should say so in place, and EXACT-RACE-LOSS should pass `--relay-log` (a re-dial
is then counted, not inferred) and, at rest, either keep `--rest` under 30 s or rely on the keep-alive now tested.

**M2: the guest's re-dial while the owner lives** (the README's "not examined"). The owner keeps posting chunks of an exact stream
whose start the new guest never saw. The guest opens a stream mid-envelope, and `readEnvelope` reads a length and an index from
the middle of a codestream: either *invalid frame length* (harmless), or a bogus index failed as *truncated* at the stream's end.
That is harmless unless it names an owed frame (*theory*, not run). The loopback rest freeze did not reach it: the relay was stopped
before the exact stream began. A `first` flag on the first `chunk`, with unknown streams dropped otherwise, would close it. It is
lab only and outside any counted cell.

**m1**: as above, `this["lastByteAt"]` is unchecked by any type-check. A `tsc --noEmit` over `one-session.ts` in `build.sh` would catch a rename.

## Result

EXACT-RACE-C-REDIAL reviewed blind at `3aa0d7bcc`. **No blocker.** The three faults are the lab's: each fix brings the lab C to what a
one-session product does, and none touched a counted race cell (the exact frame was never past the 3 s stall there). The mark does
not favour C under loss: in A the view's own connection keeps moving. Mutants (one round each, *measured*): the keep-alive is
killed by a 40 s rest load (the relay's backend timed out), and the cut together with the mark by the 1 % loss load (both loads
failed). The mark alone and the cut alone survive every load. M1: the shown loads do not show any one fix needed, and the claim
that fixing fault 1 is why the loss round did not stall is not carried. EXACT-RACE-LOSS should log the relay. M2: a guest
re-dialled under a live owner can read a stream's tail as a frame (theory, harmless unless the index matches). Fixtures: `dbts_b1` and
its view at Q 8 G 1, one 4-core cloud container, headless Chromium, the userspace link, one round a load.

In plain words, for the owner: the test version of "one line for both" had three bugs of its own, and the fixes make it behave the way
a real single-line design would. None of them changes any number the race already counted. I broke each fix on purpose. Without the
keep-alive, a page left idle for 40 s loses its connection. Without both the traffic mark and the cut signal, a lossy link loses the
lossless frame. Each of those two alone was not missed in my few runs. That means the earlier report says a little more about *why* the
lossy run worked than one run can show. The next measurement (EXACT-RACE-LOSS) should log reconnections so they are counted rather
than guessed. No decision is asked of you.
