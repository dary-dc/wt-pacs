state: done
started: 2026-12-12 07:52 UTC
heartbeat: 2026-12-12 07:53 UTC
by: F4T45Q7k
outputs: findings here; docs/queue/TCP-IDLE-ADOPT-REVIEW/ (rederive.py and rederived.txt, the review's own reader; absolute.py and absolute.txt, a post-hoc reading; margin.py and margin.txt, m1). No fix row (no blocker). Not merged: the reason is in item 6.
## Resume
2026-12-12 07:53 UTC: done. Nothing to resume.
2026-12-12 07:52 UTC: claimed.
## Findings

Read blind against `claude/tcp-idle-adopt` `0e4f11868` (PR 522, draft, base `claude/release-v0`), `claude/tcp-idle-adopt-tools`
`94be4a33c`, `lab-host/results` (jobs `20261212-0510-idla-deploy`, `-0511-idla-clean`, `-0601-idla-clean2`, `-0650-idla-loss1`,
`-0734-idla-back`) and `docs/queue/TCP-IDLE-ADOPT/`.

1. **The rule came before the first row.** `524907d9a` holds §2 (rule, prediction, adoption rule). The image workflow ran on that
   SHA at 2026-12-12T04:21:29Z (run 48930271885), so it was on origin by then. The first row's job was pushed at 05:11:30Z
   (`lab-host/results` `27cb9f689`, `d4e86ed2b`), and its net-check run was created at 05:14:21Z. §1-2 at `0e4f11868` differ from
   `524907d9a` in one line: the tools' path is now written with its branch and commit. Nothing in the rule moved.
2. **The rows are faithful.** Each of the three `*-switch.log` copies is byte-identical to the job's own `files/switch.log` on
   `lab-host/results`. The loss rows hold 36 checks, 23 of them void, as stated.
3. **The setting was read back in every namespace of the deployed stack.** The deploy ran `server` and `web` only (its
   `out.txt`; `exact` is in the `pair` profile and was not running). `idle_deploys.py` `read_back()` reads
   `/proc/sys/net/ipv4/tcp_slow_start_after_idle` from a throwaway container joined to each one's network
   (`--network container:wt-pacs-<s>-1`), plus the host's value. That happens at every block's start and end. All 9 + 9 + 4
   blocks read back their setting, with the host at 1 throughout. So H2's sender (host network) was never switched, as the
   rule says.
4. **The verdicts re-derived** (`rederive.py`, my own reader written from §2's text: it keeps a round only if all four arms fall
   inside [block start + 5 s, block end read-back − 5 s], bootstraps with numpy, and does not drop round 0). Kept rounds:
   10/14 and 10/13 (theirs 11/14 and 10/14). The points and intervals match within resampling. The decisions match:
   run 1 WS C2a5 −68.1 % [−77.1, −58.7] is *lower*, but the H2 control's −1.7 % [−52.0, +14.2] against m 46.3 % is not decided,
   so the run is void. Run 2 WS C2a5 −71.2 % [−78.8, −61.5] against m 76.0 % is not decided, and the control is no change. The
   loss run keeps 1/1 rounds, which cannot be read. **By the adoption rule the line comes out. The row applied its rule
   correctly.**
5. **No blocker.**
   * **M1 (the reading, not the verdict).** The rule's floor comes from W's own variation, not from any noise in WS. On
     absolute C2a5 times over adopt_read.py's own kept rounds (`absolute.txt`, *derived*, **post hoc, not the rule**):
     * WS: −61.8 % [−65.0, −52.4] in run 1 and −61.5 % [−62.3, −58.4] in run 2 (medians 448 against 1174 ms, and 493
       against 1281 ms).
     * The unswitched H2 control: −0.4 % [−2.2, +4.1] and −0.1 % [−3.6, +2.2].
     * W itself: +0.2 % [−9.7, +104.9] and +63.6 % [−2.4, +104.7]. Its idle ask sits at about 180-200 ms and jumps to about
       500 ms in some rounds.

     Dividing by W carries W's jumps into every X ÷ W and into the WW ÷ W floor. That is how run 1's control came out "not
     decided" and run 2's WS came out "not decided". This cannot adopt the setting: it was not the pre-registered reading. It
     does mean "not decided" is about how the reading was built, not about a weak effect. The doc's §3 bullet ("the placebo
     … moved by up to 77 %") is true of the ratio, but it leaves out that the H2 control held flat in absolute time. Worth one
     dated sentence there, labelled post hoc. Worth a row too: a confirming run whose rule, written first, reads absolute
     time against the H2 control, or against WW ÷ W with W's outlier rounds named.
   * **m1.** `adopt_read.py` ends a block at the next block's start mark, not at the block's own end read-back. That window
     includes the containers being recreated at the next value. Two rounds in clean2 (2 and 7) end 0.03 s and 0.39 s after
     their block's read-back stamp (`margin.txt`). The read-back stamp is taken before its two `docker run`s, so both rounds
     very likely ended before the recreate began (*derived*). Dropping them leaves every decision unchanged (item 4).
     "Rounds kept inside one block with 5 s to spare" should be measured to the read-back.
   * **m2.** §3 says "The fill (C2r) did not move past its 5 % floor in either run". The floors were 3.7 % and 4.8 %. In run 2,
     WS C2r was E +7.8 % [+0.8, +40.4]: a point estimate past its floor, not decided. Better: "no C2r reading was decided
     either way".
   * **n1.** The loss cell ran one job of the two §2 names. The reason not to run the second is *derived* and stated. Fine.
6. **Merge: not done.** The brief allows the merge "only with no cost in any cell". The loss cell was never read, so no cost
   cannot be shown there. And the branch's product change has been reverted: its net diff against `claude/release-v0` is three
   docs files (`docs/transport/evidence/tcp-restart-after-idle.md`, `docs/transport/design.md`, `docs/lines/transport.md`). The
   evidence stays on PR 522 (draft). The gate was not re-run, since nothing was merged.

**Fixtures and limits** (the row's, re-read): the fill is `dbts_b1` frames 0-15 (34 277 351 B) and the asks are frame 40
(2 123 432 B). Each run used one GitHub-hosted runner (4 vCPU, software GL): Azure centralus, westus3, eastus2. The host has
2 vCPU and about 53 Mbit/s each way, which binds the fill. That is two clean runs in one morning. Never a phone, a radio, or a
path that changes during the silence. My reader and the post-hoc reading use the same rows and add no measurement.

**For the owner, in plain words**: The row did what its rule said. The rule asked whether the WebSocket's time after 5 s of quiet,
divided by WebTransport's (W's) time in the same round, dropped by more than WebTransport's own round-to-round wobble. It
did not. But the wobble is in W's own times: its idle ask sometimes takes about 500 ms instead of about 190. Dividing by it
spreads that noise everywhere. Read in plain milliseconds instead, after a looser look that was not the rule, the
WebSocket's 5-second-idle ask fell from about 1.2 s to about 0.45-0.5 s, a 62 % drop, in both runs. Meanwhile the HTTP/2
control, which the switch never touched, stayed within 4 %. So the effect is very likely real on this clean path. What is
still unmeasured is the risk: a burst into a link that got worse during the silence. The setting stays out of the release
until you decide, or until a rerun whose rule is written for plain times confirms it.
