# TCP-CONTROLLERS-REVIEW: findings, 2026-12-23

Blind review (queue-measure-2026-12-22.md §Reviews) of `claude/tcp-controllers` at `21063ded1` (draft PR 723 into
`claude/fast-link-run`): `docs/transport/evidence/tcp-controllers.md`, the rig's changes, `lab/tcp-controllers/`.

## Checked, and held

* **Page before the counted run.** The page with §1–§9 at `ad45c52f5` (04:51 UTC); the pilot run 51253934236 at `0a1d13e03`
  (05:12); the timeouts amended at `13306dc75`; counted run 51258674562 at `1b10625d1` (05:42, `push`, success). Diff of the page
  `ad45c52f5..13306dc75`: only §7's timeouts and the mutant note; §1–§6 unchanged up to the results. Smoke (run 51250416845 at
  `13c22bab5`, 04:49) ran before the page; it is not counted and its rows say so.
* **The rows are what the page says.** 1 440 rows; 144 cells (6 forms × 2 runs × 6 arms × 2 kinds) of 10 rounds each; every
  row names page `13306dc75`, `pilot: false`; none VOID, crash or TIMEOUT; every frame exact. Check 1's read-back per row:
  `tcpCongestion` `["cubic"]` on all 240 WS-cubic rows, `["bbr"]` on all 240 WS rows. Busiest core over a visit at most 0.57;
  two visits with one second at a full core (`c40-police` WT-cubic, `r1-60-50` WT′), as §10 says.
* **Recomputed** (measured; `recompute.py` and `redial.py` here, my own, not `summary.py`): every median of F, G, J, B,
  resent and CPU in §10's tables, and every per-run paired median ratio, match to the printed digit. `summary.py` rerun on the
  committed rows reproduces `summary.md` and all 60 `summary/*.aa.json` byte for byte. The re-dial count (17 of 40 WS-cubic
  visits at `b1-40`, ratio 0.06–0.92, none elsewhere) and the 47.5 s against 37.3 s medians: match.
* **Tests rerun and mutated.** `checks.test.mjs` 28/28; with check 1's controller fixed to `bbr` the new test fails (27/28).
  `summary_test.py` 3/3; it fails with the re-dial threshold cut to 0 and with the A/A scaling dropped.
* **Nothing outside the brief** past the sent-bytes merge the row names: the rig (`checks.mjs`, `run.mjs`, `plan.py`), its
  workflow (push to its own branch only, `contents: read`, actions pinned, no secret), `lab/tcp-controllers/`, the page,
  design.md's T6 line, the line doc. Scratch merge onto `claude/fast-link-run`: no conflict, line docs within 12 288 B,
  comment budget ok, `check_links.py` 3 unresolved, the same 3 as on the base.
* **Arms at their best:** each controller read back per socket or banner; no arm saturated the runner. WS-cubic's re-dials at
  `b1-40` are the product's own downloader (it is the product's arm as shipped), stated and given a fix row.

## Blocker

**B1. The transport's share of the fill is stated one-sided, against the page's own table.** §10's outcome: "WS fills 1–7 %
behind WT under the same family, on the clean forms too"; §11 for the owner: "WebTransport finished 1–7 % ahead of the
WebSocket under the same kind of controller, with or without loss … the transport by 1–7 %"; design.md T6: "the WebSocket
fills ×0.93–1.07 of WT under the same family". The rows (measured, run 1 / run 2 paired median ratios WS-cubic ÷ WT-cubic):
`c40-police` 0.93 / 0.93, verdict `better` (confirmed); `b1-40` 0.84 / 0.81, `tie` by the A/A rule. So under CUBIC the
WebSocket filled 7 % *ahead* on the policer and 16–19 % ahead (not separated from noise) on bursty loss. Under BBR the
statement holds (WS ÷ WT 1.01–1.07, `worse` on every form). The owner's question was exactly this one; the answer the owner reads
says "QUIC ahead" where the rows say "ahead under BBR, ahead or behind under CUBIC". The verdict of §1 (the controller, not
the transport) is unaffected: every crossed pair stays nearer 1 than its controller pair.

## Minors (none blocks; for the row that gathers minors)

* m1. §10 *Bytes and CPU* and P4: the bytes owed are 34 277 479 (`sent.needed`, every row), not 36.4 MB; quinn's `bbr` on the
  policer resent 41.0 MB, 120 % of owed (median of per-visit ratios 1.197), not 113 %; the kernel's `bbr` 2.4 % (0.8 MB), not 2.2 %.
  The "fifty times" stands (×50).
* m2. "WT 180–1 100 ms": WT-cubic's median at `c40` is 175 ms.
* m3. `c40-police` F, WS ÷ WT under `bbr`: 1.025 / 1.021, printed 1.02 (the refutation of P1 "by the letter" holds either way).
