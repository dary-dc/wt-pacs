# NATIVE-CHANGE-ON-APPLE-SEND-ERROR-REVIEW: findings (2026-12-26)

Blind review of PR 934, `claude/native-change-on-apple-send-error` at `963d6ff31` (from `claude/native-change-on-apple`
`4c498a1b2`), against its brief, its plan and §Reviews of `docs/queue-measure-2026-12-22.md`. This session wrote none of it.

**Verdict: no blocker. Ready to merge: `claude/native-change-on-apple-send-error`, `963d6ff31`, into `claude/native-change-on-apple`** (not merged, as the row says).

## Checked (*measured*, by this session)

* **Pre-registered first.** The section is at `61b20bb91` (21:40:02 UTC). The workflow has had one run, 51852222729: head `f15e61609`, created 21:42:21 UTC, `success`. No other run exists on the branch, so no run went uncounted.
* **The rows are the run's.** Both artifacts (`…-macos-15`, `…-macos-26`) were downloaded and diffed against `rows/send-error-macos-{15,26}/`. All 33 files from the run are byte-identical. The one exception is `rounds.tsv` on `macos-15`: the run's own copy is committed as `rounds-run.tsv`, and `rounds.tsv` was recomputed after the run by `rounds.py` at `963d6ff31`. That change is one line: the first failed send is now looked for from the cut's start, not from the `RTM_DELADDR` line. It is disclosed on the page and matches the pre-registered definition ("the first failed send"). It changes two `macos-15` rounds (03, 12) and nothing on `macos-26`.
* **Every cell recomputes from the raw rows**, using this session's own reading (`end`, `last_byte`, `udp_rx`, `conns`, `change`, `send_error`, `again`). The script is not `rounds.py`.
  On each runner, in every round:
  * controls: `done`, 64/64 frames, 1.024, 1 connection, 0 changes;
  * `loss` with migrate: `done`, 64/64, 1.025, 1 connection, 1 change, 1 failed send;
  * `loss` with reconnect: `done`, 64/64, 1.025, 2 connections, 1 change, 1 failed send;
  * checks under `os`: `timeout`, 17/64, 1.026, 1 connection, 0 changes, 65 failed sends.

  Every round has no `again` row. In every reconnect round the failed ask is frame 17. It was asked once on connection 0 and once on connection 1, and its only first byte came 1.2–2.6 ms after the failed send. So the page's "nothing came twice" holds.
* **The waits, recomputed from the raw rows** (`waits.py` here). Each cell is the counted rounds, then, where they differ, the range with the checks included.

  | runner | `RTM_DELADDR` after `switch` | line to failed send | failed send to act | act to next whole, migrate / reconnect (median; range) |
  | --- | --- | --- | --- | --- |
  | `macos-15` | 23.4–50.5 ms | −0.01 to 75.1 ms | 0.26–0.85 ms | 5.38 / 2.34 (1.70–71.2 / 1.46–3.27) |
  | `macos-26` | 28.1–60.3 (with checks 67.7) | 41.9–67.6 (with checks 32.2) | 0.26–0.46 ms | 2.03 / 3.24 (1.38–3.77 / 1.83–4.01) |

  The page's table agrees. Its small differences (0.8 for 0.85, 0.4 for 0.46, 2.1 / 3.3 for 2.03 / 3.24) come from subtracting `rounds.tsv` columns that are already rounded to 0.1 ms (m1).
* **Code.** `--watch` reuses the monitor's child reader, `lines`. Lines are stamped on arrival in a task of the multi-threaded runtime and are never acted on. Two mutants were redone on this container:
  * dropping `Signal::Monitor`'s `on_os_word` fails `a_monitor_update_whose_held_source_changed_makes_one_change`;
  * making `Signal::Watch` call `on_os_word` fails `a_watch_line_moves_nothing`.

  Both are killed. The workflow is new and triggers on its own branch only. It has `contents: read`, no secret, and actions pinned as in the first run's file; its only differences from that file are its name, branch and arguments. Nothing outside the brief was changed.
* **Scratch merge onto `claude/native-change-on-apple`.** The merge is clean (`ff0df8f16`, not pushed). Every line doc is within 12 288 bytes, and `scripts/comment_budget.sh` passes.

## Findings (none blocks)

* **M1 (scope).** In all 24 counted `loss` rounds, no frame was part-way through its transfer when the address went. Frame 16, the one the cut is timed to, was whole 0.0–3.5 ms after the command started, and the address went 23–68 ms later (*measured*). So the fixture only tests a loss while the connection is idle, between paced asks. Two consequences follow:
  * reconnect's "same bytes" (1.025) and the plain-words "no extra data" are a result of this fixture, not a property of reconnect;
  * a loss mid-frame, where reconnect re-asks a part-sent frame, was never run.

  The verdict (migrate first, one connection) does not rest on bytes, so it stands. Its scope should say "a loss between frames". This is wording, for the gathering row; adding a mid-frame cell is the owner's choice (below).
* **m1.** The waits table subtracts columns that were rounded first. Raw values: `macos-15` failed send to act is 0.3–0.9 ms; `macos-26` is 0.3–0.5 ms and its medians are 2.0 / 3.2. No claim changes.
* **m2.** The clock check in `where.txt` sends `route -n monitor` to a file and gives no time, whereas the protocol specified "through a pipe at once". It shows that lines are written before the kill, about 1 s later. The stronger evidence is in the run itself, which does use a pipe: in `macos-15` round 03 the `RTM_DELADDR` line was stamped 12 µs after the failed send, and in every round it was stamped 23–68 ms after the command started. One sentence on the page would say so.
* **m3 (pre-existing, not this change).** In this Linux container, `cargo test --release` in `lab/switch-client` gives 29 passed and 1 failed. The failure is `a_reconnect_beside_a_live_old_path_lets_the_old_connection_finish` ("nothing owed at the dial", run.rs:665). It fails 5 times out of 5 at `963d6ff31` and 3 out of 3 at the base `4c498a1b2`. The Result's "30 tests pass" is therefore not reproducible here, and no CI job runs these tests. The test is timing-bound on a fast host and is in the Linux path (`Then::Appears`), which this change did not touch. No reader, server or network pays for it, so no fix row; named for whoever next touches the switch client's tests.

## Is a failed send the word an iPhone gives on a real Wi-Fi loss? (*theory*, unsourced, not measured)

Only in part.

* **When a failed send comes.** `EADDRNOTAVAIL` at a send needs two things: a socket bound to the lost address, and the address removed. Our client binds its source, so on a real loss it hears this only when the system takes the address away. That happens when Wi-Fi is turned off, when the phone leaves a network it has fully disassociated from, and probably some time after the link goes down.
* **When it does not come.** A Wi-Fi that weakens or goes quiet while keeping its address gives no failed send. The sends go into the air and nothing comes back. Only silence speaks then: the `stall` trigger's 300 ms with a frame owed, or quinn's idle timeout. A socket bound to the wildcard address would also get no error; the system would pick the cellular source and the server would see a new path.
* **The suspended app.** Suspension gives a different error class: a defunct socket, not `EADDRNOTAVAIL`.
* **The path monitor.** On a real iPhone it sees `en0` and `pdp_ip0`, which the runners' fake `feth` interfaces never showed. There it is expected to be the first word, with the failed send and the silence as fallbacks.

The failed send is therefore one real word on an iPhone, the one for an address that is removed. It is not the general word for a Wi-Fi loss. A phone sitting decides it: Wi-Fi off, walking out of range, and a weak signal, each with the three words logged side by side.

## Owner decision

Whether to add a mid-frame cell, a cut while a frame is in flight, for example `--ask fill` or a cut timed to a byte offset. It would measure what reconnect re-sends and whether migrate keeps a part-sent frame. That case is the one the reader meets when the loss comes mid-scroll.
