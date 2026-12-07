state: done
started: 2026-12-07 16:16 UTC
heartbeat: 2026-12-07 16:22 UTC
by: 814rmZG3
outputs: claude/net-client-actions 77b992d00 (from claude/release-v0 77ee2a51e): docs/design/net-client-actions.md (its own page: claude/lab-host was not pushed at the claim; fold it into lab-host.md when LAB-HOST-BUILD lands), the probe .github/workflows/net-probe.yml and lab/net-client/ (probe.mjs, where.sh, rows/2026-12-07.txt), docs/lines/transport.md §In flight. No PR (the row's output names none; the probe workflow is not for a release).
## Result
1. **Usable, for one kind of check**: the product over a real internet path from a datacenter, the lab host's 50 Mbit/s its ceiling.
2. **Sources** (docs.github.com, opened 2026-12-07, quoted on the page): free for public repositories; 6 h a job; 20 concurrent jobs (Free);
   4 CPUs, 16 GB, passwordless sudo; jobs on AWS or Azure, no region named; **no page says anything of UDP, QUIC or ports**.
3. **Probe, measured** (run 47864930072, 3 jobs, ubuntu-24.04 image 20261129.29.1; 2 AWS kernels, 1 Azure): headless Chromium with
   QUIC forced reached 3 of 3 public origins over h3 in every job; DNS over UDP ok. Negative control from a cloud session: 0 of 1.
   Headless WebTransport on that image is already green in every gate run (check.mjs --url on loopback). Limits: CDN edges near
   the runner, UDP 443 only; **UDP 4433/4434 to a far host not tested** (the first real check is that test). Azure's rmem_max
   1 MiB against AWS's 4 MiB (theory: can move a fill; each run records its kernel).
4. **Designed, not built**: push to claude/net-check (not workflow_dispatch, which needs the file on main), secret LAB_HOST_URL,
   one job at a time, check.mjs --url on ts, wasm and ws arms interleaved, output scrubbed of the host; never pull_request.
5. **Claims**: T7's client off the host; exactness over a real path; WT against WS on that path (part of T6). **Never**: a phone,
   a radio link, a carrier's UDP filtering, a fixed region (T1, T2's real RTTs, T8, T11 stay with the phone).

**For the owner, in plain words.** GitHub's free build machines can act as a second test client for the lab host. Their docs
say nothing about whether UDP (which WebTransport needs) gets out, so I ran a three-machine test: every machine reached
public QUIC servers, on both of the clouds GitHub now uses. The same machines already open our viewer over WebTransport in
every gate run. So once your host is up, a workflow can open the real viewer on it from outside, check every frame arrives
exact, and compare WebTransport with the WebSocket on a real internet path. It cannot stand in for the phone: it is a
datacenter with a fast wired link, in a region GitHub does not name, so loss, radio, handovers and carriers that block UDP
are still the phone's to answer. One thing is still unknown: whether ports 4433/4434 get through; the first real run tells.
Nothing for you to decide; building the workflow waits for the host (LAB-HOST-BUILD) and one secret, the host's address.
## Resume
Done. Review: NET-CLIENT-ACTIONS-REVIEW reads docs/design/net-client-actions.md on claude/net-client-actions and the run's logs (gh api repos/dary-dc/wt-pacs/actions/runs/47864930072/jobs).
