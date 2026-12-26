# CONTROLLER-DECISION-FIX-REVIEW: findings

*2026-12-26, blind (CONTROLLER-DECISION by `DiXwutBA`, its fix by `mx8S6MCW`, its review by `dKU72ZHF`; this review by
`Wi7KvKj7`, which wrote none of them). Reviewed: the page `docs/queue/CONTROLLER-DECISION/page.md`, ledger `4b061a6d6` to
`f3b0c56d9`; PR 955, `claude/controller-decision` `a00a8d076` to `b7ebe7a2f`, into `claude/controllers-by-spec`. Nothing built,
run or timed: sources and arithmetic. Labels: (S) a source's words, (D) arithmetic, (M) a measurement on file.*

**Verdict. No blocker. Ready to merge: `claude/controller-decision`, `b7ebe7a2f`.** B1, B2 and m1–m4 are closed as the
findings ask. Every changed hunk maps to one of them. The first line stands (`cubic-restart` in place of `bbr`).

## Each finding

* **B1, closed.** §3 and "Judged by the rule" both say ~3.1 s at 1 %, dated, with the old figure kept. 2.1 MB × 8 = 16.8 Mb;
  ÷ 5.5 Mbit/s = 3.05 s (D). The 5.5 Mbit/s is `controllers.md` line 96 ("5.5 Mbit/s at 1 % on the cellular median"). The
  plain prose says "about 3 seconds".
* **B2, closed and widened.** §3 now names ranked streams' cost under Cubic on DEEP18. It quotes ×1.071 (J1) and ×1.057 (J3) for
  12-02, and ×1.074 [1.062–1.094] and ×1.081 [1.057–1.094] for 12-10. Those match `stream-shape.md` §Asks first's table (lines
  108–109) and §The levers' A/P column. The findings' ×1.12 is A6, the 6 MiB send window, and the page labels it that way. So the
  page's "×1.06–1.08" and the plain prose's "6–8 %" are the default's figures, and they are right. The fix added the direct pair
  from the AB/A column of `stream-shape.md` §The levers after a jump: on DEEP18 `bbr`'s fill is 0.59 · 0.66 · 0.67 of
  `cubic-restart`'s and its jump 0.35 · 0.39 · 0.27 ✔. The inverses are 1.49–1.69 and 2.56–3.70 (D) ✔. On LTE and LOSS, 8 of
  12 readings help and one of the 8 is provisional (LTE J3 0.78?) ✔. The arm A at 12-10 ran the server's default, which was
  `cubic-restart` until §Adopted on 12-11 (`run.mjs` ARGS `af: []`) ✔. "What gets worse" (3) and the plain prose now say it.
  The fixtures and limits are named. The first line records that "better on every measured cell" was false there.
* **K1, closed.** It has a new DEEP18 form, both arms ranked. It predicts a fill ×1.5–1.7 and a jump ×2.6–3.7 under
  `cubic-restart`, and is refuted by a fill ratio under ×1.2 or over ×2.0. The prediction can be refuted, and its lower bound
  separates `bbr`'s effect from ranked streams' own ×1.06–1.08.
* **m1, closed.** The page (twice) and PR 955's `design.md` both say "25.5 % lost in the network, ≈24.5 % at the queue".
  The ≈24.5 % is 25.5 − 1 (D).
* **m2, closed.** `controllers.md` adds the 1 Gbit/s cell, "Throughput 97–99% for all three", "(one run at 122 ms)", the
  CPU-ceiling sentence, both caveats, and "re-read at source 2026-12-26". This review re-read them through page fetches
  2026-12-26, which a small model summarised, so they are not raw text. The PR comment gives "1 Gbit/s, 100 ms RTT, 0.01% loss:
  BBRv3 631 Mbit/s, main BBR 805, Cubic 28", "Throughput 97–99% for all three" and "(one run at 122 ms)". The linked gist gives
  "The sender is a single thread and was at about 90% of one core for both BBR variants, so this is partly a CPU ceiling.",
  "Startup exit on loss was not measured." and "Whether the head tested here is the one the review referred to was not
  checked." ✔ (S). The fix also derived figures (D): Mathis 14 171 ÷ (0.1 × 0.01) = 14.2 Mbit/s, and Figure 6's mean window
  1.054 × 0.1^¾ ÷ 10⁻³ = 187 packets → 21.7 Mbit/s. Against the 28 measured, Cubic leaves the Reno-friendly region, which is
  correct. This goes a little beyond m2, but it is the arithmetic of the cell m2 added, so it is not a finding.
* **m3, closed.** `bbr-bound` is now excluded because quinn's lifetime filter stays under its bound (S). The failed rule is
  dated as earlier than the unrerun first-round fix.
* **m4, closed.** NewReno gets one line: dominated by `cubic-restart` (theory).
* **Checks.** I merged the branch onto `claude/controllers-by-spec` in a scratch tree (`6caec2f63`). The link check leaves 3
  unresolved (`docs/av1/queue.md`, `docs/cloud-queue.md`), the same 3 as at the parent, none from this change.
  `docs/lines/transport.md` is 12 282 bytes against the 12 288 limit. The gate (`gate.log`) stops at its WASM prerequisite here,
  as earlier rows' did. CI did not run, because the PR does not go into `claude/release-*`. The diff touches docs only.

## Minor (for the row that gathers minors; no fix row)

* **n1.** "Judged by the rule" puts "a deep buffer" in the common case. The same paragraph now says `bbr` was the faster one
  behind the 800 ms FIFO, and §3 puts the cellular median's derived buffer nearer DEEP18's. That reasoning no longer carries the
  first line. The owner's exclusion of quinn's BBR and the lifetime-filter defect carry it. One clause should say so.
* **n2.** K1's DEEP18 form predicts the jump ×2.6–3.7 but bounds only the fill. A jump bound would make both claims refutable.
* **n3.** The page's head still cites PR 955 at `a00a8d076`; its tip is `b7ebe7a2f`.
* **For CONTROLLER-RELEASE-DEFAULT** (not this page): the PR's "what gets worse" should carry §3's random-loss AB/A reading
  too: `bbr` helped in 8 of 12 on LTE and LOSS under ranked streams. (3) names only the deep FIFO. The findings' m5 (the
  `--initial-window-bytes` row) still applies.

## For the owner, in plain words

The fix did what the review asked. The page now says a jump at one lost packet in a hundred takes about 3 seconds under
Cubic, not 10. It also says plainly that BBR was faster in our lab behind a very deep buffer: a jump there took about three
times as long under Cubic. I re-read every new number at its source, and they match. The recommendation still stands: go back
to Cubic with our restart. It now stands on BBR's code defect and on your exclusion of it. It does not stand on Cubic winning
every test, because it did not. PR 955 is ready to merge.
