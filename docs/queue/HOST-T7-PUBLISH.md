state: done
started: 2026-12-08 20:50 UTC
heartbeat: 2026-12-08 21:13 UTC
by: aWSdhofn
outputs: claude/host-t7-publish ad9c2fe3b (027898412: lab/host/deploy.sh `published` and its test in lab/host/runner_test.py, two mutants killed; docs/lines/transport.md); lab-host/jobs: six jobs 20261208-2051-t7-b1-p to -2109-t7-b6-h, answered exit 0 on lab-host/results; claude/net-check 4634b004b..73e8dec60, runs 48158826753 48159578296 48160197352 48160726940 48161434257 48162133470; rows in docs/queue/HOST-T7-PUBLISH/. No PR (none asked), nothing merged.
## Resume
Done. The host was left on H (block 6), as found. Next: HOST-T7-PUBLISH-REVIEW (blind, rows from the run logs).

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

## Blocks (each job and run exit 0 / success)

* 1 P: job 20261208-2051-t7-b1-p exit 0 (healthy in 27 s); net-check run 48158826753, 0 of 9 failed; rows in HOST-T7-PUBLISH/b1-P-48158826753.txt
* 2 H: job 20261208-2055-t7-b2-h exit 0; run 48159578296, net-check: 0 of 9 checks failed
* 3 H: job 20261208-2058-t7-b3-h exit 0; run 48160197352, net-check: 0 of 9 checks failed
* 4 P: job 20261208-2102-t7-b4-p exit 0; run 48160726940, net-check: 0 of 9 checks failed
* 5 P: job 20261208-2105-t7-b5-p exit 0; run 48161434257, net-check: 0 of 9 checks failed
* 6 H: job 20261208-2109-t7-b6-h exit 0; run 48162133470, net-check: 0 of 9 checks failed

## Result

**Measured** (the check's own lines; WT = ts and wasm, 6 checks a block; ms; runner region from the provisioner's header, RTT the
median of `where.sh`'s five TCP connects):

| block | arm | runner region | RTT | WT fill median [range] | WT first exact median [range] | ws fill (3) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | P | us-east-1 | 114 | 2 768 [2 495-3 079] | 1 848 [1 663-2 273] | 3 378, 2 505, 3 053 |
| 2 | H | eastus2 | 117 | 2 890 [2 635-3 171] | 2 050 [1 842-2 289] | 2 416, 2 729, 2 418 |
| 3 | H | centralus | 139 | 3 466 [3 069-3 606] | 2 424 [2 022-2 647] | 2 916, 2 790, 2 819 |
| 4 | P | westus | 173 | 4 182 [3 727-4 409] | 2 740 [2 501-3 229] | 3 412, 3 487, 3 408 |
| 5 | P | us-west-2 | 197 | 4 446 [3 997-5 027] | 3 136 [2 667-3 611] | 3 751, 4 023, 3 980 |
| 6 | H | us-east-1 | 114 | 2 770 [2 489-3 019] | 1 875 [1 673-2 238] | 2 371, 2 380, 2 493 |

* **Rule 1: not met.** 54 of 54 checks complete, exact and drawn, 64/64 frames each, on both arms: publishing from Docker's
  rootful bridge breaks nothing on this path.
* **Rule 2: neither of its decisive clauses holds as written.** P's block medians are 2 768, 4 182, 4 446 against H's range
  2 770-3 466: one inside, two above. The confound named before the rows decides how to read it: fill follows the runner's
  RTT in both arms (H 114 → 2 770, 139 → 3 466; P 114 → 2 768, 197 → 4 446), and the two P blocks above H's range are the
  two farthest runners. **The one like-for-like pair** (blocks 1 and 6: same region, same 114 ms) **ties**: fill 2 768 against
  2 770, first exact 1 848 against 1 875. Verdict, by the rule's spirit and labelled so: **no cost of rootful publish
  detectable at this rate and RTT**; host networking stays the decision of 2026-12-01, not overturned and not newly proven.
  The region draw is the protocol's flaw: a rerun should pin runs to one region or compare within a run.
* **ws, reported not decided** (its path differs: P through nginx's 443, H to the server's own TCP 4433): in the matched
  pair, fill 3 378/2 505/3 053 (P) against 2 371/2 380/2 493 (H), first exact similar (1 573-1 746 against 1 620-1 653).
  Three checks each, one region: a hint that nginx's hop costs the WebSocket's fill, not a finding.
* **Ceiling** (*derived*): usb_cine is 64 x 512^2 8-bit, 16.8 MB decoded; its coded bytes were not read here, so the rate
  is at most 16.8 MB in 2.5 s, about 54 Mbit/s, and less by the coding's ratio; the host's about 50 Mbit/s was not shown
  to bind. Nothing is claimed about loss under load, a congested link, a phone, or rootless podman (pasta's tap, T7's
  theory, `docs/transport/network-mode.md` §1-2), which this host, with rootful Docker only, cannot run.
* **Fixtures and limits**: one host (2 vCPU, about 1 GB, about 50 Mbit/s, rootful Docker), six GitHub-hosted runners in five
  US regions, headless Chromium on SwiftShader, one small series (lossy-sourced ultrasound), 3 rounds a block, one image
  (claude/release-v0 4c07d34da).

**For the owner, in plain words**: the server can reach the network two ways inside its container host: sharing the
machine's own network (what we deploy) or behind Docker's port forwarding. I switched the lab host between the two six
times and each time had GitHub's machines open the ultrasound clip over the internet. Both ways delivered every frame
exactly, all 54 times. Speed was the same when the testing machine was in the same place (2.77 s either way to the full
clip), but GitHub put some runs on the far coast, which slowed those whatever the mode, so the test cannot say more
than "no difference visible at this small size". The worry behind this question was the rootless kind of forwarding,
which this host does not use, so that part stays theory. Nothing to decide: the current setup stays.
