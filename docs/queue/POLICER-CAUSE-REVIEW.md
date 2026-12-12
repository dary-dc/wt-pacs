state: done
started: 2026-12-12 14:42 UTC
heartbeat: 2026-12-12 14:47 UTC
by: qNMTci9c
outputs: this file and docs/queue/POLICER-CAUSE-REVIEW/ (on claude/work-ledger); fix rows POLICER-CAUSE-FIX and its review appended to docs/queue-2026-12-09.md
## Resume
2026-12-12 14:47 UTC: **done.** Nothing to resume. Read: claude/policer-cause f7097bac4, claude/policer-cause-doc 942938e89, H2-ARM-EXT's profile
(lab/host/egress-profile on claude/h2-arm-build 12c6a0093). One blocker (B1), two minors; POLICER-CAUSE-FIX appended.
2026-12-12 14:42 UTC: claimed.
## Result
**Done: one blocker. The relay's policer is not `policer-10`: the host's tbf drops every GSO send of three or more datagrams,
whatever its bucket holds, and quinn sends that way by default. The row's measurements re-derive exactly; its "not reproduced"
stands; its candidate list and its proposed next step miss what is now the leading candidate.**

1. **Sources against quotes**: every quote in `lab/policer-cause/rule.md` found verbatim (line breaks joined) in quinn-proto 0.11.19
   (crates.io), nginx 1.29.8 (nginx.org tarball) and tc-tbf(8) (man7.org); "no pacer in this tree" holds (no pacing in
   `src/event/quic`). RFC 9002 not re-fetched.
2. **The rule before the rows**: rule `7ca57b7fd` 14:13:07, amendment 1 `2fbddcc81` 14:17:04, first row 14:17:24.120Z, last
   14:18:16; `f7097bac4` touched rule.md after the rows with commit hashes only (diff read). Holds.
3. **Rows re-derived** with a script of my own (`POLICER-CAUSE-REVIEW/rederive.py`, `rederived.txt`): 28 rows, 7 a pair, medians
   AB 1 580 / 1 018 ms (x1.55), R 1 533 / 1 370 ms (x1.12), not reproduced for either; policed shares 0.58 and 0.20: all equal.
4. **Each candidate from its own pair of arms**: none ran (the rule stops at step 1); the section claims no candidate decided and
   says its readings refute nothing for the host. Holds.
5. **The packet log against the claim**: the drop logs' policed counts agree with the tally; 0 black holes, persistent events,
   blocked frames, ACK gaps over 1 s, as written. Holds.

**B1 (blocker): the relay's policer against H2-ARM-EXT's profile.** `policer-10` is `tbf rate 10mbit burst 32kb limit 3kb`.
The rule reads `limit 3kb` as "about two 1.2 kB packets of queue" and models it by dropping; but in Linux tbf the limit is a byte
cap on its child bfifo tested against each skb's whole length, and a UDP GSO send is one skb until the device (sources quoted in
`POLICER-CAUSE-REVIEW/tbf-gso-1212.txt`). **Measured** here (kernel 6.18, veth, that tbf as root, the bucket full before every
send, 20 trials an arm): a 24-datagram GSO send of 1 200 B passed 0 of 480 datagrams, a 3-datagram send 0 of 60, a 2-datagram
send 40 of 40, the same 24 datagrams sent singly 480 of 480; at 1 452 B (a send above the bucket, segmented by tbf) 2 of each 24
passed. The release sends GSO by default (`server/src/transport/tuning.rs` `segmentation_offload: true`; 24 segments a send,
`docs/lines/transport.md`), and POLICER-CAUSE's own path stats show 4.9 datagrams per `sendmsg` for both arms under `POL10`.
So on the host most of what quinn sends is dropped by a mechanism the userspace relay cannot have (it forwards datagram by
datagram, `docs/rig-limits.md` "Nothing about GSO/GRO ... taken through the relay is admissible"). **Theory, not measured on the
host**: this is the leading candidate for the collapse; nginx 1.29.8 ran `quic_gso on` but batches only when every queued frame
fits its window ("if (qc->congestion.in_flight + bytes >= qc->congestion.window) { return 0; }", `ngx_quic_allow_segmentation`),
so behind a policer it falls back to single datagrams, which the tbf passes; Linux TCP's TSO sizing is outside this review.
Not covered by C1-C6, not separable by the proposed host confirmation. The section's limits line ("tbf's 3 kB queue (the relay
drops instead)") and the plain words ("the host adds something the copy leaves out") stand but name the wrong gap. The lever to
separate it exists: `--segmentation-offload false` in a `lab-levers` build (`server/src/transport/lab_levers.rs`).

**m1**: "BBR lost 58 % to the bucket, Cubic 20 %" and the plain words' "about a fifth" read as the policer's cost; under `SH10`
the shaper's queue took Cubic's 24 % and BBR's 22 % (`rederived.txt`): Cubic loses as much to a plain queue. Say both.
**m2**: the 41 % H2-ARM-EXT quotes from tc's counters mixes units: tc counts sent packets by segment and drops by skb (measured:
540 datagrams lost counted as 40 drops), so under GSO the host's datagram loss was likely far above 41 % (theory). Note it beside
the quote in the new section; H2-ARM-EXT's own text is not this row's to change.

Fixtures and limits: this container (4 CPUs), kernel 6.18 without netem (tbf as root, not netem's child: theory that netem passes a
GSO skb whole when it does not corrupt, `sch_netem.c` quoted), veth not the host's ens5, Python senders not quinn, 20 trials an
arm; POLICER-CAUSE's rows as pushed; nothing on the lab host.

*For the owner, in plain words*: the copy of the lab host's 10 Mbit/s limiter in our laboratory was missing one thing, and it may
be the whole story. Our server hands the network card up to two dozen packets at a time as one bundle; the host's limiter checks
each bundle against a tiny 3 kB holding area and throws away any bundle bigger than about two packets, even when it has plenty of
allowance. I checked this on a small test network: bundles of three or more never arrived, the same packets sent one by one all
arrived. nginx's HTTP/3 stops bundling once it is held back, so it gets through. This is not yet shown on the host; the fix row
corrects the write-up and makes the next host test switch bundling off and on, which would settle it.
