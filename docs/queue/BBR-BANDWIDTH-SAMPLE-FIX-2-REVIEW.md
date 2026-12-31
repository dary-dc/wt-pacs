state: done
started: 2026-12-31 20:45 UTC
heartbeat: 2026-12-31 20:59 UTC
by: uSR8Ap4e
outputs: claude/work-ledger docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2-REVIEW/ (findings.md, mutants.txt, review_probes.rs, rows.tsv, compare.txt, trace.txt) at d2e9096212; PR 1108 reviewed at 172c116c81, holds, not merged

## Plan

Decided by the brief: a blind review of PR 1108 at `claude/bbr-bandwidth-sample` 172c116c81; ends "holds" or blocked for the owner; nothing merged.
1. The interval: the patch read line by line against the published `bw_estimation.rs` (0.11.19) and its two call sites in `connection/mod.rs`, and against the draft's delivery-rate section quoted verbatim (send/ack elapsed, first_send_time, the MinRTT guard, the in-flight-zero reset): each difference named, with what it can do.
2. Tests: both rerun on the patched crate; mutants of my own (not FIX-2's list) applied one at a time, each named with its outcome.
3. The model: summary and compare recomputed from the pushed rows.tsv with the row's own scripts and by an independent reading; a subset of arms rerun to check the rows are reproducible.
4. Nothing outside the brief changed: the diff 5f37568098..172c116c81 read.
Checked by: each claim of FIX-2's Result against 1–4. Findings in `docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2-REVIEW/findings.md`.

## Resume

2026-12-31 20:58 UTC: 2026-12-31 20:58 UTC: rows, compare.txt, trace.txt pushed (n reproduced in 696 of 696 keys; g and e equal n within 0.04; d raises radio20/bunch20 estimate; even queue +12 ms = ack height); next: findings.md, then ledger.py done
2026-12-31 20:54 UTC: 2026-12-31 20:54 UTC: draft-04 quotes verified verbatim; FIX-2's compare.txt and summary.txt recomputed byte-equal from its rows.tsv; running in the ledger tree: bash docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2-REVIEW/ab.sh > rows.tsv 2> order.txt (arms n d g e); next: compare n to FIX-2's n, then the probe arms, findings.md
2026-12-31 20:52 UTC: 2026-12-31 20:52 UTC: mutants.txt + review_probes.rs pushed (R10, an ack-interval overestimate, survives FIX-2's tests, killed by probe A; send-interval mutants R3 R7 R11 survive all); next: model arms n d g e (draft min_rtt guard, one sample per ACK) interleaved, ab2.sh in the review dir
2026-12-31 20:48 UTC: 2026-12-31 20:48 UTC: plan pushed; patch read against 0.11.19 and draft-04 §4.1.2.3 (fetched); both tests pass on the patched crate; next: own mutants in the scratch crate, then the model's rows
2026-12-31 20:45 UTC: claimed. Next: the brief.

## Result

Done: **holds**. PR 1108 at `claude/bbr-bandwidth-sample` 172c116c81 reviewed blind, nothing merged, no blocker; five minors: `docs/queue/BBR-BANDWIDTH-SAMPLE-FIX-2-REVIEW/findings.md`.
Interval (read): equivalent to draft-ietf-ccwg-bbr-04 §4.1.2.2–§4.1.2.3 (quote checked verbatim against the fetched draft); `on_sent`'s `now` is the packet's `time_sent`, acks are passed in send order. It differs in a sample per packet instead of one per ACK, no `min_rtt` rejection, and no reset after idle.
Tests: FIX-2's two pass. Of the review's own mutants R1–R11, three die. R10 (a 25 % overestimate on the ack interval) survives them and is killed by a probe added here (a sender at twice the link). The send interval is bound by no fixture (R3, R7 and R11 survive).
Model (recomputed): FIX-2's compare and summary are byte-equal from its rows. A rerun reproduces arm n in 696 of 696 keys. Probe arms, interleaved on one machine (fixtures as FIX-2's, the model's receivers, MTU 1 200): with the min_rtt rejection the result equals n; one sample per ACK is within 0.04 of it; the ack interval alone reads higher with batched frames (bunch20 max 1.29 → 1.39). Traced: the even receivers' +12 ms queue is BBR's ack-height term (+12 kB of window in 133 of 137 rows), by design.
Line doc: not pushed. `docs/lines/transport.md` is on FIX-2's branch, and a review pushes no other row's branch, as BBR-BANDWIDTH-SAMPLE-FIX-REVIEW did.
For the owner: the fix measures the link the way the BBR draft says. Two other readings of the draft change nothing in the model. The extra queue on ordinary receivers is BBR's built-in allowance for bunched acknowledgements. One probe test should be added (m1). A real-link run still decides the default.
