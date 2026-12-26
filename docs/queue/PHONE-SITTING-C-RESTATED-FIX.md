state: done
started: 2026-12-26 04:53 UTC
heartbeat: 2026-12-26 04:59 UTC
by: G3893L45
outputs: claude/work-ledger, 0d4f8a311, no PR (ledger page)

## Resume

2026-12-26 04:59 UTC: Page corrected at ledger 793ace745 and a follow-up; next: result and done
2026-12-26 04:57 UTC: Claimed 04:55; read the findings, bounded_classify.rs at d003f2b47, cc_trace.rs at 9c7399ff8, quinn-proto 0.11.19's ack order; next: correct docs/queue/PHONE-SITTING-C.md in place (B1, B2, m1-m5), m3 on PHONE-SHORT-SITTING/page.md, push from /tmp/wt-ledger
2026-12-26 04:53 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: `docs/queue/PHONE-SITTING-C.md` corrected in place (dated) at ledger `793ace745`, `0d4f8a311`; the arms (`cubic-restart` alone) and the reversal of §7 held. Nothing run; no phone, no host.
B1: the candidate's rule quoted whole from `bounded_classify.rs` at `d003f2b47` (q* clamped 4–16 ms, persistent and no-byte events always cut, the 2 % round bound with the event's own bytes counted). Fact 1 is now two counts, the upper bound and the estimate within the bound; its outcomes are read on the estimate with the upper bound beside it. The round is rebuilt from the CC rows (derived): events joined by cumulative lost bytes, since quinn 0.11.19 writes a batch's row before declaring its losses. `losses.py` line 63's missing ceiling is named for SITTING-C-TOOLS.
B2: a quiet sample is a packet sent with at most one initial window in flight (12 000 B, quinn's default). The trace cannot give that: the row's own `in_flight` fails in each step's first round (theory). So B14 adds `in_flight_at_send`; without it fact 3 is owed. Wakes (first row after more than 100 ms, LTE's DRX) are reported apart. P3 is refuted by p90 ≤ q*; above q* + W it holds; in between nothing is decided (W = one window's own queue, D).
m1: corrected further. The falls need only the CC trace set, not B14, so B13 gives facts 1 and 2 and `WTPACS_CC_TRACE` is set on either build. m2: three fallbacks. The no-tools one is about 40 min (at most 50) and 0.80 GB (D). m3: the short-sitting page's old C row, total (11.8 GB, 10.3 h), 25 GB line and item 6 are marked. m4 and m5 are as worded.
Beyond the minors: SITTING-C-TOOLS' brief is amended so its fields are `rtt_latest_us` and `in_flight_at_send`; `app_limited` is dropped as unread.
For the owner: the plan for the phone test is unchanged, Cubic alone, about an hour. Two things are counted more honestly now. The newer rule's gain is shown as a ceiling and a closer estimate. The quiet-time delay is read only from packets that did not queue behind the viewer's own picture.
