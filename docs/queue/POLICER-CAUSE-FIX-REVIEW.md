state: done
started: 2026-12-12 14:53 UTC
heartbeat: 2026-12-12 14:54 UTC
by: i5v2ktWo
outputs: this file (on claude/work-ledger). No fix row: no blocker. No PR (none asked).
## Resume
2026-12-12 14:54 UTC: **done.** Nothing to resume. Read: claude/policer-cause f7097bac4..5201fcfd1, claude/policer-cause-doc 942938e89..92df41c07,
claude/work-ledger 6f0217d8a..7ba577457 (POLICER-CAUSE.md, POLICER-CAUSE-FIX.md), against docs/queue/POLICER-CAUSE-REVIEW.md.
2026-12-12 14:53 UTC: claimed.
## Result
**Done: B1, m1, m2 closed; C7's quotes verbatim; nothing else changed. No blocker; two minors and a nit, no fix row.**
1. **B1 closed.** C7 is amendment 2 of `lab/policer-cause/rule.md`, appended (diff f7097bac4..5201fcfd1: 42 lines added, 0 removed;
   rows and every earlier line untouched). Its reading and intervention name a lever that exists:
   `--segmentation-offload` in `server/src/transport/lab_levers.rs` (`#[arg(long, default_value_t = true, action = clap::ArgAction::Set)]`),
   the default `segmentation_offload: true` in `tuning.rs`. The section (`h3-fetch.md` §The policer's cause on the lab relay), its limits
   line, fixtures line, proposed host check and plain words, `docs/lines/transport.md` and POLICER-CAUSE's Result all corrected in place,
   each marked *Corrected 2026-12-12*.
2. **C7's quotes against the source**, fetched here (Linux tag v6.18 `net/sched/` from the GitHub mirror; nginx tag release-1.29.8),
   whitespace joined: `tbf_enqueue`'s block, `fifo_create_dflt(sch, &bfifo_qdisc_ops, qopt->limit,`, `bfifo_enqueue`'s test, `sch_netem.c`'s
   corrupt-then-segment test, and both `ngx_quic_allow_segmentation` lines: **all seven found verbatim**. The paraphrases hold: nginx
   batches only when more than three packets of queued frames fit under the window before `in_flight + bytes` reaches it, else
   `ngx_quic_create_datagrams`; `max_size` comes from the burst (`sch_tbf.c` `tbf_change`), so 24 x 1 452 B (34 848 B) is above it and
   segmented, 24 x 1 200 B is not.
3. **Numbers against their sources**: 0/480, 0/60, 40/40, 480/480, 2 of 24 at 1 452 B, 540 lost as 40 drops: as in
   `POLICER-CAUSE-REVIEW/tbf-gso-1212.txt`; 4.9 datagrams a `sendmsg`, policed 0.58 and 0.20, `SH10` overflow 0.22 and 0.24: as in
   `rederived.txt`. `quic_gso on` in `lab/host/h3.py` at 12c6a0093; both `docs/rig-limits.md` phrases present. Labels: theory on the host,
   measured on the veth only, throughout.
4. **m1 closed** in the section, its plain words, POLICER-CAUSE's item 4 and the line doc; **m2 closed** in the new section beside its
   reference to §The extension's 41 %, that text left as written.
5. **Nothing else changed**: the fix's commits touch only rule.md, transport.md, h3-fetch.md, POLICER-CAUSE.md, its own status file and
   DONE.log; author and committer dary-dc, no trailer. `check_links.py` 0 unresolved and no personal path on both branches (run here).

**n1 (minor)**: amendment 2's heading is dated "2026-12-12 15:05 UTC" but was committed at 14:50:34 (2f7c0bde3). In a rule whose order
against its rows is audited by time, the date should be the commit's. **n2 (minor)**: m1 is left open in one place: POLICER-CAUSE.md's
plain words still read "(the older method about a fifth)" as BBR's foil, uncorrected beside the corrected item 4. **nit**: transport.md and
h3-fetch.md cite amendment 2 at 672a1aa48; the tip 5201fcfd1 differs only by a commit pointer added. None changes a claim.

Fixtures and limits: a reading review; no measurement run; the veth figures are the review's, not re-run; RFC 9002 and quinn not
re-read (outside the fix); nothing on the lab host.

*For the owner, in plain words*: the correction is sound. The write-ups now say that the host's limiter most likely throws away our
server's packet bundles whole, which the laboratory copy could never show, and every quotation of the Linux and nginx code behind
that claim matches the real source. It is still a theory for the host; the next host test (bundling off against on) would settle it.
Two small slips remain (one wrong timestamp, one leftover sentence), neither changing a conclusion. Nothing to decide now.
