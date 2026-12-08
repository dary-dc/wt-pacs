state: started
started: 2026-12-08 20:50 UTC
heartbeat: 2026-12-08 21:02 UTC
by: aWSdhofn
outputs: claude/host-t7-publish 027898412 (deploy.sh published mode + its test, both mutants killed)
## Resume
Running the blocks (a driver in this session: jobs on lab-host/jobs, asks on claude/net-check; each block's run id lands below as it completes). A resume: read lab-host/jobs and claude/net-check's log for the t7 blocks done, start at the next block, end on H. Plan: a branch claude/host-t7-publish from claude/release-v0 4c07d34da with lab/host/deploy.sh taking an optional
second argument, published (compose.yml alone, WS_URL through nginx's 443); the rule written here before any row; then
six blocks P H H P P H, each a lab-host/jobs deploy of 4c07d34da in that arm, then one net-check run (usb_cine, ts wasm ws,
3 rounds); ends on H, the deploy the host had.

## Protocol (written 2026-12-08 20:51 UTC, before any row, by this session)

* **Arms**: H, the deploy as decided (`compose.yml` + `compose.host.yml`, the transport on the host's network); P, the same
  image (claude/release-v0 4c07d34da, built by image run 48139073491) with `compose.yml` alone: UDP 4433 published from
  Docker's bridge (**rootful** Docker: kernel DNAT, conntrack, bridge, veth), the WebSocket through nginx's 443. The host
  has no rootless runtime, so T7's theory about rootless publish (pasta's tap, `docs/transport/network-mode.md` §1-2) is
  **not** tested here; only its rootful row is.
* **Blocks**: P H H P P H. A block is one `lab-host/jobs` job, `deploy.sh 4c07d34da... [published]` (job commit
  027898412), answered on `lab-host/results`, then one net-check run (a push of `lab/net-client/ask.json` on
  `claude/net-check`): usb_cine, `--decoder htj2k`, arms ts, wasm, ws in `lab/order.mjs`'s rotation, 3 rounds. 54 checks.
  The last block leaves the host on H, as found.
* **Confound named**: each run lands on its own GitHub-hosted runner, region and RTT (`where.sh`'s five TCP connects);
  so the H blocks' own spread is the A/A against which P is read.
* **Readings**: per check, complete and exact or not, fill and first exact picture (the check's own lines).
* **Rule** (on the WebTransport arms ts and wasm; ws is reported, not decided, its path differs between arms):
  1. A P check not complete and exact while every H check is: **H holds, publish breaks delivery** (decided for this host).
  2. Else, per block, the median fill of its ts and wasm checks. If every P block's median is above every H block's, and
     by more than the H blocks' range: **publish costs time at this rate**, H holds on evidence. If the P medians fall
     inside the H range: **no cost detectable at this rate and this RTT**; H stays the decision of 2026-12-01, which
     this does not overturn, and publish is shown not to break delivery. P below every H by more than H's range:
     reported, a proposal only.
  3. **Ceiling**: usb_cine is small (64 x 512^2, 8-bit); its fill rate is read off the rows and is the only rate claimed.
     Nothing past it, and nothing past the host's about 50 Mbit/s, nothing about loss under load or phones.

## Blocks

* 1 P: job 20261208-2051-t7-b1-p exit 0 (healthy in 27 s); net-check run 48158826753, 0 of 9 failed; rows in HOST-T7-PUBLISH/b1-P-48158826753.txt
* 2 H: job 20261208-2055-t7-b2-h exit 0; run 48159578296, net-check: 0 of 9 checks failed
* 3 H: job 20261208-2058-t7-b3-h exit 0; run 48160197352, net-check: 0 of 9 checks failed
