# RETURN-SEEN-WAIT-FIX-2-REVIEW: findings

Reviewed 2026-12-22 by a session that wrote none of the work (`by:` of RETURN-SEEN-WAIT pxBqi9eC, its review J9EsndNw,
its fix cb9a7F26, the fix's review not this session, the second fix 6o3c2b9R; this one DjYeXdYW): PR 663,
`claude/return-seen-wait` at `d9a2d3697`, against §RETURN-SEEN-WAIT-FIX-2, §RETURN-SEEN-WAIT-FIX-2-REVIEW and §Reviews
of `docs/queue-measure-2026-12-22.md`.

## Verdict

**Ready to merge: `claude/return-seen-wait`, `d9a2d3697`** (not merged; into `claude/release-v0`, whose tip `524e57ed0`
is the branch's base, so no conflict). No blocker. Two minors and two nits below; none needs a fix row (§5 says why).

## 1 · m4 closed, nothing else in the page changed (checked)

`39f4b0a3c` changes §8's sentence only, marked *corrected 2026-12-22* with what it said, and appends §11. On §6's rows
(`rows/fix.jsonl`) RETURN's kept waits end ... 568, 578, **601** (N), 1 016: the correction's 601 and 578 are right.
`d9a2d3697` then appends §12, adds one marked clause to §7's "what would decide it" and one to §10 ("*Superseded
2026-12-22 by §12*"), and moves `design.md`'s paragraph and `docs/lines/client.md`'s line with the verdict. Nothing
else in the page, and nothing under `client/`, `server/` or `lab/return-seen-wait/run.mjs` changed since `941e0aac1`.
No revert was made (F proposed), so `client/` differs from `claude/release-v0` by `278ec340b` only
(`downloader.js`, `downloader.test.mjs`).

## 2 · §11 before the first counted visit (checked)

Push times from GitHub's activity log for the branch, against the rows' `t` (written before each visit starts):

| commit | pushed (UTC) | what |
| --- | --- | --- |
| `39f4b0a3c` | 21:49:45 | m4, §11, `ranks.py`, README's command |
| smoke, round 0 | 21:59:40 to 22:00:36 | 6 visits, `rows/ranks-smoke.jsonl` |
| `d87c6ca7d` | 22:00:50 | the smoke |
| first counted visit | 22:00:55.7 | `rows/ranks.jsonl`, round 1 |
| last counted visit | 22:33:45.8 | round 32 |
| `d9a2d3697` | 22:35:02 | rows, §12, the design's paragraph |

§11 was written by a session that ran none of §4 to §9. The void filter (`relay` p99 over 1 ms, the rig's rule since
§6, unchanged in `run.mjs`) is in `ranks.py` as pushed at `39f4b0a3c`, so counting kept visits only was fixed before
the run, though §11's prose says "F's 32 returns" (§4, m2).

## 3 · The rank test recomputed (*derived*)

* `ranks.py rows/ranks.jsonl` reproduces `rows/ranks-summary.txt` byte for byte.
* An independent recompute (pairwise U by direct counting, own permutation with another seed, and the normal
  approximation with tie correction): RETURN F faster than N + N2, P 0.642, p 0.0168 (permutation) / 0.0174 (normal);
  JUMP N + N2 faster than F, P 0.394, p 0.944 / 0.946; noise RETURN N against N2 p 0.38 / 0.62, JUMP p 0.86 / 0.14. Voids
  counted too: RETURN P 0.661, p 0.005; JUMP p 0.93. All as §12.
* Kept per arm: RETURN 29 / 27 / 28, JUMP 28 / 30 / 29 (N / N2 / F); 21 void, the `void` flag matching the relay's
  `VOID` in every row; no error, no blackout. Medians and ranges as §12. §12's "1 of 264" for §6 and §9 holds (120 + 144).
* Every round's three units per cell ran in `lab/order.mjs`'s order (64 round-cell groups, 0 mismatches).
* JUMP's 900 ms line (read after the run, labelled): N 15 of 28, N2 12 of 30, F 10 of 29 over it, as §12.
* The change's test: `node --test client/transport/downloader.test.mjs` passes on the tip and fails with `waitsForWant`
  taken out of `pump()` (mutant redone). Client unit tests 45 of 45 pass; comment budget ok; `check_links.py` shows the
  three misses already on `claude/release-v0` and no new one. `scripts/gate.sh --quick` stops at its prerequisites
  here (the WASM client is not built in this container; no tool installed): `gate.log`.

## 4 · Findings

* **m1** (minor) — §12: JUMP's two modes "not diagnosed here, and not this change's". They are diagnosed:
  `docs/client/evidence/far-jump-two-modes.md` (JUMP-SLOW-MODE, PR 661, reviewed ready to merge): the link's queue
  overflowing under the server's `bbr` from the session's first second. The page should point there (its own brief:
  "a shared cause is named once"). The same split runs through this run's RETURN, read from the rows' `udp` overflow
  count (*derived, post hoc*, not a verdict):

  | cell | N (overflowed / clean) | N2 | F |
  | --- | --- | --- | --- |
  | RETURN, visits | 18 / 11 | 20 / 7 | 13 / 15 |
  | RETURN, median ms | 539.5 / 686 | 566.5 / 669 | 527 / 530 |
  | JUMP, visits | 21 / 7 | 15 / 15 | 13 / 16 |
  | JUMP, median ms | 1 006 / 564 | 1 119 / 557 | 1 117 / 554.5 |

  On RETURN a flooded session is *faster* for today's tree, and F's arm drew fewer of them (13 of 28 against 38 of 56,
  hypergeometric one-sided p 0.049; JUMP 13 of 29 against 36 of 58, p 0.097): chance, or the change shifting the fill's
  first second; not tested. Either way the imbalance works against F on RETURN, and within each stratum the verdict
  holds or strengthens: RETURN clean P(F faster) 0.79, p 0.002 (15 against 18), flooded 0.57, p 0.22 (13 against 38);
  JUMP shows no rise in either (control faster P 0.47 and 0.46, p 0.62 and 0.69). So the verdict does not rest on it,
  and the gain may be larger on a link that does not flood (*theory* from these strata).
* **m2** (minor) — §11's rule says "F's 32 returns ... N's and N2's 64"; the run had 28 against 56 after voids. `ranks.py`,
  pushed with §11, already excluded voids, and §12 says so; the bar was met at the smaller n. Nothing to change.
* **n1** (nit) — PR 663's body still ends in a "Generated by" footer (`CLAUDE.md` §Agents); the second fix row reports
  that the API path re-appends it. The owner can delete it in the web view.
* **n2** (nit, ledger only) — the second fix row's plain-prose "about 80 ms" is F's median against N's alone (610);
  against N and N2 pooled it is 75.5 ms (604 → 528.5), and the shift's Hodges-Lehmann estimate is 57 ms (*derived*).
  The page quotes no ms for the effect, so nothing on the branch is affected.
* **n3** (nit, procedure) — the 192 counted rows were pushed once, 80 s after the 33-minute run ended, not as they
  landed (No work lost). Nothing was lost.

## 5 · Why no fix row

m1 is a pointer and a post-hoc stratum; the cause it names already has its row, page and owner decision
(JUMP-SLOW-MODE: whether to switch the server's default congestion control), so the file's rule ("a problem found gets
its action the same day") is met there. The pointer is one sentence the gathering PR or the owner can add on merge;
it changes no verdict. m2, n1 to n3 change nothing on the branch.
