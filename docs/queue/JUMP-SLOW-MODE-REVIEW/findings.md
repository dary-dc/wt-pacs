# JUMP-SLOW-MODE-REVIEW: findings

Blind review of `claude/jump-slow-mode` at `9e9b5ee4e` (PR 661, draft, into `claude/release-v0`), by a session that wrote none of it
(the row's `by:` is 4A5fo37t). Base `claude/release-v0` `524e57ed0` is an ancestor of the branch: no conflict.

## Checked

* **Page before rows** (GitHub's activity log for the branch): `103f4dd65` (page, rig, §3 and §4 protocols) created the branch
  at 2026-12-22 18:48:52 UTC; the first counted diagnosis visit is 18:54:22, the first arms visit 18:57:43. `run.mjs` and
  `stamps.patch` are unchanged from `103f4dd65` to `9e9b5ee4e`. The one amendment (§4, voids reported kept and all) was decided
  at 19:04 by the Resume, after round 21 began and before any summary, and it adds a reading without removing one.
* **The rig is the keep-ahead rig** (`claude/keep-ahead-depth` `155ce6e33`): link (20 ms each way, 20 Mbit/s, 170 packets),
  cells, relay pinning the same; only a server pair per controller added.
* **Rows are what the page says**: 24 diagnosis visits (one void, N round 6), 160 arm visits, 8 rounds 21–28, none failed,
  10 void (N 1, N2 5, C 1, B 3); each arm's rows carry its controller (`cc`); arms interleaved within each cell and round in
  `lab/order.mjs`'s order.
* **Recomputed independently** (own script, not `summary.py`): every kept median of §4.1's table, the slow shares (N 5/8, N2 3/7,
  C 0/8, B 0/8), the overflow counts of 40 (29, 27, 0 with at most 797, 10 with at most 2 108), §3.1's medians (414/911, 137/224,
  32/38), the first drop 789–853 ms after the fill's start in every slow visit and no drop in any fast one, the fills (slow
  3.71–4.10 s, fast 3.63–3.74 s). The CC1 quote is verbatim (`transport-conclusions.md` lines 217–218).
* **Strength** (derived here, Fisher one-sided): `cubic-restart` 0 of 8 slow jumps against `bbr`'s 8 of 15 kept (N and N2):
  p = 0.013; `cubic-restart` and `bbr-bound` 0 of 16: p = 0.0008.
* **Claims inside the fixtures**: the verdict, the transport design's T1 line and the plain prose keep to one series, one
  lossless relay link, one container; the default is not changed. No arm is run below its best: C and B are the server's flags
  as they ship.
* **Test mutated**: none to mutate; the row changes no product code (outcome L, and the brief's rule leaves the default to T1).
* **Checks run here**: `scripts/comment_budget.sh` ok; `scripts/check_links.py` the base's 3 unresolved, no new one;
  `check_personal_paths.sh` and `check_lab_absent.sh` ok. The gate's client and server steps were not run (the row changes
  neither).

## Blockers

None.

## Minor (none changes the verdict; each with its replacement, for whoever merges)

* **m1** §3.1: N's slow visits are 7 of 11 (rounds 2, 3, 4, 7, 8, 9, 12), not 6. Table row "slow (≥ 900 ms) | 6, 8" → "7, 8";
  "The slow mode took 6 of 11 N visits" → "7 of 11".
* **m2** §3.1 bullet 2: frames 40 and 41 end within 110 ms of 49 in the slow mode (41: +107 ms in round 6, +54 in 5, +47 in 3),
  not "within 40 ms"; the range 768 to 1 003 ms is right.
* **m3** §3.1 bullet 1: "the drops go on to the end of the visit" — every slow visit's drop log has none from about 3.3 s after
  the fill's start to the input (the idle half-second before the jump), and drops again from the input. Reword: "and it
  overflows again whenever it sends, the jump included, to 1.6 to 1.8 s after it".
* **m4** `docs/transport/design.md` T1 line: "56 of 80 `bbr` sessions overflowed the queue from their first second" — the arms'
  rows hold per-visit counts, not drop times; "from their first second" is measured on §3's 24 visits only. Reword: "56 of 80
  `bbr` sessions overflowed it by 1 000 datagrams or more (from the first second, in every such session of §3's 24)".
* **m5** §3.1 bullet 2 is labelled M; its floor (1.84 MB at 20 Mbit/s, 0.74 s, 0.78 s with a round trip) is derived.
