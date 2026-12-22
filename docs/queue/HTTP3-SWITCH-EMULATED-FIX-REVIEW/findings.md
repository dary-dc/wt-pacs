# HTTP3-SWITCH-EMULATED-FIX-REVIEW: findings

Reviewed 2026-12-22 by a session that wrote none of the work: PR 628, `claude/http3-switch-emulated` at `77730d9ae`
(six commits since the first review's `d54e77984`), into `claude/emulator-data-off`, against the brief of
HTTP3-SWITCH-EMULATED-FIX and `docs/queue/HTTP3-SWITCH-EMULATED-REVIEW/findings.md` M1 and m1, by §Reviews of
`docs/queue-measure-2026-12-22.md`.

## M1: closed

* **Pre-registered before the counted run.** §No cellular network up at the drop was pushed at `73966e23c`
  (16:01:55 UTC, the branch's activity log); the code and workflow at `2b89e601a` were pushed 16:02:00 and started
  run 51103658323 (created 16:02:03, `success`), the branch's only run since. The pre-registered part is unchanged at
  `77730d9ae`: the diff from `73966e23c` adds §Results and §Verdict and one "Not shown here … (shown since, below)" clause
  in the first verdict.
* **The rows are the run's.** Artifact `http3-switch` (id 17569182252) downloaded: its 21 committed files equal byte for
  byte; `emulator.log` (18 535 B) and an empty `console.jsonl` not committed, as `run.txt` says.
* **The condition was met** (*measured*). `cellular-holders.txt`: the search app disabled (`new state: disabled-user`);
  `driver.log`: "before round 0: cellular down"; `always-on.txt`: 1 found, 0 set, 0 after.
* **The numbers recompute.** `handover.py summary` (at `2b89e601a` and at `77730d9ae`) reproduces `summary.txt`;
  `emulator_networks.py rounds … clocks.txt` reproduces `rounds.jsonl`; `order` reproduces `order.jsonl`. This review's
  own reading (*derived*: the request's connection in `h3-path.jsonl`, a move as a change of its peer, host = page +
  1 200 ms by `clocks.txt`, each switch's span to the next or the body's end): every round's last `watch.jsonl` reading
  before the drop has Wi-Fi default and no cellular, 141 to 1 439 ms before it; the first reading with cellular 598 to
  1 897 ms after it, a new id each round (107 to 145, odd); one move per switch, the drop's 333 to 543 ms after it,
  the return's 4 096 to 4 754 ms; no move before the first switch; 40 moves, 2 connections, 20 requests; every body
  6 144 000 B, no error, at least 319 parts after each switch; WebTransport `died` at both switches in 20 of 20, its
  return's `closed` 34.6 to 35.5 s after the return against cellular's last reading 34.6 to 36.4 s after it. Every
  figure the page gives agrees.
* **The verdict stays inside its fixture.** One emulator, cellular up within 2 s; the page names that a carrier slower
  than 10 s is not shown and labels `OnNoNewNetwork` as *theory*. The design line ("with and without a cellular
  network up at the drop") and the line doc say no more.

## m1: closed

The sentence is now labelled *measured* and says "covers", not "explains". Read again from
`switch-event-order/2026-12-22/`: request 233 (`CELLULAR`, the search app) registered 13:55:58.765 and released
14:00:11.588 (emulator clock); host 1 099 ms ahead (`clocks.txt`); `built` round 2 ran 13:58:42.7 to 13:59:44.1 (host),
its return at 13:59:02.9; `watch.jsonl` holds cellular 110 from 13:55:59.982 to 14:00:57.975 (146 readings); the log's
other requests in the window name no `CELLULAR` alone; no other `built` round falls inside. Overlap is measured; that the
request kept the network is still a reading, which the word "covers" does not overstate.

## Code

40 lab tests pass (`emulator_networks_test`, `handover_test`); comment budget OK. 15 mutants redone on `per_round`'s
drop check and `cellular_holders`: 13 killed. Survivors: `.*?` made greedy before `RequestorPkg` (equivalent: one entry a
line); **n1** `default != "WIFI"` made `== "CELLULAR"` survives, as a reading with no default network is not in the test
(a nit: no such reading in the rows). Workflow: one line, `CELLULAR_HOLDERS_OFF=1`; still this branch only, `contents:
read`, no secret. Nothing outside the brief changed (diff: the workflow line, `emulator_switch.sh`,
`emulator_networks.py` and its test, the page, the rows, one line each of `design.md` and the line doc).

## For the merge (not a finding of this fix)

`claude/emulator-data-off` moved after the branch forked (`3e371c866`, `f16f7a738`). A merge conflicts in three files:
`emulator_networks.py` (this fix's `per_round` beside the base's new `socket_networks`/`switch_dials`: keep both, and
the base's `order`/`dials` branch with this fix's `clocks` argument), `docs/lines/transport.md` (take this branch's
question-3 line after the base's question-2 correction), and `switch-event-order.md` §answers (take the base's withdrawn
(2) and this branch's (3) pointer). The last two predate this fix (they conflict at `d54e77984` too).
