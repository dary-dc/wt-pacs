state: done
started: 2026-12-11 12:15 UTC
heartbeat: 2026-12-11 19:45 UTC
by: local session t-wrk (the coordinator's brief, item 2 of docs/lines/coordination.md §Resume 2026-12-11, 03:45 UTC)
outputs: this file; docs/queue/TCP-IDLE-CHECK/ (toggle.sh, idle_read.py, switch.log, rows.txt by TCP-IDLE-CHECK-ROWS, reading.txt); claude/net-check 4f7148eda (the ask); lab-host/jobs 20261211-1901-idle-deploy, -1901-idle-h3, -1941-idle-back (all exit 0); workflow run 48854076755
## Resume
2026-12-11 19:58 UTC: done. HOST-LOCK freed 19:57 (the host at `621caeaa5` host mode with stats, the setting 1 everywhere).
`reading.txt` is `idle_read.py rows.txt switch.log` as committed. Next: its blind review (the coordinator queues it).
2026-12-11 19:45 UTC: the run ended 19:41 (48854076755, success). The switcher stopped 19:41:25 (its trap: 1 in every namespace,
read back after by `toggle.sh read`: host, `web`, `server`, `h3` all 1). Blocks 0-6 whole and read back at both ends
(`TCP-IDLE-CHECK/switch.log`); block 7 cut by the stop, dropped by the rule. The trap wrote its `end` line twice on the stop,
the first with no time (its `date` killed with the unit, *theory*); `idle_read.py` now skips a line without a time (a parse fix,
the rule unchanged). The back job `20261211-1941-idle-back` (`621caeaa5 host stats`) queued behind the h3 job (to ~19:53).
Next: the rows (job logs need an authenticated read: `gh` is not on this laptop; asked of the coordinator and the owner).
2026-12-11 19:04 UTC: running. HOST-LOCK 19:01 (the host found at 621caeaa5 host with stats, after the ranked sitting). Jobs
`20261211-1901-idle-deploy` (`621caeaa5 published`, exit 0, 19:02) and `-1901-idle-h3` (8840604d9, `h3.sh 3000`, its nginx up
19:03:00, so to about 19:53). `toggle.sh run 300 12` as the transient unit `wt-pacs-idle-toggle` from 19:03:18 (block 0 at 0 in
the host's, `web`'s, `server`'s and `h3`'s namespaces, read back); the host NTP-synchronized. Ask `claude/net-check` `4f7148eda`,
workflow run 48854076755 from 19:03:34. Next: when the run ends, stop the unit (1 everywhere, read back), the rows
(`read.sh 48854076755`), the switch log, the reading, the deploy back to `621caeaa5 host stats`, HOST-LOCK freed.
2026-12-11 12:18 UTC: amended before any row: a read-back at each block's start and end, a block dropped on a mismatch
(the coordinator's review of the design: "the design is good"). Next unchanged.
2026-12-11 12:15 UTC: the rule below committed before any row. Next: H2-ARM-RUN holds the host first (its deadline); when
HOST-LOCK is free, the procedure below.
## Rule (committed before any row; not to be changed after the first row)

**Question.** TCP-WAYS-RUN found both TCP ways slower than W on an ask after 1 s (C2a) and 5 s (C2a5) of silence. The theory
(unchecked) is the kernel's restart after idle, `tcp_slow_start_after_idle` 1: `tcp_cwnd_restart()` halves the window once a
retransmission timeout of idle (`docs/transport/evidence/stacks.md` §6.2, `claude/tcp-ways`). Checked by intervention: the
setting at 0 against at 1, interleaved in one run, every other thing equal.

**Where the setting acts.** Per network namespace (TCP-WAYS-RUN-REVIEW B1, `TCP-WAYS-RUN-REVIEW/netns-source.txt`). WS's sender
is nginx in the `web` container (`published` deploy, its own namespace); its upstream is the `server` container's; H2's sender is
`h3.sh`'s nginx, `--network host`. So `toggle.sh` writes the value in the host's namespace and in each of `wt-pacs-web-1`,
`wt-pacs-server-1` and `wt-pacs-h3` (`nsenter -n`), reads each back, and logs it. W is QUIC in user space: the setting does not
reach it, so W ÷ W′ (WW) is the in-run placebo.

**Cells.** TCP-WAYS-RUN's T2 alone, unchanged: arms W, WW, WS (nginx's 443), H2 (`--disable-quic`), each round in
`lab/order.mjs`'s order; C2r (frames 0-15 of `dbts_b1`, one fill), C2a (frame 40, 1 s after the fill's end), C2a5 (frame 40
again, 5 s after C2a's end). Harness `claude/net-check` as it is (h3.mjs, T2 of `claude/tcp-ways-data` 8840604d9); ask
`{"check": "h3", "cells": ["T2"], "rounds": 32, "run": 1}`. Server side: deploy `621caeaa5 published` (as TCP-WAYS-RUN),
`h3.sh 3000 dbts_b1 usb_cine-q8-g8 usb_cine` at `8840604d9`; no link profile.

**Interleaving.** `toggle.sh run 300 12 <log>` as root on the host, started before the ask is pushed: blocks of 300 s on the
host's clock in the order 0, 1, 1, 0, 0, 1, 1, 0, ...; at its end (or a stop) every namespace back to 1, read back. A block runs
from one logged switch to the next. A round is kept when its first check's `t0` and last check's `t1` (the runner's clock) lie
inside one block with 5 s to spare at each end; round 0 is the warm-up, dropped; the rest are dropped and counted. The runner's
and the host's clocks are both NTP-disciplined; the 5 s margin is the allowance (the host's offset read at start and end). *Amended 2026-12-11 12:18 UTC, before any row (the coordinator's review of the design)*: every namespace is read back at
the start and the end of each block, logged with the host's time (`toggle.sh`'s `<k>` and `<k>-read` lines); a block whose
read-back differs from its setting anywhere, or finds a container absent, is dropped whole (a container recreated mid-run
comes back in a new namespace at 1 and would silently void a 0 block), and so is a block the stop cuts short.

**Reading** (`TCP-IDLE-CHECK/idle_read.py ROWS LOG`). For arm X in {WS, H2} and reading c in {C2a, C2a5} (C2r the control):
R = X ÷ W in the same round. E = median(R at 0) ÷ median(R at 1) − 1, percentile bootstrap 95 % (10 000 resamples within each
setting, seed 1). The floor m = max(2 %, the farther end of the same E for WW ÷ W). E is **lower** if its interval's upper end
< −m, **higher** if its lower end > m, **no change** if inside ±m, else **not decided**. Beside it, X ÷ W at each setting by
`delivery-prior-art.md` §8.1's rule (median of R − 1 and its interval against that setting's own WW ÷ W A/A floor): worse,
better, tie or not decided. At least 8 kept rounds of X, W and WW at each setting, else not decided.

**What each outcome means**, per X and c:
* **the idle cost goes away**: E lower, and X ÷ W at 0 not worse;
* **the idle cost shrinks, part remains**: E lower, X ÷ W at 0 still worse;
* **not this setting**: E no change, with m under the predicted effect's near end (25 % on C2a, 45 % on C2a5); with a wider m,
  not decided;
* anything else: not decided, said so.
The theory holds for a reading where the cost goes away or shrinks; it is refuted there only by "not this setting".

**Prediction** (*theory*, derived from TCP-WAYS-RUN's medians, `TCP-WAYS-RUN-REVIEW/medians.txt`, if at 0 the ask rides the
window the fill left, as W's does): X ÷ W falls on C2a and C2a5 to about X's fill ratio on C2r (WS 0.95-0.97, H2 0.90-0.94).
From X ÷ W at 1 of 1.36-1.37 (WS C2a), 1.91-2.60 (WS C2a5), 1.58-1.93 (H2 C2a), 2.19-2.73 (H2 C2a5): **E −25 to −55 % on
C2a, −45 to −70 % on C2a5** for both arms; WW's E about 0; C2r's E no change (a fill has no idle before its ask). TCP-WAYS-RUN's
own A/A (WW ÷ W) on C2a was [−10.6, +20.7] % and [−7.1, +8.8] %, on C2a5 [−14.2, +10.0] % and [−7.1, +7.8] %
(`TCP-WAYS-RUN-REVIEW/rederived.txt`): the band this run's placebo is expected near; E's floor (a ratio of two medians over
about 12 rounds each) may be wider. **What could make it partial** (*theory*, not read in the source for the host's kernel):
a second reduction of an application-limited window that the setting does not gate; HTTP/2's or nginx's own pacing after a
pause; the receiver.

**Fixtures and limits** (to be repeated in the Result): `dbts_b1` frames 0-15 (34 277 351 B) and 40 (2 123 432 B); the h3 job
also serves `usb_cine-q8-g8` and `usb_cine`, not read here. The host: 2 vCPU, the path's cap about 53 Mbit/s each way
(`docs/transport/evidence/host-ceiling.md`), which binds C2r; the asks are 2.1 MB, under a second at that rate. The client: one
GitHub-hosted runner (4 vCPU, software GL, a region GitHub picks), Chromium from Playwright 1.56.1. **One run, one runner, one
path**: TCP-WAYS-RUN asked two runs to agree; this run is one, and its verdict is that run's. Never a phone, a radio, a
UDP-blocked network, Firefox or Safari. Data only: nothing here sets a default; the setting is put back to 1 everywhere.

**Procedure.** (1) HOST-LOCK taken. (2) Jobs `deploy.sh 621caeaa5… published` (900 s), then `h3.sh 3000 …` at `8840604d9`
(3 300 s). (3) When the `h3` container is up: host offset read, `toggle.sh run 300 12` started (a transient root unit), the ask
pushed on `claude/net-check`. (4) When the workflow ends: the unit stopped (its trap restores 1), `toggle.sh read`: each
namespace read back at 1. (5) `lab/net-client/read.sh <run>` into `TCP-IDLE-CHECK/rows.txt`, the switch log beside it, `idle_read.py` into
`TCP-IDLE-CHECK/reading.txt`. (6) Job `deploy.sh 621caeaa5… host stats` (as found), its answer read, `toggle.sh read` again: 1 in the host's namespace
and in each container that persists, said so in HOST-LOCK.md.
(7) HOST-LOCK freed; the Result here; the coordinator told. No host value in any file.

## Result

1. **Ran** by the rule as amended before any row: workflow run 48854076755 (AWS us-west-2, TCP connect 189-192 ms, Chromium
   141.0.7390.37, Playwright 1.56.1), cell T2, 32 rounds, 128 checks, **none void**; deploy `621caeaa5` published, the h3 job at
   `8840604d9`. `tcp_slow_start_after_idle` switched on the host's clock in the host's, `web`'s, `server`'s and `h3`'s
   namespaces, blocks of 300 s: 0, 1, 1, 0, 0, 1, 1 kept (each read back at both ends, all four matching), block 7 cut by the
   stop and dropped. Rounds kept: **10 at 0, 13 at 1**; 8 outside a kept block (round 0, the straddles, block 7). Back at 1 in
   every namespace after, read back.
2. **By the rule** (`reading.txt`), E = median(X ÷ W at 0) ÷ median(X ÷ W at 1) − 1, the floor m from WW ÷ W's same E:
   * **C2a5 (5 s of silence): the idle cost goes away for both TCP ways.** WS E −61.3 % [−72.0, −54.4], H2 −58.4 % [−67.6,
     −51.0], m 30.2 %: lower; X ÷ W at 0 not worse (WS −9.3 % [−33.3, +4.2], H2 +2.9 % [−12.2, +18.8], not decided), at 1 worse
     (WS +134.4 % [+125.7, +141.9], H2 +147.4 % [+137.2, +193.8]). Inside the prediction (−45 to −70 %).
   * **C2a (1 s): not decided.** WS E −38.1 % [−52.0, −16.4], H2 −32.2 % [−46.3, −17.6], against m 34.7 % (the placebo's
     interval [−11.4, +34.7]): both intervals wholly below 0 but not below −m. At 1 both worse (WS +35.8 %, H2 +58.4 %), at 0
     neither (WS −15.9 % [−31.0, +3.0], H2 +7.4 % [−11.8, +21.5]). The point estimates sit inside the prediction (−25 to −55 %).
   * **C2r (the fill, the control)**: E WS −2.0 % [−8.3, +3.7], H2 −5.9 % [−18.5, +5.3], m 4.4 %: not decided, no shift past
     the noise either way.
3. **Beside the rule**: the placebo WW ÷ W on C2a5 moved +17.3 % [+0.1, +30.2] between the settings although the setting does
   not reach QUIC (*theory*): noise with 10 and 13 rounds, or a drift the blocks did not balance; it sets C2a5's floor at 30 %,
   which the TCP ways' E still clears. TCP-WAYS-RUN's idle cost is reproduced at 1 (WS C2a5 +134 % here against +94-158 %).
4. **Fixtures and limits**: `dbts_b1` frames 0-15 (34 277 351 B, the fill) and 40 (2 123 432 B, the asks); one GitHub-hosted
   runner (4 vCPU, software GL, AWS us-west-2), one path, one evening; the host 2 vCPU, its path's cap about 53 Mbit/s each way
   (binds C2r; the asks under a second); WS through nginx 443 in the `web` container (published deploy), H2 `h3.sh`'s nginx on
   the host's network. **One run**: TCP-WAYS-RUN asked two runs to agree; this verdict is one run's. Never a phone, a radio, a
   UDP-blocked network, Firefox or Safari. Nothing set as a default.

**For the owner, in plain words**: we turned off TCP's "slow down again after a silence" setting in every place the two TCP
fallbacks send from, every other five minutes, while the same browser asked for an image after 1 and after 5 seconds of
quiet. With the setting off, the 5-second penalty disappeared for both fallbacks: they came back level with our WebTransport,
from more than twice as slow. The 1-second penalty also shrank by about a third, but the run's own noise is too large to call
that one. So the theory holds for the long pause on this path. Whether to change the setting on a deployment is a separate
decision; nothing was changed.
