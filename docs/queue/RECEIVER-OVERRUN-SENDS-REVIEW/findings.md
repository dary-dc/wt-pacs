# RECEIVER-OVERRUN-SENDS-REVIEW: findings

Blind review (§Reviews of `docs/queue-measure-2026-12-22.md`), 2026-12-26, of `claude/receiver-overrun-sends` at `2cb4e2ca1`
(draft PR 958 into `claude/release-v0`), written by session `9iMZ9F9k`; reviewer `qFVcAZLV`, who wrote none of it.

## What was checked, and held

* **Protocol before the counted run.** `73b0dc1b1` (03:42:32 UTC, the protocol) is an ancestor of `864f53d43` (03:44:42), whose
  push alone started run 51892192452 (created 03:44:46, `head_sha` `864f53d43…`, event `push`, attempt 1, the workflow's only run).
  §1–§3 are byte-identical from `73b0dc1b1` to `2cb4e2ca1`; only §4–§6 were added (`git diff 73b0dc1b1 2cb4e2ca1 -- <page>`).
* **The rows are the run's.** The run's artifact (17890311359) is byte-identical (`cmp`) to
  `lab/overrun-sends/rows/linux-864f53d43-counted-yes.jsonl`; the job log prints the same 21 rows, in the Williams order
  per round.
* **Recomputed from the rows** (*derived*, Python over the 21 rows): every median and range of §4's table matches —
  sent ÷ 141 000: `bbr` 1.951 [0.994–2.058], `bbr-bound` 1.037 [0.994–1.091], `cubic` 1.003 [1.001–1.012]; fill ratio by
  round 0.999 [0.888–1.625] and 0.934 [0.810–1.019]; `lost` = reader socket `drops` = `RcvbufErrors` = `InErrors` in 21 of 21;
  server drops 0; 16 800 of 16 800 frames exact; peaks 1 541 268–1 982 664 B; `bbr` over 1.05× in 6 of 7, `bbr-bound` in 1;
  `bbr`'s other final windows 3 466 194–146 259 272 B; the two lossless fills 140 176 and 140 181 packets.
* **The claim stays in the fixtures** in §5 (one runner, loopback, Chrome 158 on Linux, 250 KB frames), with one wording
  slip in §6 (m2).
* **Arms at their best.** Chrome is launched with a fresh profile and no flag that changes its network
  (`lab/recv-cost/run.py` `chrome_fill`: `--user-data-dir`, `--no-first-run`, `--no-default-browser-check`; `--no-sandbox`
  only as root, not on the runner). The three server arms differ only by `--congestion`; no `--peer-ack-every` (the flag is
  not on this branch and Chromium does not negotiate ACK frequency).
* **The decision's row.** §1's first row allows "name what it costs elsewhere"; §5 names the bound's costs on file and leaves
  the default to the owner's open item (`docs/transport/design.md` §Open), so the "action the same day" rule is met.
* **Line doc on the merged tree.** `claude/release-v0`'s tip `2c2fc1849` is already in the branch; `docs/lines/transport.md`
  is 12 255 B of 12 288.

## Blocker

* **B1. The gate is red on the branch.** CI's `gate (product)` on `2cb4e2ca1` (run 51892706105, job 160437831953) stops at
  `scripts/check_links.py`, quoted:
  `LINK docs/transport/evidence/sends-to-a-receiver-behind.md:4: ../../native/evidence/computer-receive-cost.md -> missing docs/native/evidence/computer-receive-cost.md`
  (that page is on `claude/computer-receive-cost`, PR 922, not in the release). Every product step after it did not run.
  Checked here: replacing the link with the backticked path beside PR 922's commit
  (`` `docs/native/evidence/computer-receive-cost.md` §5.1 (on `claude/computer-receive-cost` at `6faa7cbba`, PR 922) ``)
  leaves the page with no unresolved link (the checker accepts a path named beside a commit). This container's clone is
  shallow, so its link check also lists three removed files CI resolves from history; the product gate was not run here.

## Minors (none blocks)

* **m1.** §4 says `rmem_default` 212 992; every row and the job log say 1 048 576 (`sysctl` on the runner). The 2 MiB buffer
  (`rmem_max` × 2) is unaffected.
* **m2.** §6 says "a phone or Wi-Fi reader is not affected" as a fact; nothing here measured one. It is *theory* (the link is
  slower than the reader), and §5 rightly claims nothing about them.
* **m3.** `lab/recv-cost/run.py` is byte-identical to PR 922's `9072a2d51`, not its tip `6faa7cbba` (they differ in the
  `quinn-ack10`/`quinn-ack2` arm and the summary's stall column; `chrome_fill`, `pinned`, `order`, `SERVER`, `CHROME` — all this
  driver calls — are the same). "Copied unchanged from PR 922" should name `9072a2d51`. Both PRs add the file, so whichever
  merges second conflicts on it: take PR 922's version (the Chrome arm is the same). Not to be fixed by a push that changes the
  file: it is in the workflow's `paths` and would start another counted run.
