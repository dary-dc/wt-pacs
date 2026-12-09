state: done
started: 2026-12-09T07:16Z
heartbeat: 2026-12-09T07:21Z
by: aTyuDJyr
outputs: this file only (claude/work-ledger). claude/host-link-profile at f00b96679 (PR 512, draft) read, not changed; nothing run against the host; nothing merged.
## Resume
2026-12-09T07:21Z: done. Nothing left to resume. No blocker, so no fix row; M1 and M2 are for the rows that use the profile (HOST-ASK-QUEUE, HOST-CC-POLICER, HOST-OUTAGE) and HOST-TOOLS-GATHER, m1-m2 and n1-n3 may ride on any later commit to the branch. Next in the queue: HOST-TOOLS-GATHER once HOST-ARMS-REVIEW is done; the coordinator's install of §10 may go ahead.

## Read

`git diff origin/claude/release-v0...origin/claude/host-link-profile` (6 files, +349): `lab/host/egress-profile`, `lab/host/link-profile.sh`,
`lab/host/egress-profile_test.sh`, `scripts/gate.sh`, `docs/design/lab-host.md` §10, `docs/lines/transport.md`; against the row's output
cell, HOST-LINK-PROFILE's Result, its run log `docs/queue/HOST-LINK-PROFILE/run-48246515873.txt` and workflow `egress-profile-check.yml`,
`lab/host/runner.py`, `deploy/compose.yml` and `compose.host.yml`, `claude/cell-profiles:docs/transport/link-profiles.md` §4,
`docs/queue/TRANSPORT-HOST-PROGRAM.md` ranks 2-4, and `claude/host-arms`.

## Checked (each labelled)

* **The kernel quotes are verbatim** (*source*, fetched from `torvalds/linux` tag v6.8 today): `sch_netem.c` line 463-464 "`/* Drop packet? */`
  `if (loss_event(q)) {`", lines 417-419 "netem can't properly corrupt a megapacket (like we get from GSO), so instead when we statistically
  choose to corrupt one, we instead segment it"; `sch_tbf.c` lines 246-249 "`if (qdisc_pkt_len(skb) > q->max_size) {` `if (skb_is_gso(skb) &&`
  `skb_gso_validate_mac_len(skb, q->max_size))` `return tbf_segment(skb, sch, to_free);`". The loss path drops the whole skb once
  (`--count`, then `__qdisc_drop`), so the splitter's reason holds. tbf's `max_size` comes from `burst` (lines 393-396): MTU + 64 leaves the
  14-byte Ethernet header room (*derived*: 1 564 B at 10 Gbit/s survives the ns rounding as about 1 563 B > 1 514 B).
* **The derived numbers**: 3 300 x 12 000 bit / 50 Mbit/s = 0.792 s; 0.792 s x 40 Mbit/s / 12 000 bit = 2 640 packets (*derived*, reproduced).
  §4 says "delay is one way", as the helper applies it.
* **The ports reach the qdisc as the helper assumes** (*read*): `compose.host.yml` puts both servers in `network_mode: host`, so UDP/TCP 4433
  and 4434 leave with those source ports, no NAT; only `web`'s 443 is Docker-published (the page's §10 says so, *theory*, unchecked on the
  host). Ephemeral ports (32768-60999 by Linux's default) cannot collide with 443/4433/4434, so the runner's fetch and push are never shaped.
* **The run log**: PASS, and 13 `killed:` lines, no `SURVIVED`, no `NOT APPLIED` (*measured* by the author, GitHub-hosted runner, kernel
  7.0.0-1018-aws, one run, at a888c94a0; the helper, test and job are byte-identical at f00b96679: only the workflow and the line doc changed).
  Not re-run here: this container has neither `ip` nor netem.
* **The deadline survives `sudo` with `use_pty`** (*measured*, this container, sudo 1.9.15p5, `Defaults use_pty`, one run each): a script
  that starts `setsid bash -c "sleep 3; ..." &` as the helper does, run by `sudo -n` from root and from an unprivileged user through a
  one-command sudoers line like §10's, exits at once; its child is its own group and session leader (pid = pgid = sid, so `setsid` did not
  fork and the pid file names the group `clear` kills) and fires 3 s later. The page lists "the sudo line" as not tested; this closes the
  part that matters (that sudo does not take the deadline down with it), not the host's own sudoers.
* **The runner's exact path removes the profile at once** (*measured*, this container, a fake helper that logs its calls, one run each):
  `timeout --kill-after=30 2 nice -n 10 bash link-profile.sh lte-40 600`, as `runner.py` runs a job, exits 124 after 2.02 s, the helper
  called `apply lte-40 660`, then `show` and `clear` within 5 ms of the SIGTERM; `profile.csv` holds `applied` and `cleared`. The same with
  `link-profile.sh` started in the background inside another job (M1's recipe): cleared at the SIGTERM too, since `timeout` signals the group.
* `scripts/comment_budget.sh`: ok. `bash -n`: ok. No host value, product, vendor or person name in the diff.

## Findings

No blocker.

* **M1, the runner is serial, so the profile and the server arms cannot be two jobs.** `runner.py` runs jobs "one at a time", and
  `link-profile.sh` occupies the runner for its whole hold. Ranks 2 and 3 of the program (HOST-ASK-QUEUE, HOST-CC-POLICER) want HOST-ARMS's
  ABBA switching *under* the LTE profile; `arms.py` knows nothing of the profile and §10 says only "held while the clients run". Started as
  two jobs, the profile and the arms never overlap. It works when one job does both: a `lab/host/*.sh` that runs `link-profile.sh <profile>
  <hold> &` and then `arms.sh ...` (*measured* above with a fake helper: cleared on the runner's SIGTERM; the root-side deadline covers a
  SIGKILL). Owed by: HOST-TOOLS-GATHER or the first of HOST-ASK-QUEUE and HOST-CC-POLICER, plus one sentence in §10. HOST-OUTAGE (fixed
  server) works as built.
* **M2, `outage` is one-way.** It drops the server's egress only; the client's packets still reach the server. A radio outage drops both
  ways. *Theory*: the server then sees the client's close and its re-dial Initials during the outage (admission counts per address, 64,
  `server/src/transport/admission.rs`), where a two-way outage leaves the old session to the idle timeout and sends nothing in. The client's
  resume timing, which rank 4's rule reads, is predicted the same; the server's rows during the outage are not those of a radio outage.
  HOST-OUTAGE names it under what it cannot claim (or reads the server's session count across the outage to show it does not matter).
  §10's table says "total loss": "total loss, server to client" is the true form.
* **m1, a failed `apply` leaves a partial profile with no deadline.** `apply` adds the root, tbf, netem and the filters, then starts the
  deadline; a `tc` failure between them (e.g. a missing module) exits under `set -e` with `7a70:` installed and nothing to remove it but
  a `clear`. The job's EXIT trap does that `clear`, so only a direct call is exposed (the coordinator's install check). Start the deadline
  before the first `tc`, or `trap clear_profile ERR` in `apply`.
* **m2, "each of 14 mutants"** (the Result) and the run log's 13 `killed:` lines and the workflow's 13 `mutate` calls: 13.
* **n1**, `--can-run` probes `prio`, `netem` and `u32`, not `tbf`, which the test and the gate's skip message name: a kernel without
  `sch_tbf` fails the gate rather than skipping.
* **n2**, the test shares `/run/wt-pacs-egress-profile.pid` with a real helper and its cleanup `rm -f`s it: run as root on the lab host
  during a profile, it would leave the real deadline uncancellable by `clear` (the deadline still fires). Not run there; one line in the test's
  header, or a `PIDFILE` the test can point elsewhere.
* **n3**, IPv4 only (`protocol ip`, the page says so): a client reaching the host over IPv6 is not shaped. The measuring rows name the
  clients' address family.

## Fixtures and limits

The author's one GitHub-hosted run (veth between two namespaces, not the host); this container for sudo and the runner's timeout with a fake
helper (no `tc` work, no netem, no `ip`). Not checked by anyone: the host's sudoers and kernel modules, Docker's NAT for 443, the host's MTU,
a reboot, netem's rate and queue under load. The gate not run whole (no netem here; the author's `--quick` stopped at a missing WASM build).

## Result

No blocker. The switch does what its row asks, on the product's ports only, and comes off by the job's end, the runner's SIGTERM
(re-checked through `timeout` and `nice` as the runner calls it) and a root deadline that survives `sudo` (checked here). Two majors for
the rows that use it: the runner runs one job at a time, so a measuring row that wants arms under a profile runs both from one job (a
recipe that works is above); and the outage drops only the server-to-client direction. Two minors, three nits.

**In plain words, for the owner.** The switch that makes the lab host's link look like LTE, or cuts it, is sound, and the coordinator can
install it. I checked its kernel quotes against the kernel's source, its arithmetic, that the safety timer survives the way sudo runs it,
and that the host's job runner removes the profile at once when it stops a job. Two things matter for the measurements that will use it.
First, the host runs one job at a time, so a row that wants to switch server versions while the LTE profile is on must do both in one
job; started as two jobs, they would run one after the other and never together. Second, the "outage" cuts only what the server sends,
not what it receives, which a real radio outage would also cut; the outage row should say so, because the server's view of the outage
is not a phone's. No decision is asked of the owner.
