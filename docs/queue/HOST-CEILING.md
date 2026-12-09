# HOST-CEILING

state: started
started: 2026-12-09 02:46 UTC
heartbeat: 2026-12-09 03:17 UTC
by: Ghm7QhAZ
outputs: claude/host-ceiling 65104f87d (lab/host/ceiling.py, ceiling.sh, ceiling_test.py, check.sh's ceiling check, lab-host.md §5)
## Resume
2026-12-09 02:46 UTC: claimed. Next: read HOST-FIRST-RUN's job and lab/host/ on claude/release-v0, how runner jobs reach the host, choose the tools; write the job script.
2026-12-09 02:51 UTC: tool built and pushed (claude/host-ceiling 65104f87d; ceiling_test.py 4 claims, 5 mutants killed). Host lock taken. Next: protocol below, then the host job and the net-check runs.
2026-12-09 02:52 UTC: lab-host/jobs 20261209-0252-ceiling pushed (ceiling.sh 2400 at 65104f87d); claude/net-check b47bbd2f8 (65104f87d cherry-picked) and 965bf0b32 (ask, run 1), run 48216498361. Next: runs 2-4 in sequence (edit ask.json's block, push), each after the previous completes; rows from each run's job log (gh api .../actions/jobs/<id>/logs) into docs/queue/HOST-CEILING/; the host job answers on lab-host/results about 03:33.
2026-12-09 02:58 UTC: run 1 (48216498361, westus3) success, 26 rows in HOST-CEILING/run1-48216498361.txt; run 2 pushed (a53915403, run 48217252658). Next: runs 2-4, then the host job's answer, then the verdict.
2026-12-09 03:04 UTC: run 2 (48217252658, southcentralus) success, rows in HOST-CEILING/run2-48217252658.txt; read.py (the rule as code) added; run 3 pushed (9f9045ead, run 48218058133). Next: run 3, run 4, the host job's answer, the verdict.
2026-12-09 03:10 UTC: run 3 (48218058133, us-east-1) success, rows in HOST-CEILING/run3-48218058133.txt; run 4 pushed (44340edeb, run 48218860791). Next: run 4, the host job's answer (about 03:33), the verdict, free the lock.
2026-12-09 03:17 UTC: run 4 (48218860791, westus3) success; read.py over the four runs in HOST-CEILING/verdict.txt; evidence docs/transport/evidence/host-ceiling.md and lab-host.md §8 on claude/host-ceiling 3c8274f48. Next: the host job's answer (lab-host/results results/20261209-0252-ceiling, about 03:33), copy it here, free HOST-LOCK, the result, done.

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
