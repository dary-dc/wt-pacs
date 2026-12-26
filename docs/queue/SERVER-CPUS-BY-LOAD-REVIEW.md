state: done
started: 2026-12-26 13:10 UTC
heartbeat: 2026-12-26 13:13 UTC
by: FymyYxmB
outputs: docs/queue/SERVER-CPUS-BY-LOAD-REVIEW/findings.md; ready to merge: claude/server-cpus-by-load 980f66ce4 (PR 988)

## Resume

2026-12-26 13:10 UTC: claimed; reviewing PR 988 at 980f66ce4 (docs only). Next: read the page, recompute from load-by-transport.md, check quotes.
2026-12-26 13:10 UTC: claimed. Next: the brief.

## Result

done 2026-12-26: PR 988 (`claude/server-cpus-by-load` 980f66ce4) reviewed blind; no blocker; not merged.
ready to merge: claude/server-cpus-by-load, 980f66ce4
* Every source quote fetched and verbatim (kernel v6.8 sched-bwc and cgroup-v2, Docker's docs, tokio 1.53.3).
* §3's ms-a-MB ranges recomputed from load-by-transport.md §7 at a5e352555; every cell of §4's readers table and the
  cross-check recomputed: all match. The no-run reason holds (the choice turns on a host's load).
* CI green on 980f66ce4; here the gate stops at prerequisites (no WASM build); comment budget, line-doc size and links
  (3 pre-existing) pass; a scratch merge onto claude/release-v0 is clean.
* Minors m1-m7 (saturated cells unstated, router softirq in the cost, one 1.14 for 1.13, two light threads unnamed,
  0.034 not 0.06, Decided vs Open in deploy design, release.md 7 B under its limit):
  docs/queue/SERVER-CPUS-BY-LOAD-REVIEW/findings.md. For the gathering row; no fix row.
* Line doc not edited: the reviewed branch is left at the commit named for merging; release.md's "review owed" is the
  coordinator's to update at the merge.
For the owner: the page's reasoning and numbers check out. Two cores stay the default; a host where many readers load at
once raises it. The small corrections listed change none of that.
