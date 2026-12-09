# HOST-CEILING

state: done
started: 2026-12-09 02:46 UTC
heartbeat: 2026-12-09 03:33 UTC
by: Ghm7QhAZ
outputs: claude/host-ceiling 3c8274f48 (65104f87d: lab/host/ceiling.py, ceiling.sh, ceiling_test.py (4 claims, 5 mutants killed, in the gate), check.sh's ceiling check, lab-host.md §5; 3c8274f48: docs/transport/evidence/host-ceiling.md, lab-host.md §8, docs/lines/transport.md); lab-host/jobs 20261209-0252-ceiling, exit 0; claude/net-check b47bbd2f8 (65104f87d cherry-picked), 965bf0b32, a53915403, 9f9045ead, 44340edeb; net-check runs 48216498361 48217252658 48218058133 48218860791; rows in docs/queue/HOST-CEILING/. No PR (none asked), nothing merged.
## Resume
2026-12-09 02:46 UTC: claimed. Next: read HOST-FIRST-RUN's job and lab/host/ on claude/release-v0, how runner jobs reach the host, choose the tools; write the job script.
2026-12-09 02:51 UTC: tool built and pushed (claude/host-ceiling 65104f87d; ceiling_test.py 4 claims, 5 mutants killed). Host lock taken. Next: protocol below, then the host job and the net-check runs.
2026-12-09 02:52 UTC: lab-host/jobs 20261209-0252-ceiling pushed (ceiling.sh 2400 at 65104f87d); claude/net-check b47bbd2f8 (65104f87d cherry-picked) and 965bf0b32 (ask, run 1), run 48216498361. Next: runs 2-4 in sequence (edit ask.json's block, push), each after the previous completes; rows from each run's job log (gh api .../actions/jobs/<id>/logs) into docs/queue/HOST-CEILING/; the host job answers on lab-host/results about 03:33.
2026-12-09 02:58 UTC: run 1 (48216498361, westus3) success, 26 rows in HOST-CEILING/run1-48216498361.txt; run 2 pushed (a53915403, run 48217252658). Next: runs 2-4, then the host job's answer, then the verdict.
2026-12-09 03:04 UTC: run 2 (48217252658, southcentralus) success, rows in HOST-CEILING/run2-48217252658.txt; read.py (the rule as code) added; run 3 pushed (9f9045ead, run 48218058133). Next: run 3, run 4, the host job's answer, the verdict.
2026-12-09 03:10 UTC: run 3 (48218058133, us-east-1) success, rows in HOST-CEILING/run3-48218058133.txt; run 4 pushed (44340edeb, run 48218860791). Next: run 4, the host job's answer (about 03:33), the verdict, free the lock.
2026-12-09 03:17 UTC: run 4 (48218860791, westus3) success; read.py over the four runs in HOST-CEILING/verdict.txt; evidence docs/transport/evidence/host-ceiling.md and lab-host.md §8 on claude/host-ceiling 3c8274f48. Next: the host job's answer (lab-host/results results/20261209-0252-ceiling, about 03:33), copy it here, free HOST-LOCK, the result, done.
2026-12-09 03:33 UTC: the host job answered exit 0 (02:52:31 to 03:32:32, 104 rows, no error; copy HOST-CEILING/host-server-20261209-0252.jsonl). HOST-LOCK freed. Gate: `scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container (no built WASM client); the steps this change touches run green by hand (ceiling_test, runner_test, scrub_test, comment budget). Done. Next: HOST-CEILING-REVIEW (blind, rows from the job logs: gh api repos/dary-dc/wt-pacs/actions/runs/<id>/jobs, then /actions/jobs/<id>/logs).

## Protocol (written 2026-12-09 02:51 UTC, before any row, by this session)

* **Fixtures**: the lab host (2 vCPU, about 1 GB, the deploy on H, server and web up, the pair's exact server not running,
  so 4434 is free); GitHub-hosted `ubuntu-24.04` runners (4 vCPU), one a run, the region GitHub picks (read from the job
  log's set-up lines); the tool `lab/host/ceiling.py` at 65104f87d, standard-library Python on both ends.
* **Host side**: one `lab-host/jobs` job, `ceiling.sh 2400` (40 min serving TCP and UDP 4434), timeout 2 500 s.
* **Client side**: four `net-check` runs in sequence (`ask.json` `{"check": "ceiling", "rounds": 2}`), each a fresh runner.
  A round: UDP echo at rest (100 probes at 10 a second), TCP down and up 8 s each, UDP down and up at 12.5, 25, 50, 100,
  150 Mbit/s offered, 8 s each, 1 200-byte datagrams; the order rotated three places a round (`plan`).
* **Readings**: down is host to runner (the host's egress, the direction a viewer loads), up the other way.
  UDP: received rate (mean over the receive span), loss = 1 - unique received / sent. TCP: the steady median of 0.5 s bins
  after the first 2 s. RTT: min, median, p95 of the echoes; loss at rest = 1 - echoed / probes.
* **Rule** (per direction):
  1. A run's UDP ceiling is the highest received rate over its offered rates; the highest offered rate carried with loss
     at or under 1 % in both rounds is reported beside it.
  2. The stated ceiling is the median of the runs' ceilings, the spread their min and max; TCP the same over runs and rounds.
  3. **The bound** of a test at saturation: runner if its `RcvbufErrors` rose or its CPU busy share passed 80 %, host if
     the host's did, else the link (between them, provider policing included: not told apart).
  4. The host's CPU at the ceiling is the tool's (a Python loop), labelled so; the product's is not measured here.
* **Claims nothing** past the highest offered rate (150 Mbit/s), about phones or radio, or about any region not landed in.

## Result

* **UDP, measured**: the path carries **52.95 Mbit/s down** (host to runner; spread 52.47-53.16, 4 runs) and **52.91 up**
  (52.15-53.47); 50 Mbit/s offered is carried at at most 0.8 % loss down in all four runs, up at 0.7-1.8 % (25 carried at 0).
  Above about 53 the excess is lost each way.
* **TCP, measured**: one cubic flow, steady **46.85 down** (39.39-51.07, 8 tests) and **44.65 up** (32.41-49.07).
* **RTT at rest**: median 113.7 (us-east-1), 142.6-144.4 (southcentralus), 158.4-160.9 ms (westus3 twice); p95 up to 203 ms;
  800 of 800 probes echoed.
* *Corrected 2026-12-09 04:43 UTC (HOST-CEILING-FIX, from HOST-CEILING-REVIEW's B1): the down bound below is wrong. The
  host's `SndbufErrors` cover all the loss at 50 offered but only 3-13 % at 100 and 9-28 % at 150; the cap, about 53 Mbit/s,
  lies outside both kernels each way (provider shaping of either machine or the path, not told apart); the host's queue
  only adds burst drops below it. The counter is now sourced (Linux v6.12 `udp_send_skb`). The old line is kept:*
* **Bound**: down, the host's own egress: its `SndbufErrors` rose from 50 Mbit/s on, the runner's `RcvbufErrors` stayed 0,
  no send failed (**derived**; that a full device queue counts there is **theory**). Up, the link: no counter rose, host CPU
  16-22 %. The tool's host CPU: about 9 % idle, 22-27 % sending 50, 54-78 % offered 150 (a Python loop, not the product).
* **Fixtures and limits**: the lab host (2 vCPU, about 1 GB, the deploy on H idle); four GitHub-hosted runners (4 vCPU,
  rmem_max 1 MiB) in westus3 (2), southcentralus, us-east-1; 02:53-03:16 UTC on one night; nothing over 150 Mbit/s offered;
  no phone, no radio. Evidence: `claude/host-ceiling:docs/transport/evidence/host-ceiling.md`.
* **Ceiling to cite**: no transport result on this host claims a delivered rate above 50 Mbit/s, and one below it is the
  transport's own only where the host shows no send error in the same test.
* **For the owner, in plain words**: the lab host's connection to the internet carries about 53 megabits a second in each
  direction, steadily, from GitHub's machines on both US coasts, with 114 to 160 ms of round trip. A single ordinary TCP
  download reaches about 47. What limits the host's sending is the host's own network allowance, not the path. *(Corrected 2026-12-09: wrong. The limit is outside the host in both directions; the host drops only a small part of the excess, and tuning its network settings would not raise the ceiling.)* So any
  transport comparison on this host must stay below about 50 Mbit/s; a question that needs more (several sessions at
  speed, a large study's fill at full rate) needs the faster host rented by the hour. No decision is asked of you.
