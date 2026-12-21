state: started
started: 2026-12-21 18:30 UTC
heartbeat: 2026-12-21 18:32 UTC
by: 2HLhvgx5
outputs: (none yet)

## Walk: each finding, then CLAUDE.md §Measurement

Against `docs/queue/SPLIT-RUN-PROTOCOL-REVIEW/findings.md`, on `claude/network-change-theory` at `363ae8df5` (§7; §6 untouched:
`git diff 9bded668d 363ae8df5 -- docs/transport/evidence/network-change.md` changes only lines from §7 down).

* **B1** closed: page and transport file served from the lab host's own HTTPS origin (Fixtures, the driver's `--base`); C9 forces a
  re-dial with both radios off and USB up, a `fetch` that succeeds stops 2; C3 checks the page loads and dials from that origin;
  else 2 does not run and the three-arm form (O, R, C; 12 rounds, Williams for three) runs. Viewer arm decided now: not an arm.
* **B2** closed: `o_r` drawn uniform in [0, 937) ms with `random.Random(20261221).randrange(937)`, 12 values written into §7
  (48 694 72 698 457 574 68 239 241 134 767 55), the same for every arm of a round, both switches shifted; `a` recorded.
* **B3** closed: `t_change` = first `change` whose `type` differs from the row before; `t_change+` its first to a type not `none`
  (1's refutation scored on it, reason written, the other beside); other `change` rows, their dials and failed dials counted;
  3 read on the session `C` dialled at the type-changing `change`, placed against `t_default`; the re-check reads for firing
  early (before `t_default`, or on a non-type `change`) and reports such a loss as implementation.
* **M1** closed: one noise rule for every threshold (SE of a median 1.25·sd/√n, paired per round; within 2 SE: "not decided at
  this n"); counts exempt. 2 carries the paired difference and `T` beside the medians.
* **M2** closed: Williams order for five arms over 10 rounds, listed (each ordered pair twice, each position twice, checked by
  script); settle 30 s from tab closed.
* **m1** `F` moved from 1 to 2; 2 reports A−O (§6's contrast) and A−F (the decision's). **m2** §7 names PR 590's page (`pace=`,
  `askedAt`) and its driver; the driver owes a ready-based switch time and a per-round offset. **m3** time base: the page's
  ready, why, and comparisons with §5 labelled across time bases. **m4** a void is rerun in the next round before its arm's slot
  with its own `o_r`; a last-round void scored apart. **m5** `D = t_closed − t_default`, so `S + D = t_closed − t_end`.
  **m6** an advocate per option (`R`, `C`, `F`) from a session that wrote neither PR 583 nor 590, before any round; the run waits.
* **n1** `t_end` read twice (`t_ip`, `t_cmd`); `S ≥ 1.2 s` held or refuted only when both agree. **n2** window: 5 s after the
  OS line (C2 and the void).

CLAUDE.md §Measurement: interleave — Williams order, paired offsets; mutate tests — no test (documents only); page-cache
eviction — not used; latency or throughput — waits only; where the host saturates — kept (53 Mbit/s, 45 Mbit/s fill guard);
candidates — m6's advocates, the early/late/no-fire re-check. Gate not run (documents only); `scripts/check_links.py` and
`check_personal_paths.sh` run: no new unresolved path.

## Resume

2026-12-21 18:32 UTC: 18:45 claimed; on claude/network-change-theory at 9bded668d, editing §7 of docs/transport/evidence/network-change.md for B1-B3, M1-M2, m1-m6, n1-n2; offsets seed 20261221 (random.Random, randrange(937)); next: commit, push, walk in status file
2026-12-21 18:30 UTC: claimed. Next: the brief.

## Result
