# TCP-CONTROLLERS-PAGE-FIX-REVIEW: findings, 2026-12-23

Blind review (queue-measure-2026-12-22.md §Reviews) of `claude/tcp-controllers` at `b7055df54` (draft PR 723 into
`claude/fast-link-run`), the fix of `TCP-CONTROLLERS-REVIEW/findings.md` B1 and m1–m3, against its parent `21063ded1`.
This session wrote none of the work.

## Scope

`git diff 21063ded1 b7055df54`: three files, 19 lines in, 17 out. `tcp-controllers.md` §10 *Bytes and CPU*, P1, P4,
*§1's outcome* and §11's second paragraph; `design.md` T6's one cell; `lines/transport.md`'s one entry. Nothing else; §1's
verdict and every other figure unchanged; no rows, scripts or code touched.

## Each figure against `lab/tcp-controllers/rows/counted/summary.md` and the rows (measured; `recheck.py` here, my own)

* **B1, closed.** F, paired median ratio, run 1 / run 2. WS : WT (BBR): 1.020/1.023, 1.025/1.021, 1.020/1.019,
  1.011/1.012, 1.020/1.019, 1.065/1.058, all `worse`; WS : WT-delivered up to 1.073. Printed "1–7 % behind on every form"
  and ×1.01–1.07: holds. WS-cubic : WT-cubic: `b1-40` 0.843/0.807 `tie`; `c40-police` 0.929/0.929 `better`; elsewhere
  1.002–1.063. Printed "7 % ahead on the policer, `better`", "a `tie` at ×0.81–0.84", "×1.00–1.06 elsewhere", §11's
  "16–19 % ahead … a tie" and "0–6 % behind", T6's "×0.81–1.06 under CUBIC", §11's "×0.81 to ×1.07": all hold.
* **m1, closed.** `sent.needed` is 34 277 479 on all 720 plain visits and 36 400 919 on all 720 jump visits (the
  first review's "every row" was wrong; the fix's "a plain visit owes 34.3 MB" is right, and §10 *Bytes* is of plain
  visits). Quinn's `bbr` at `c40-police`: resent median 41.04 MB, per-visit share median 1.197 → "120 %". Kernel `bbr`:
  0.807 MB, 2.353 % → "2.4 % (0.8 MB)". B 2.27 and 1.06: hold.
* **m2, closed.** Server CPU, plain medians: WT family 165 (`c40` WT-delivered) to 1 100 ms (`r1-60-50` WT); WS 70–180.
  WS ÷ WT same family 0.107–0.43: "0.11–0.43" holds.
* **m3, closed.** `c40-police` WS : WT F 1.025 / 1.021 → "×1.021–1.025".

## Checks

Scratch merge of `b7055df54` onto `claude/fast-link-run` `2d42a6871`: no conflict; line docs within 12 288 B
(`transport.md` 12 272); `check_links.py` 3 unresolved, the three pre-existing ones (`docs/av1/queue.md`,
`docs/cloud-queue.md` ×2). Docs only, so the code gate was not run.

## Blockers

None. **Minors:** none.

ready to merge: claude/tcp-controllers, b7055df54

Fixtures: GitHub ubuntu-24.04 runners, 4 cores, the relay's TUN plane, 20–50 Mbit/s, 40–60 ms, one reader, 2 MB HTJ2K
frames, 1 440 visits; runner times quoted only between interleaved arms.
