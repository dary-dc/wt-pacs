state: done
started: 2026-12-08 21:39 UTC
heartbeat: 2026-12-08 21:38 UTC
by: QiJFAb9n
outputs: findings in this file. Read: docs/queue/HOST-T7-PUBLISH.md and HOST-T7-PUBLISH/ at claude/work-ledger 11d1cf1d8;
  claude/host-t7-publish ad9c2fe3b (027898412, ad9c2fe3b); lab-host/jobs f3b1cdd40..995300021; lab-host/results 36229c3db..9fe678feb;
  the logs of net-check runs 48158826753 48159578296 48160197352 48160726940 48161434257 48162133470. Nothing pushed to the reviewed branch.
## Resume
Done. Next: none for this row. No blocker, so nothing appended.

## Verdict: no blocker

The rows were re-read blind from the six runs' own logs (step "The check, scrubbed of the host", fetched with
`gh api repos/dary-dc/wt-pacs/actions/runs/<id>/logs`) and parsed by a script of this session before the author's table was read.

**Measured, re-read** (WT = ts and wasm, 6 checks a block; ms; RTT the median of the five TCP connects; region from "Set up job"):

| block | arm | region | RTT | WT fill median [range] | WT first exact median [range] | fill / RTT (*derived*) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | P | us-east-1 | 114.0 | 2 767.5 [2 495-3 079] | 1 848.5 [1 663-2 273] | 24.3 |
| 2 | H | eastus2 | 116.8 | 2 889.5 [2 635-3 171] | 2 050.5 [1 842-2 289] | 24.7 |
| 3 | H | centralus | 138.6 | 3 465.5 [3 069-3 606] | 2 423.5 [2 022-2 647] | 25.0 |
| 4 | P | westus | 173.1 | 4 182 [3 727-4 409] | 2 740.5 [2 501-3 229] | 24.2 |
| 5 | P | us-west-2 | 196.6 | 4 446 [3 997-5 027] | 3 136 [2 667-3 611] | 22.6 |
| 6 | H | us-east-1 | 113.9 | 2 769.5 [2 489-3 019] | 1 875 [1 673-2 238] | 24.3 |

Every number of the author's table matches (rounded). 54 of 54 checks read "every frame complete, exact and drawn", 64/64
received and exact; every run's conclusion is success. The ws fills and the ws first-exact ranges quoted match too.

**Checked besides the rows.**

* *The arm of each block.* The six jobs on `lab-host/jobs` carry `published` for blocks 1, 4, 5 and none for 2, 3, 6, all at job
  commit 027898412 and image 4c07d34da; each answer on `lab-host/results` (exit 0) landed before its run's first step, and each
  next job after the run's last check (b1 answered 20:52:35, run 20:53:05-20:54:59; ... b6 answered 21:10:13, run 21:10:30-21:12:20).
  The containers were recreated at each switch (b1, b2, b4, b6) and left running where the arm repeated (b3, b5), as a change of
  compose files predicts.
* *The code.* `deploy.sh`'s `published` mode leaves out `compose.host.yml` (whose `network_mode: host` and `ports: !reset []` are
  the H arm) and points the WebSocket at nginx; `compose.yml` publishes `4433:4433/udp`. The new test passes (18 of 18 in
  `runner_test.py`) and **four mutants of this review's own all fail it**: the mode test inverted, the `WS_URL` export removed,
  the mode's validation removed, the default made `published`. `scripts/comment_budget.sh`: ok.
* *Public repository.* No address, host name or provider detail of the host in the status file, the rows or the line doc; the
  host's URL is masked in the logs.

**Findings (none a blocker).**

* **m1, the rule's gap and the reading by its spirit.** Rule 2 as pre-registered has no clause for P medians split across H's range
  (one inside, two above by 716 and 980 ms, more than H's range of 696). The author says so and reads it through the confound named
  before the rows, labelled as a reading. This review adds one *derived* number, not pre-registered: fill per ms of RTT is 24.3-25.0
  for H and 22.6-24.3 for P, so no P block is slower than H once the runner's distance is divided out. That supports the verdict
  without making it more than it is: **no cost of rootful publish detectable at this rate and these RTTs**; host networking stays
  the 2026-12-01 decision, not newly proven. The only like-for-like pair is one block each (6 checks a side).
* **m2, the arm is not printed by the host.** `deploy.sh`'s output names images and digests but not the network mode; the arm is
  read from the job's args and the recreate pattern above. A rerun is cheaper to audit if the job prints
  `docker inspect -f '{{.HostConfig.NetworkMode}}' wt-pacs-server-1`.
* **m3, not re-checkable here.** The host's runtime (rootful Docker, no rootless) and its size come from the author and the host's
  design page, not from any log this review read.
* **m4, the protocol's flaw is the author's own finding and stands**: a rerun should pin the region or alternate both arms
  inside one runner's session; with 3 of 6 runners off the east coast the region draw, not the arm, set the spread.

**Fixtures and limits.** One host (about 50 Mbit/s, rootful Docker by the author's account), six GitHub-hosted runners in five US
regions, headless Chromium on SwiftShader, one small series (`usb_cine`, 64 x 512^2 8-bit), 3 rounds a block, one image. Nothing
here about rootless publish (T7's theory), loss under load, a congested link or a phone.

**For the owner, in plain words.** I re-read every number of the publish-against-host-network test straight from GitHub's logs,
without looking at the author's table first, and they all match. The host really was switched between the two modes as claimed, in
the claimed order, and every one of the 54 openings of the clip delivered every frame exactly. The two slow results in the
"published" mode came from GitHub machines on the far coast; dividing each run's time by its distance to the host, the published
mode is never slower. So the conclusion holds as the author wrote it: no difference visible at this size, the current setup stays,
and the rootless case it was worried about remains untested theory. Nothing to decide.
