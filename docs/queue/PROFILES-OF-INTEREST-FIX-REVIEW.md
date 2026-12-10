state: done
started: 2026-12-10 22:33 UTC
heartbeat: 2026-12-10 22:49 UTC
by: W8QJdeWW
outputs: findings here; claude/profiles-of-interest-fix-review 11831f79a (from claude/profiles-of-interest 29d5356dd: a temporary workflow and probe at 8662d00ff and 700047d11, runs 48663904312 and 48665763957, removed again: no change left); claude/profiles-of-interest 91a910c7a (docs/lines/transport.md, one line); docs/queue/PROFILES-OF-INTEREST-FIX-REVIEW/ (both runs' logs, the probe, the workflow); no PR, nothing merged, nothing run against the host
## Resume
2026-12-10 22:49 UTC: done. Nothing to resume.

## Findings (by a session that wrote neither row: the fix 1f7207099..29d5356dd read against `docs/queue/PROFILES-OF-INTEREST-REVIEW.md`)

**B1 closed.** `far-40` is `delay 100ms rate 40mbit limit 1000`, `deep-18` `delay 23ms rate 18mbit limit 1235` (40e6 x 0.3 / 12 000 = 1 000; 18e6 x 0.823 / 12 000 = 1 234.5, *derived*, reproduced). §10's round trip corrected in place, old text kept (+100 ms, 214-261 ms; x1.6-1.9 reproduced). The mechanism checked by intervention, not only by the source (run 48663904312, three rounds, equal to the decimal):
* *A, the delay line is counted*: limit 50, 3 000 datagrams paced at 10 Mbit/s (below the rate, so no backlog): with `delay 100ms` 1 380 of 3 000 come back, without it 3 000 of 3 000 (*measured*; theory: ~104 held in the delay, so about half kept).
* *B, a standing queue* (20 000 at 46 Mbit/s, the late fifth's median round trip): `clean-40` 667 **164.7 ms**; old `far-40` 667 **164.7 ms**, the delay wholly hidden under load, as B1 said; new `far-40` 1 000 **247.4 ms**; `deep-18` 1 200 660.3, 1 235 679.6 (*measured*).

**M1 closed.** `burst1-40`'s time scale said in §10 (0.39 s in the source, ~1.2 ms here, *derived*, reproduced: 3.9 x 1 500 B x 8 / 40 Mbit/s = 1.17 ms); the plain words' "as radios tend to" corrected with a dated line.

**m1 closed.** `deep-18` has a burst check; its limit-12 mutant is killed with the argument checks off (900 sent, 12 back).

**The new checks on their mutants** (run 48663904312, GitHub-hosted, AWS us-east-1, kernel 7.0.0-1018-aws, iproute2-6.1.0): 12 runs, 6 mutants with and without the argument checks; all 6 killed with them; with the behaviour checks alone 4 of 6 killed (`far-40` 667: 667 back; 850: 850; `deep-18` 800: 800; 12: 12). Survivors: `deep-18` at the old 1 200 (said by the fix) and `far-40` at 899 (899 of 900 passes the >= 890 bound): the burst check bounds the limit from below at ~890 and the argument check alone pins 1 000 (n2). The test as pushed: PASS. The echo server's receive buffer is the only other change in `lab/` (the mutant meant to remove it did not apply: not tested whether it is needed).

**m2 (minor, scope): "the comparison changes one thing" holds for a standing queue of 1 500 B packets only.** netem puts the delay before the rate in one counted queue, so one limit cannot copy a 100 ms path with a 200 ms buffer in both regimes:
* *A burst from idle* (1 500 datagrams at once, run 48663904312 and 48665763957): `clean-40` keeps 684-688 (max 166 ms), `far-40` 1 000 keeps **1 000** (max 345 ms = 100 + 1 000 x 0.2456 ms, *measured* against *derived*). A real buffer behind 100 ms of propagation keeps about `clean-40`'s (*theory*: propagation takes no buffer slot). So from idle the new limit lets through ~46 % more of an unpaced flight than `clean-40`; the old 667 matched there. This matters only to an unpaced flight after a silence, the decision `far-40` names; a paced sender below 40 Mbit/s holds at most rate x delay in the delay line and is not dropped either way (*theory*).
* *The packet size*: the limit is in packets, worked at 12 000 bit. At these 1 228 B packets the standing queue beyond the delay is 247.4 - 100 = ~147 ms against `clean-40`'s 164.7 (*measured*), equal only at 1 500 B.
* A split form (the delay alone in netem, the rate and queue as its child, a netem or a `tbf` of 1 MB) was tried (run 48665763957, AWS us-west-2): it did not drop at all (1 500 of 1 500; 20 000 of 20 000, the late round trip 816 ms). Why not investigated; no fix proposed from it.
Asked: one sentence in §10 saying which regime `far-40`'s limit copies, read by H2-ARM-RUN before it compares `far-40` with `clean-40`. Not a blocker: the fix did what B1 asked, and the regime is a property of netem the review did not name.

**n2 (nit)**: the burst check's bound (>= 890 of 900) cannot tell 899 from 1 000; the argument check covers it.

**Nothing else changed**: `git diff 1f7207099 29d5356dd` touches `lab/host/egress-profile` (two limits, one comment), its test (the burst check, the receive buffer), `docs/design/lab-host.md` §10 and `docs/lines/transport.md` only. Commits by dary-dc, no trailer. Comment budget passes on the branch after this review's line.

## Result
1. **B1, M1 and m1 closed**, each reproduced; no blocker; no fix row.
2. B1's mechanism checked by intervention: the delay line counted (1 380 against 3 000 kept with and without the delay at limit 50); under a standing queue the old `far-40` hid its delay (164.7 ms, as `clean-40`), the new one shows it (247.4 ms).
3. The new checks: all 6 mutants killed with the argument checks, 4 of 6 by the behaviour checks alone (survivors `deep-18` 1 200, said by the fix, and `far-40` 899).
4. **m2**: the equal queue holds for a standing queue of 1 500 B packets; a burst from idle passes 1 000 of 1 500 through `far-40` against 684 through `clean-40`, and at 1 228 B the standing queue beyond the delay is ~147 against 165 ms. One sentence in §10 asked; H2-ARM-RUN to read it before comparing the two.
5. **Fixtures and limits**: a veth pair in two namespaces on two GitHub-hosted runners (ubuntu-24.04, AWS us-east-1 and us-west-2, kernel 7.0.0-1018-aws, iproute2-6.1.0, 4 vCPU), never the host; UDP datagrams of 1 200 B from a Python sender paced in groups of 10, not a transfer, a controller or the product's packets; three rounds (run 1) and two (run 2), equal within 1 ms.
6. **Next**: the coordinator installs the helper from `claude/profiles-of-interest` (29d5356dd's code; 91a910c7a adds one doc line); H2-ARM-RUN's need on this row is met.

**For the owner, in plain words**: the fix is right. The "far away" setting now really adds a tenth of a second, and a test proves the tool counts packets still waiting out their delay: with the delay on, a tiny queue lost half of a slow stream; with it off, nothing. Under a steady overload the old setting hid its delay entirely (the same 165 ms as the plain one); the new one shows it (247 ms). One caveat to keep in mind, not a fault of the fix: the tool can only be right for one kind of traffic at a time. It matches a real far-away link when the queue is standing full, but a sudden burst from a quiet start gets through it more easily than a real link would let it (1 000 of 1 500 packets against 684). The row that compares "far away" with "plain" should say which kind of traffic it sent. Nothing needs your decision.
