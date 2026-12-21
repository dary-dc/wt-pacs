# NATIVE-MIGRATION-CLI-FIX-REVIEW: findings on `lab/switch-client/` after the fix (PR 585, `claude/native-migration-cli` at `869064c20`)

Blind review, 2026-12-21, by a session that wrote none of the tool, its review or its fix. Checked against
`docs/queue/NATIVE-MIGRATION-CLI-REVIEW/findings.md` (at `d86ab0b3a`) and the fix's brief. Read: the diff
`d86ab0b3a..869064c20` (`src/{main,path,run}.rs`, `emulate.sh`, README, the line doc). Labels: *measured* (run here),
*read* (source read, not run), *theory*.

**Fixtures and limits.** The cloud container (root; iproute2 installed for the namespaces; `tc tbf` works here), debug
builds, quinn and wtransport as `lab/Cargo.lock` pins. Loopback: the tests' own server and relay. Emulated: `emulate.sh`
as pushed, 64 synthetic frames of 256 KiB, unshaped veth, one run per cell, pace cells at 50 ms. One shaped run: link a
at 4 Mbit/s (`tbf`, server's egress), no switch. No device, no Android build, no time claimed beyond "the rows show it".

## What was re-run

* `cargo test -p switch-client`: 13 pass.
* `emulate.sh`, 11 cells (the 7, E-err at 937 ms, C0 on pace and fill, `B_LATE=35`): each as the README's table says;
  `none-os-fill` times out as documented (C0 on a fill dies at quinn's 30 s idle timeout). Rows in `rows/`.
* Mutants of my own, 9 (`mutants.txt`, `mut.py`): 2 fail a test, **7 survive** loopback; of these, 4 (X3, X5, X7, X9)
  are visible in an emulated cell's rows and 3 (X1, X2, X4) in nothing that was run.
* Comment budget: ok; `run.rs` 0.02, `main.rs` 0.17 (the highest).

## Each finding's closure

| finding | closed? | how checked |
| --- | --- | --- |
| B1 silence at pace > silence | **in part**: closed for the case named, open for a frame slower than the silence (B2) | test `a_pace_slower_than_the_silence_is_no_change`; shaped run (B2) |
| M1 `ask` stamped at the tick | closed | stamp at the write (`run.rs:135`); test asserts every conn=1 ask after its handshake; my rows agree |
| M2 C0 and E-err's send error | closed | `--mode none` (unbound socket) and `SendFailed` per failed send; cells `none-os-*`, `*-stall-pace*` show both |
| M3 tests for R1–R4, R7, R8, B1 | closed | a named test for each, read against its mutant |
| m1 refusal | closed | test; my X6 (fill refusal covers one frame) killed |
| m2 failed redial not retried | closed, emulator-only | `B_LATE=35` cell; my X3 (source moved before the dial) times out there, passes every test |
| m3 `udp_rx` twice | closed, emulator-only | my X7 passes every test; the `B_LATE` cell reads 17 733 603 against 17 182 267 |
| m4 switch while nothing owed | closed | in each pace cell an ask is written between the address's loss and the move |

Whether the modes differ only in the move: yes, as before. Exception (b) of the first review (`reconnect` closes the old
connection before the rebind, `run.rs:223–225`) stands, harmless. New: only `reconnect` can keep the old source after a
failed step, since `migrate`'s rebind cannot fail once bound (*read*).

## Blocker

**B2. The silence fires mid-frame whenever one frame takes longer than `--silence-ms` to arrive, with no network
change** (*measured*). `quiet_since` moves only at a frame's first byte and its last (`run.rs:147–152`; `wire.rs:98,129`
send no event between), not at each media byte as the README's `--trigger stall` line and the struct's comment say. Shaped
run, link a at 4 Mbit/s, no switch, `--mode migrate --trigger stall --ask pace --pace-ms 937 --frames 0-5` (E-err's pace):
**6 `change silence` rows and 6 moves for 6 frames**, each ~300 ms after the frame's `first_byte`, while its bytes were
still arriving (frame 0: `first_byte` 13.6 ms, `change` 319 ms, `last_byte` 609 ms;
`rows/shaped-4mbit-migrate-stall-pace-937-noswitch.tsv`). *Theory*: any link slower than frame size / silence
(256 KiB / 300 ms ≈ 7 Mbit/s) does this; a phone on cellular may well be. Every E-err round on such a link would record
a change that is not one. My X2 (first byte does not end the quiet) also survives every test. Fix, simplest first: the
media reader reports progress (a `Net` event per read, or a shared last-read instant the silence check reads), and a test
on the existing relay that slows a frame past the silence (no change row), mutated.

## Minor

* **m1. No test pins "the oldest owed ask"** (*measured*): X1 (every pace tick restarts the silence, so at a pace faster
  than the silence a dark path never changes) passes every test and no cell runs pace < silence under the stall trigger.
  A loopback test: pace 50 ms, silence 300, the relay dark for 1 s, a `change silence` row expected.
* **m2. No test that an old socket's send errors are not a change** (*measured*): X4 (the `socket == self.sockets` guard
  dropped) passes every test; cells show trailing `send_error socket=0` after the move that it would turn into moves.
* **m3. Four fixes are held only by reading emulated rows** (*measured*): X3, X5, X7, X9 pass every test; each shows only
  in a cell's rows (X3, X9 time out; X7's `udp_rx` is 550 KB high; X5's E-err cell still ends `done`, moved by
  `change silence` instead of `change send_error`, so E-err's own signal is unchecked by anything that fails). Either
  `emulate.sh` asserts the rows each cell must show, or loopback tests (a socket bound to an address the test then
  removes needs namespaces; an injected `SocketEvent` does not).

## Notes

* **n1.** Rows are written in arrival order, not time order: socket events queued behind a move carry earlier stamps
  (`migrate-stall-pace`: `move` at 91 128 µs, then `send_error` at 90 893 µs). The README says each row is stamped; a
  reader sorting by time is right, one reading in order is not.
* **n2.** `--zero-rtt` is refused only with `--mode migrate` (`main.rs`); with `--mode none` it is accepted and does
  nothing.
* **n3.** As the first review said (*theory*, now *measured*): a failed redial holds the loop for quinn's handshake timeout
  (`B_LATE` cell: `error dial: handshake: timed out` 30 s after the dial); asks and other changes wait behind it.

## For the owner

The fix closed what the first review found: the tool now stamps each ask when it is written, has the do-nothing control
and the send-error signal the protocol asks for, ends refused frames, retries a failed reconnect, and the switch in the
emulator now happens while a frame is owed. One problem remains, and it blocks the error-driven migration arm: the
"silence" that is supposed to mean "the path went dead" is measured only between a frame's first and last byte, so on a
link slow enough that one frame takes longer than 0.3 s to arrive, the tool decides the network changed in the middle of
every frame and moves the connection although nothing happened. Shown here on a 4 Mbit/s emulated link with no switch:
six frames, six false changes. The fix is small (let the silence see every byte), and a fix row is queued; until then,
results from `--trigger stall` on slow links would be wrong. The other gaps are tests that would catch a regression
automatically; today some of the fixes are only checked by reading the emulator's rows.
