state: done
started: 2026-12-26 03:42 UTC
heartbeat: 2026-12-26 03:46 UTC
by: mx8S6MCW
outputs: claude/controller-decision b7ebe7a2f (PR 955, draft); ledger page f3b0c56d9

## Resume

2026-12-26 03:45 UTC: page corrected on ledger (f3b0c56d9): B1, B2 (widened with AB/A), m1, m3, m4, K1. Next: claude/controller-decision controllers.md m2, design.md m1, line doc; then result.
2026-12-26 03:42 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26. Page corrected in place, dated (ledger `f3b0c56d9`, `docs/queue/CONTROLLER-DECISION/page.md`); PR 955 updated, `claude/controller-decision` `b7ebe7a2f`. No run.
B1: a jump at 1 % random loss is ~3.1 s (D: 2.1 MB × 8 = 16.8 Mb ÷ 5.5 Mbit/s = 3.05 s), in §3 and "Judged by the rule"; was ~9.8 s.
B2: §3 names ranked streams' cost under Cubic behind DEEP18's 800 ms FIFO: fill after a jump ×1.071 · ×1.057 (12-02), ×1.074 · ×1.081 (12-10); ×1.12 is the 6 MiB-window arm, not shipped, so the plain prose says 6–8 %.
B2 widened: reading `stream-shape.md` §The levers after a jump whole, AB/A is `bbr` against `cubic-restart`, both ranked. On DEEP18 `bbr`'s jump was 0.35 · 0.39 · 0.27 and its fill after it 0.59 · 0.66 · 0.67 of `cubic-restart`'s (M, relay). So going back costs ~2.6–3.7× on the jump and ~1.5–1.7× on the fill there (D: the inverses). With random loss (LTE, LOSS) `bbr` helped in 8 of 12 readings, one provisional. "Better on every measured cell" is corrected in the first line's note, §2, §3, "what gets worse" and the plain prose.
K1: scoped to queues ≤ ~100 ms; its DEEP18 form predicts ×1.5–1.7 fill and ×2.6–3.7 jump, refuted under ×1.2 or above ×2.0.
m1: 25.5 % is lost in the network, ≈24.5 % at the queue, on the page and in `design.md`. m2: the 1 Gbit/s cell (28 against Mathis 14.2 and Figure 6's 21.8, D), the three quoted remarks and the two caveats, re-read at source 2026-12-26 by page fetch. m3: `bbr-bound` is excluded on its lifetime filter. m4: NewReno gets one line.
Checks: links 3 unresolved, as before. Line docs are within 12 288 bytes on the merge into `claude/controllers-by-spec`. The gate stops at its WASM prerequisite (`gate.log`). CI did not run.
Owner: the first line stands by the review's word, but this row weakens its common-case basis. Behind a deep buffer, which the derived cellular median resembles (725 ms top), `bbr` was the faster under ranked streams. Behind a 100 ms queue `cubic-restart` was (far jump ×2). Weigh both before CONTROLLER-RELEASE-DEFAULT.
For the owner, in plain words: the corrected page still recommends going back to Cubic, but it now says plainly what that costs. On a network that loses one packet in a hundred, a jump takes about 3 seconds, not 10. Behind a very deep buffer, BBR was the faster one in our lab: a jump took about three times as long under Cubic. Which kind of buffer readers' phones sit behind decides between the two, and we have not measured that yet.
