state: done
started: 2026-12-26 04:17 UTC
heartbeat: 2026-12-26 04:23 UTC
by: VWWePjC1
outputs: docs/queue/PHONE-SITTING-C.md on claude/work-ledger ce199fb37; rows 8f75cf983; line doc 5617cfc34; no PR

## Plan

Decides: what sitting C still decides after CONTROLLER-DECISION §7, and its protocol; nothing run, no phone, time, port or device named.
Options, simplest first: (a) withdraw C (nothing a phone alone decides); (b) `cubic-restart` alone, a reading of the three facts (`links-and-needs.md` §Only a measurement); (c) (b) plus `cubic-classify-bound` paired, once K3 holds and the candidate is reviewed.
Rules out (a): a fact with no other source and a decision it moves. Rules out (c) at the sitting: K3 not passed, or no image carrying the candidate.
Steps: read `PHONE-SHORT-SITTING/page.md` §Sitting C, the decision §5–§7 and its reviews, `links-and-needs.md`, the server's path telemetry fields (what each fact can be read from); write `docs/queue/PHONE-SITTING-C.md` on the ledger: decision, outcomes, predictions and refutations, arms, order, image per arm and whether it exists, voids, ≤ 75 min, data budget derived; mark §Sitting C of the short-sitting page as replaced.
Checked by: every figure labelled (S/M/D/theory) with its page; each fact traced to a telemetry field that exists on the image named; minutes and MB recomputed.

## Resume

2026-12-26 04:21 UTC: Read: short-sitting §Sitting C, decision §6-§7 and review, links-and-needs §Only a measurement, path/cc/loss trace fields (cc rows lack rtt_latest and app_limited), phone-rows 11-11 loss table (Wi-Fi 89/89 congestive). Next: write docs/queue/PHONE-SITTING-C.md (cubic-restart alone; candidate arm withdrawn, derived from the trace), append SITTING-C-TOOLS + review, mark the old §Sitting C replaced
2026-12-26 04:17 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: `docs/queue/PHONE-SITTING-C.md` (ledger `ce199fb37`) replaces §Sitting C of `PHONE-SHORT-SITTING/page.md`, which is marked replaced and kept. Theory and sources only; nothing run, no phone, time, port or device named.
C is kept: it now decides what the controller after Cubic must withstand on this phone's links, the three facts of `links-and-needs.md` §Only a measurement (loss mix, rate falls and buffer depth, delay noise when the page asks little). No other source has them for this phone: the 11-11 run read the Wi-Fi mix to a LAN server only (89 of 89 events met a queue, M).
Arms: `cubic-restart` alone. The candidate is no arm (D): it differs only on an event under min RTT + q*, and Cubic's loss trace records that round trip per event, so fact 1's count is the share of cuts it would skip (exact for each fill's first event, an estimate after). This reverses the decision's §7 two-arm plan, for the review to hold or not. `bbr`, `bbr-bound` withdrawn.
Opens: 8 pairs a half of a fill open (cell C's jump + fill) and a read open (on-demand, a step every 937 ms), seeded; mobile first, then Wi-Fi. About 60 min (D), at most 75; mobile ≈ 1.4 GB upper, `--most-mb 1450`; the seven sittings' total 13.9 → 11.8 GB of 25.
Predictions with refutations P1–P3 (theory, sourced), voids, and what each result leads to are on the page.
Image: B13 exists and gives fact 1 and F, J, R. Facts 2 and 3 need per-ack `rtt_latest_us` and `app_limited` in the CC trace row (missing), a read arm and a reader. B14 does not exist: SITTING-C-TOOLS and its review appended (ledger `8f75cf983`).
Limits: one phone, one Wi-Fi, one carrier, stationary; facts read at the server. No gate run (ledger docs only).
For the owner: the phone test no longer has to pick the server's sending rule. The evidence already says start with Cubic. It now asks what only your networks can say: whether losses come from full queues or from the radio, how often your speed drops and how much your network buffers, and how jumpy the delay is when the viewer barely asks. About an hour, cellular first, about 1.4 GB. Two small additions to the server's records are built first. Without them only the first question gets answered.
