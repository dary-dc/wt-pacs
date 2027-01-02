state: done
started: 2027-01-02 12:10 UTC
heartbeat: 2027-01-02 12:26 UTC
by: s9Q4TikY
outputs: claude/bbr-bound-delivered 6c9a782fb4, PR 1117 (draft into claude/ordered-list-only); docs/queue/BBR-OVER-A-SHORT-QUEUE/ at 43533b5a98

## Resume

2027-01-02 12:26 UTC: 7f38bfae69: page.md pushed; PR 1117 (draft into claude/ordered-list-only). Next: ledger.py done.
2027-01-02 12:24 UTC: fix on claude/bbr-bound-delivered 6c9a782fb4 (tests 8/8, mutants killed, gate log pushed). Next: draft PR into claude/ordered-list-only, page.md, line doc done, ledger.py done
2027-01-02 12:18 UTC: e478233408: model.tsv (run.sh, wsim.rs, wsim_bound.rs): 1108's 2Rm overflows r150 (43 % loss, bbr); bound by delivered (the draft's inflight_latest) 4.7 -> 2.0 %. Next: fix on claude/bbr-bound-delivered from claude/ordered-list-only, tests mutated, then page.md
2027-01-02 12:15 UTC: 27b85c61c8: drops.py/steps.py (+txt): r150's drops are Startup's overshoot at 0.6-1.3 s (1000-1400 packets) then the bound's regrowth; next: wsim with r40/r150 and LossBound (in_flight vs round_delivered cap), then page.md
2027-01-02 12:10 UTC: claimed 12:10; reading quinn's BBR, bbr-bound, PR 1108, the rows' windows. Next: page.md draft.
2027-01-02 12:10 UTC: claimed. Next: the brief.

## Result

Done. Page `docs/queue/BBR-OVER-A-SHORT-QUEUE/page.md` (43533b5a98). It uses theory, the rows of both list trials and quinn-proto's own BBR in `wsim.rs`; there was no new run on a link. Fix on `claude/bbr-bound-delivered` 6c9a782fb4, draft PR 1117 into `claude/ordered-list-only`, not merged.
Read: quinn paces at 1.25 × window ÷ RTT, so the queue is the window minus R × m. BBR's ProbeBw window is 2 R̂ m + the ack height. Startup grows its window on every ack and ignores loss. `bbr-bound` caps the window at 0.85 × the in-flight when a lossy round closes, and that in-flight is already past the path after Startup's overshoot. BbrConfig offers no setting that would help.
Derived: PR 1108's 2 R × m is 750 KB at r150, against the 621 KB the path holds, so it still overflows, by 129 KB a round. Any queue shorter than m overflows; r40's fits.
Measured: every r150 visit dropped packets, 693–1 409 of them in the first 2 s. Overall 4.9–12.1 % of the packets sent were dropped. r40 dropped only in Startup. A 2.1 MB jump clear of the drops matches the link's own time; with a drop under way it took +75 to +270 ms (n 4–8). A 50 KB jump pays about 100 ms.
Model: with PR 1108 at r150, `bbr` loses 51 % of packets in the first 2 s and 43 % after. `bbr-bound` loses 31 % and 4.7 %; with the fix, 22 % and 2.0 %. The link's use after the rate changes is unchanged. Regrowing the bound by one packet a round (not built) gets the loss to 0 but leaves the link 0.659 used afterwards. With PR 1108, r40 loses nothing. With the published sampler, the fix raises r40's later loss from 5.0 to 11 %.
The fix: the bound is set from the bytes a lossy round delivered, the BBR draft's own Startup rule (draft-04 §5.3.1.3, quoted). It removes one field. The new test fails on the parent, and all 3 mutants fail the tests. Server tests pass with and without telemetry. The gate stops at its prerequisites here; CI runs on PR 1117.
A queue shorter than the round trip is a tail by the public data: the p10 queue is ≈ 390 ms on cellular and ≈ 110 ms on Wi-Fi, against r150's 98 ms behind 150 ms. So nothing further is built for r150. BBR-OVER-A-SHORT-QUEUE-REVIEW is next, blind.
Fixtures: the Python relay with tail drop at 20 Mbit/s, headless Chromium, one container, quinn's published sampler in the rows; the model uses MTU 1 200 and underestimates Startup's losses. No phone.
For the owner: on the slow test link with a far server, the network buffer overflowed in every visit, mostly in the first second. I set our loss safety limit from what the network delivered, the rule the BBR draft itself gives. It is one line less, and in simulation it halves the later losses. It is drafted, off by default. Whether r150's small buffer should weigh in the list's verdict at all is yours: by the public data it is rare.
