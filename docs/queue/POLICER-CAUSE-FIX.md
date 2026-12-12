state: done
started: 2026-12-12 14:49 UTC
heartbeat: 2026-12-12 14:52 UTC
by: TjAnLGQy
outputs: claude/policer-cause 5201fcfd1 (rule amendment 2: C7; docs/lines/transport.md corrected); claude/policer-cause-doc 92df41c07 (h3-fetch.md §The policer's cause on the lab relay corrected in place); this file; docs/queue/POLICER-CAUSE.md's Result corrected in place. No PR (none asked; the fix review reads the branches).
## Resume
2026-12-12 14:52 UTC: **done.** Nothing to resume. Gate: docs only, so its repo steps ran on both branches (links 0 unresolved, no personal path, comment budget ok); the code steps not run (no code changed).
## Result
**Done: B1, m1, m2 closed. C7 added and leading; nothing run against the host.**
1. **B1**: candidate C7 as dated amendment 2 of `lab/policer-cause/rule.md` (rows untouched): tbf's `limit 3kb` is a byte cap on its child
   bfifo tested against each skb's whole length; a UDP GSO send is one skb, so every send of three or more 1 200 B datagrams is dropped
   whole. Sources re-fetched and quoted verbatim: Linux v6.18 `net/sched/sch_tbf.c` `tbf_enqueue`, `sch_fifo.c` `bfifo_enqueue`, `sch_netem.c`
   (splits GSO only when corrupting; `policer-10` sets none: theory). Measured only on the review's veth (`POLICER-CAUSE-REVIEW/tbf-gso-1212.txt`).
2. **nginx's fallback, sharpened**: nginx 1.29.8 `ngx_quic_allow_segmentation` batches only when more than three packets' worth of queued
   frames fit the window's room ("require at least ~3 full packets to batch"); its batches would be dropped the same way, but an
   ACK-clocked window rarely has that room behind a policer, so mostly single datagrams pass (**theory**; the review's "falls back" holds
   only in that sense). The netem precedent (`docs/rig-limits.md`, "netem on the sending host drops whole GSO batches") named.
3. **Corrected in place**: the section's limits paragraph, fixtures line, proposed host check (now `--segmentation-offload false` against the
   default, tc `-s` before and after each check) and plain words; `docs/lines/transport.md`; POLICER-CAUSE's Result.
4. **m1**: Cubic's 20 % to the policer equals its 24 % to `SH10`'s plain queue; said beside it. **m2**: tc counts sent by segment and
   drops by send (540 datagrams lost as 40 drops): noted beside the 41 %; H2-ARM-EXT's text unchanged.
5. **Fixtures and limits**: no new measurement; the veth figures are the review's (Linux 6.18, tbf as root, Python senders, 20 trials an
   arm); nothing about the host, quinn's own sends through tbf, a carrier's policer or a phone.

*For the owner, in plain words*: the lab copy of the host's 10 Mbit/s limiter was missing one thing, and it may explain the whole
slowdown. Our server hands the network card up to two dozen packets at once as one bundle; the host's limiter checks each bundle
against a tiny 3 kB holding area and throws away any bundle bigger than about two packets, even with allowance to spare. nginx bundles
only when it has room for more than three packets, which behind a limiter is rare, so it mostly sends one at a time and gets through.
The write-ups now say this, and the next host test, if wanted, switches our bundling off and on to settle it. Nothing to decide now.
