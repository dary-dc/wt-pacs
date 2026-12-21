# NATIVE-MIGRATION-CLI-FIX-2-REVIEW: findings on `lab/switch-client/` after the second fix (PR 585, `claude/native-migration-cli` at `3687932f5`)

Blind review, 2026-12-21, by a session that wrote none of the tool, its reviews or its fixes. Checked against
`docs/queue/NATIVE-MIGRATION-CLI-FIX-REVIEW/findings.md` and the FIX-2 brief. Read whole: the diff `869064c20..3687932f5`
(`src/{main,run,wire}.rs`, `cells.sh`, README, `docs/lines/native.md`) and `run.rs` as it stands. Labels: *measured* (run
here), *read* (source read, not run), *theory*.

**Fixtures and limits.** The cloud container (root; iproute2 and gawk installed for the run, `awk` then gawk; `tc tbf`
works, `netem` does not: "Specified qdisc kind is unknown"), debug builds, quinn and wtransport as `lab/Cargo.lock` pins.
Loopback: the tests' own server and relay. Emulated: `emulate.sh` and `cells.sh` as pushed, 64 synthetic frames of
256 KiB, unshaped veth, one run per cell. Shaped, no switch (`noswitch.sh` of the first fix review, link a `tbf` at the
server's egress): three runs at 4 Mbit/s, one at 1 Mbit/s, one each. No device, no Android build, no time claimed.

## What was re-run

* `cargo test -p switch-client`: **16 pass**.
* `cells.sh`, the 11 cells: **every cell as expected** (`cells.txt`, rows in `rows/`).
* Shaped, no switch, `--trigger stall`: **0 `change` rows in all four** (`rows/shaped-noswitch-*`): migrate, pace 937 ms,
  frames 0-5 (frame 0 took 726 ms first to last byte); migrate, fill 0-11 (733 ms); migrate, pace 50 ms, 0-11 (670 ms);
  reconnect, pace 937 ms, 0-2 at **1 Mbit/s** (frame 0 took 2 218 ms, seven silences long). With B2 undone (Y1) the
  4 Mbit/s pace run writes **7 `change` rows and 7 moves** (`rows/mutant-Y1-shaped-noswitch-pace937.tsv`).
* Mutants (`mutants.txt`): the fix's Y1–Y4 and the first fix review's X1, X4, X5, X6, X8, X9 each fail a test; X3, X5,
  X7, X9 and the fix's Z1 each turn `cells.sh` red on their cell. Seven of my own (`mut3.py`): W2, W4, W5 killed by a
  named test; **W3 survives** (m1); W1, W6, W7 survive (n3, n4).
* Comment budget: ok on every file under `lab/switch-client/`.

## Each finding's closure

| finding | closed? | how checked |
| --- | --- | --- |
| **B2** silence ends only at a frame's first and last byte | **closed** | `Net::Read` per media read (`wire.rs`), `quiet_since` from it (`run.rs:149`); test `a_frame_slower_than_the_silence_is_no_change` kills Y1, Y2; four shaped runs with no switch write no change, Y1 writes seven (*measured*) |
| m1 no test of "the oldest owed ask" | closed | `a_dark_path_under_a_fast_pace_is_a_change` kills X1 and Y3 (*measured*) |
| m2 no test that an old socket's send error is no change | closed for socket 0 | `only_the_current_sockets_send_error_is_a_change` kills X4, Y4; W3 survives (m1 below) |
| m3 four fixes held only by reading rows | closed | `cells.sh` asserts each cell's rows; X3, X5, X7, X9 each turn it red (*measured*); X9 also fails a loopback test |
| n1 rows not in time order | closed | README §Rows says so, with the case |
| n2 `--zero-rtt` accepted with `--mode none` | closed, untested | `main.rs:84` refuses it outside `reconnect` (*read*); W6 (undone) passes every test |

Whether the modes differ only in the move: **yes, unchanged** (*read*). The diff touches the silence's input (every mode
alike), a test-only `Signal::Socket`, the dial row's `bound=` (now the socket's), and the `--zero-rtt` refusal.

## Blocker

None.

## Minor

* **m1. The old-socket guard is pinned only for socket 0** (*measured*): W3 (`socket > 0` for `socket == self.sockets`)
  passes every test and every cell. After a second change (a switch and a switch back, two silences in a row), socket 1's
  trailing send errors — the kind the first fix review saw for socket 0 after a move — would move the session again. Fix:
  the same test with two forced changes and a failed send on socket 1 (no change) and on socket 2 (one).

## Notes

* **n1.** README §The emulated switch's first run says "the kernel has no `netem` or `tbf`"; `tbf` works here (the
  second fix's own shaped runs and mine use it), `netem` does not. To be corrected in place (CLAUDE.md §Docs).
* **n2.** The fix's `cellmut.py` reads `mut.py` beside it, but `mut.py` is in the first fix review's folder: as committed
  it stops at `FileNotFoundError`. Run here from a copy of both in one folder.
* **n3.** W6 survives: nothing tests the `--zero-rtt` refusal (n2's fix). One line in a CLI test would hold it; not needed
  for any measurement.
* **n4.** W1 (a head's read does not end the silence) and W7 (a read stamped on arrival at the loop) survive; *theory*:
  equivalent in practice, a frame's head and its body's first read come together, and the loop drains the reader's events
  within the 10 ms silence tick.

## For the owner

The second fix closes the problem that blocked the error-driven arm: the tool now counts the network as silent only when
no bytes at all are arriving, so a slow link no longer looks like a network change. On an emulated 4 Mbit/s link and a
1 Mbit/s one, with no switch, it recorded no change at all, where the version before the fix recorded one per frame; the
new test fails if the old behaviour comes back. The other gaps the last review named are now caught automatically, by
loopback tests or by `cells.sh`, which checks every emulated scenario's rows. One small test gap remains (an old socket
other than the first is not yet checked), and none of it blocks using the tool; it has not been run on a phone, and it
measures nothing yet.
