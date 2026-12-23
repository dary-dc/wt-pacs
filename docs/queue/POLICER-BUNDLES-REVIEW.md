state: done
started: 2026-12-23 06:58 UTC
heartbeat: 2026-12-23 07:01 UTC
by: 9VrYMWdq
outputs: findings docs/queue/POLICER-BUNDLES-REVIEW/findings.md at a7a3fcd47; POLICER-BUNDLES-FIX and its review appended; nothing merged

## Plan
Blind review of POLICER-BUNDLES (by 9SGUeWaZ) at claude/policer-bundles dbc9e6b8f (PR 718) and claude/policer-bundles-doc 627471efd (PR 719), by the measure queue's §Reviews.
1. Order: rule.md (0aae0ff12) committed before the cell and before any rows commit; the workflow run's start after that push (gh api run created_at vs commit time).
2. Rows: rows.jsonl matches what rule.md says (links, arms, rounds, seeded interleave); recompute every median and the setup check from rows and probe JSON with an independent script; compare with read.txt and h3-fetch.md's numbers.
3. Code: the harness (netns/qdisc setup vs lab/host/egress-profile's policer-10; offload flag; HTTP/2 arm) and the reader's test, its mutant redone.
4. Claims: inside the fixtures (one runner, veth, Chromium not 141, no viewer); any arm below its best (bbr's 15 s deadline; HTTP/2's config).
5. Kernel source quotes checked against Linux v6.18 sch_netem.c / sch_tbf.c.
Ends "ready to merge: branch, commit" or fix rows appended with their reviews.

## Resume

2026-12-23 06:58 UTC: claimed. Next: the brief.

## Result

**Done: one blocker, not merged.** Blind review of `claude/policer-bundles` `dbc9e6b8f` (PR 718) and `claude/policer-bundles-doc` `627471efd` (PR 719): `docs/queue/POLICER-BUNDLES-REVIEW/findings.md`.
1. Right: `rule.md` (`0aae0ff12`) pushed with the cell before the branch's first run (51265161571, 06:22:43); 128 visits a run as the page says; every median, min and max recomputed by an independent script; `read.py` reproduces both runs' `read.txt` and verdicts; two of its mutants redone and killed; the host's chain (theory) is what HOST's setup check measures.
2. **B1 (measured, from the row's own rows)**: WIRE is not a policer that judges each packet. On the veth a bundle reaches the `police` action as one skb: 562 police decisions for 1 202 datagrams in the probe; on WIRE `Wb` 8 police drops a visit against 80 datagrams lost. So WIRE drops a bundle whole when the bucket is short, and its probe (bucket full, sends ≤ 29.8 kB) cannot tell the two apart. V2's verdict and both texts' "each packet as it arrives" claim a model the cell did not run. Theory, not measured: judging datagrams loses no more, so W probably still does not collapse.
3. POLICER-PROFILE-FIX's option (1), a `clsact` egress police, has the same flaw: it now needs POLICER-BUNDLES-FIX-REVIEW done, and its brief says why.
4. Minors: m1 a surviving mutant of V1 (`held`→`either`); m2 BUNDLE `bbr` gave no picture at all, which the plain words could say.
5. Action: POLICER-BUNDLES-FIX (WIRE judging datagrams, a G32 probe and a police-hit count, pre-registered; WIRE rerun) and its review appended. No line doc edited: the review owns no branch.

*For the owner, in plain words*: the test's "real-line" speed limit was meant to judge each packet but actually judged each bundle of packets as one, so it is not quite a real line yet. Our server still beat HTTP/2 behind it, and a true per-packet limit should be kinder, but that needs measuring. A fix row reruns it properly before the lab limiter is changed.
