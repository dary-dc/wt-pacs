state: done
started: 2026-12-11 17:16 UTC
heartbeat: 2026-12-11 17:17 UTC
by: wtZmZsRS
outputs: claude/link-ceiling f33a48e70 (docs/transport/link-ceiling.md §7 and §For the owner, docs/lines/transport.md), on PR 519 (draft), no new PR; nothing merged
## Resume
2026-12-11 17:17 UTC: done. Nothing to resume. No gate run: two docs files only, no code (FILL-GAP-SPLIT's own gate stopped at its prerequisites, its status file). Nothing new run.
2026-12-11 17:16 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; the rows above wait on running or blocked rows; needs —, not before 17:14). The claim's by: line was mistyped (Z6ZsRS01); this session is wtZmZsRS.

## What changed, by finding (docs/queue/FILL-GAP-SPLIT-REVIEW.md §Findings)

* **B1**: part 3 relabelled "the residual: the measured gap − the round trip − parts 1 and 2" (**derived**); part 7 "not separable from part 3 by these rows". "Two readings agree" corrected in place: the model misses, 22-531 ms (run 1) and 123-600 ms (run 2) at 0.25-1 BDP, and puts part 3 in the exit's repair with 0-226 ms below the cap; its ~1 s below the cap is the no-queue case it rules out. The owner paragraph's "Nothing is left unexplained" and its 90 % mechanism replaced, the old text quoted and dated. docs/lines/transport.md's line likewise.
* **M1**: TCP-WAYS-RUN's W (6 979 / 6 717 ms, h3-fetch.md line 191) added to §7's table; part 3 over four W runs 338-665 ms, 5-10 % of the fill (my own division of recompute-out.txt's residuals by each median: 338/6 979 = 4.8 %, 665/6 757 = 9.8 %; the review wrote 6-10 %). The "worth chasing" gap under bbr follows: ~0.56-1.0 s, ×1.11-1.19 (was ~0.8-1.0, ×1.15-1.19).
* **m1** taken: nginx 1.29.8 ngx_event_quic_ack.c line 909, read here verbatim: "cg->ssthresh = cg->in_flight * NGX_QUIC_CUBIC_BETA / 10;". "Its parts are W's, by its source" now says: but for the base of its cut.
* **m2** taken: 100-620 → 98-592.
* **m3** taken: W's rate on TCP's footing (headers in) 45.9-46.0 Mbit/s, still ~0.9 of the cap.
* **m4** taken: "W's and Linux's alike" stated as resting on HOST-CEILING's one flow alone; the H2 and WS fills ran at 0.98-1.05 of the cap after their start, not told apart by these rows.

## Result

1. B1 closed: §7 no longer claims the gap is fully explained; part 3 is named a residual, the model's miss and its split (repair, 0-226 ms below the cap) are stated; owner paragraph and transport line corrected in place, old text kept.
2. M1 closed: four W runs, part 3 338-665 ms, 5-10 % of a whole-series fill.
3. m1-m4 all taken; nothing else changed; nothing run.

Fixtures and limits: dbts_b1 frames 0-15 (34 277 351 B, one range); H3-HOST-RUN's two runs and TCP-WAYS-RUN's two, GitHub-hosted 4-vCPU runners, headless Chromium 141; the lab host's path ~53 Mbit/s (HOST-CEILING), nothing claimed past it; every number theory or derived from those rows; the model one fluid flow, queue depth swept.

**For the owner, in plain words.** The page now says what the review found. Of the ~1.4-1.6 s our server takes over the link's floor for a 34 MB series, ~0.1-0.2 s is packet labels and ~0.6-1.1 s is the old controller's slow start; the remaining 0.34-0.67 s (5-10 % of the download) is only what is left after subtracting those, so its cause is not known. The simulation suggests it goes on repairing packets lost when the start overshoots rather than running slowly afterwards, but it does not match the runs closely. The next step is unchanged: one run of today's release (BBR) against the old controller on this link, with the server's counters on.
