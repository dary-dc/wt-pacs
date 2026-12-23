# APPLE-NETWORK-CHANGE-FIX-REVIEW: findings

*2026-12-23, a blind review of APPLE-NETWORK-CHANGE-FIX on `claude/apple-network-change`, `2a77eaabd..6cc8d62a2` (draft
PR 680), by §Reviews of `docs/queue-measure-2026-12-22.md`, against `docs/queue/APPLE-NETWORK-CHANGE-REVIEW/findings.md`.
Line numbers are the page's (`docs/transport/evidence/apple-network-change.md`) at `6cc8d62a2`.*

**Verdict.** Not ready to merge, by two wording slips only: one sentence keeps the retracted reading (n1, so B1 is
closed but for it) and one results line misreports half the server log (n2). Everything else the brief asks holds.
Fix row APPLE-NETWORK-CHANGE-FIX-2 and its review appended; the page's verdicts do not move.

## What holds (checked)

* **Scope.** The diff touches the page, `docs/transport/design.md` (one Open line), `docs/lines/transport.md` (one line),
  `lab/apple-network-change/{drive.py,page.js,run.sh}`, the workflow's one `run:` line, and the quiet run's rows. Nothing
  in `server/`, `client/`, `ingest/`.
* **B1, the correction.** Every line the findings named now reads "failed at the page's first send after the address
  went" and keeps the retracted words in a dated *(Corrected 2026-12-23: this said ...)* note, disk-access §2's way: the
  answer in short (L11-24), L4 (L37), the close-to-ask paragraph (L188-193), P2 and P4 (L208-221), §3 (L330-334), §5
  item 3 and "What would refute it" (L399-416), "As it stands" (L421-426), the owner's words (L438-454), and design.md.
  Except n1.
* **B1, the `quiet` cell pre-registered before its run.** Section committed at `35748ed1f` (00:51:42); the code at
  `8688247a0` (00:51:44) on top of it; run `51212532825` created 00:51:48 at `8688247a0` (no run exists at `35748ed1f`: the
  workflow's `paths` exclude docs, so both went out in one push, the page first in history and in the run's own tree).
  The section at `35748ed1f` and at `6cc8d62a2` differ only by the appended *Run, results and verdict* (`diff`, nothing
  removed or reworded). 3 rounds a cell an arm, 12 a runner, seed 1223, both runners: as the brief asked.
* **The code does what the section says.** `page.js` with `?quiet` waits for the driver's `restoredAt`, then 1 000 ms,
  before its next ask; `drive.py --quiet` orders only `blip` and `lost`, writes `restoredAt` into the page after the
  restore. In the rows no frame was asked between the cut and R+1 s (0 of 24 rounds); the first ask after the restore
  came R+1.010-1.065 s.
* **Rows.** Both `rows.jsonl`, `where.txt`, `page.log` byte-identical to run `51212532825`'s artifacts (`cmp`,
  downloaded 2026-12-23); both `server.log` identical once the artifact's ANSI colour codes are stripped, as §Runs says.
  12 rows a runner, orders 0-11, 3 of each arm x cut, no `error`.
* **Recomputed** (own script): gone 3.13-4.24 s (`blip`), 20.11-20.28 s (`lost`); every frame exact; first ask served on
  the same session in 24 of 24, per cell `macos-15` wt blip R+1.026-1.045, wt lost 1.044-1.067, ws blip 1.026-1.073,
  ws lost 1.046-1.058; `macos-26` 1.024-1.067, 1.042-1.075, 1.043-1.072, 1.013-1.068: the table's ranges. Every `wt`
  `closed` 0.503-0.510 s after the last frame, `closeCode` 0, after the restore; the server's session end within
  -0.002..+0.009 s of it in all 12. Frame 2 nearest the cut 0.026 s before it (`macos-15` order 8): no owed-ACK round.
  `online: []` in all 24. Q1, Q2, Q3 held as the page says. §2's close-to-ask 0.002-0.012 s in 11 of 12, ask 0.034-0.176 s
  after the cut, order 4's close 0.035 s before its ask with frame 2 0.002 s before the cut: the page's corrected figures.
* **M1 to M5** as worded: M1 "at least", the moved wait an upper bound, `S` and `D` unsplit (L321-330, L349, L399-401,
  design.md); M2 the three modes and `betterPathUpdateHandler` in each API's own text, re-fetched by this review from
  Apple's documentation JSON (all eight quotes verbatim, the `.aggregate` "available only for experimentation" on its own
  page); M3 a fourth row, *theory*, pointing at `docs/native/quic.md` §4 (where the in-app WebTransport clients are; the
  findings' §1 was wrong); M4 `online`/`offline` (MDN BCD Safari "4", iOS "3", re-fetched), the warm WebSocket, partial-frame
  resume, all *theory*; M5 *A short loss* in §3 and §5 item 3, scoped by the `quiet` cell.
* **m1 to m5** as worded (m4: `PlatformHave.h` at `3ed1d17d358e` read, `HAVE_WEBTRANSPORT` needs a macOS minimum of
  260000, as quoted). **m6** not restored: `docs/lines/transport.md` is 12 288 bytes at the tip, the gate's limit; the
  findings called m6 harmless; accepted.
* Comment budget ok; `scripts/check_links.py` 3 unresolved, the same 3 pre-existing; no personal path in the diff.
  Docs and lab only; no gate step reaches the change past those (the full gate not run here).

## Minors (the fix row's)

* **n1. One sentence keeps the retracted reading.** L416, §5 *What would strengthen it*: "the same early close on an
  iPhone for losses that keep the address". The run showed no early close, only a failed first send (B1); the line
  beside it was corrected from "early" (L423-424). Fix, in place with a dated note: "on an iPhone, a close at the first
  send into a loss that keeps the address, or a close with nothing sent".
* **n2. The quiet results misreport `macos-26`'s server log.** L298: "The server logged each of the 12 `wt` sessions
  `closed by peer`". `macos-15`'s six did; `macos-26`'s six ended `session ended err=stream reset by peer: error
  91141958510811`, each within 0.009 s of the page's own close. The point the line makes (none `timed out`, each end at
  the page's close) holds. Fix: say both.
