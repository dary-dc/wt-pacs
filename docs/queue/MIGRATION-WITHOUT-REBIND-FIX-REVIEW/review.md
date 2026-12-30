# MIGRATION-WITHOUT-REBIND-FIX-REVIEW: blind review of PR 1104 at `c12bea52c2`

**Verdict: holds.** No fix row. Run first (2026-12-30 23:45–00:00 UTC), then read.

**Fixture** (every row here): one cloud container, Linux, 4 cores, root, iproute2 6.1 installed for the run; veth, no
loss, no delay; quinn 0.11.11 / quinn-proto 0.11.19 from the branch's lock; debug build. Behaviour only: no time here
is a phone's or a radio's; times are this container's, in one hour.

## 1. As written: every case passes (*measured*)

`./run.sh` five times: 125 of 125 runs pass, 25 per case ([`rows/as-written.txt`](rows/as-written.txt)).
`moves` moved at 2.02–2.08 s after the handshake; `silent-keep-alive` at 2.50–2.53 s, every run.

## 2. The mutants now fail their cases (*measured*)

The previous review's [`mutants.py`](../MIGRATION-WITHOUT-REBIND-REVIEW/rows/mutants.py), applied unchanged to
`c12bea52c2` (each replacement matched once), each built into its own target, `./run.sh` four times (20 runs per case):

| mutant | result |
| --- | --- |
| rebind to a new wildcard socket 2.5 s in | `moves` fails 20 of 20, `same_port` false; every case fails |
| the server's quiet second dropped | `silent-keep-alive` fails 20 of 20, `quiet_until_the_keep_alive` false: 10 moved by an owed ACK at 2.03–2.08 s, 10 by the keep-alive at 3.51–3.58 s with the server still sending; `silent` fails 9 of 20 (moved by an owed ACK) |
| the client bound to `wifi` | `moves` and `silent-keep-alive` fail 20 of 20 |
| no keep-alive | `silent-keep-alive` fails 20 of 20 |
| keep-alive in `silent` too | `silent` fails 20 of 20 |

Rows: `rows/mut-*.txt`. The PR's own counts (9 by ACK, 11 by keep-alive) and these (10, 10) differ only by run.
Also checked: a client that never connects makes the run fail (`Error: no connection`, about 30 s).

## 3. The threshold is clear of both clusters (*measured*, *derived*)

`quiet_until_the_keep_alive` is true when the move comes at least 1.4 s (`KEEP_ALIVE` less 100 ms) after the
server's last number before the move. As written the last number leaves at about 0.99 s and the move at 2.50–2.53 s:
1.51–1.54 s after it, at least 110 ms above the threshold. An owed ACK's move comes within about 0.1 s of the server's
last number (pause-dropped runs: last number at the cut, move at 2.03–2.08 s): about 1.3 s below it. The fix took
the plan's fallback, not its simplest form, and says why in the PR and README: a threshold counted from
`SILENT_SERVER_QUIET.start` moves with the constant the pause-dropped mutant empties. That reason holds on reading.
The README's quinn sentence checked against quinn-proto 0.11.19: `reset_keep_alive` is called only from the
received-packet path (`connection/mod.rs:1938`), so the keep-alive counts from the last packet received.

## 4. Nothing outside `lab/migration/` changed

`git diff 18be98800f c12bea52c2`: `lab/migration/{README.md,rows/2026-12-30.txt,run.sh,src/main.rs}` and
`docs/lines/app.md` (the line doc). Merged onto `claude/release-v0`'s tip in a scratch tree, without conflict:
every line doc under 12 288 bytes; `scripts/comment_budget.sh` reports nothing. The gate was not run (lab only, not
in the gate, per the brief); CI's run on PR 1104 was not read here.

## For the owner, in plain words

The test now catches the two ways it could have passed by accident. If the client swaps to a new socket instead of
letting the kernel move its packets, the port changes, and the test now checks that the port stays the same, so it
fails. If the silent client moves because it owed an acknowledgement rather than because its keep-alive fired, the
move comes too early, and the test now checks the move came at least 1.4 s after the server's last message, so it
fails. Everything as written still passes 25 of 25 per case. Nothing outside the lab folder changed.
