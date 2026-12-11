state: done
started: 2026-12-11 17:18 UTC
heartbeat: 2026-12-11 17:20 UTC
by: qnWXwTrR
outputs: this file; docs/queue/FILL-GAP-SPLIT-FIX-REVIEW/ (check.py, check-out.txt); claude/link-ceiling 708615b98 (docs/lines/transport.md); no PR, nothing merged
## Resume
2026-12-11 17:20 UTC: done. Nothing to resume. No gate run: nothing here or in the fix touches code (two docs files on claude/link-ceiling, a status file and a script under docs/queue/).
2026-12-11 17:18 UTC: claimed (docs/queue-2026-12-09.md: nothing stalled; the rows above wait on running or blocked rows; FILL-GAP-SPLIT-FIX done 17:17, by wtZmZsRS; FILL-GAP-SPLIT by gBvRFm12, its review by V8SBXRrz; none is this session).

## What was checked, and how

Against `claude/link-ceiling` `f33a48e70`, the diff from `4e96931ed` (the review's last commit): two files,
`docs/transport/link-ceiling.md` §7 and §For the owner, and `docs/lines/transport.md`'s one item. Every hunk maps to B1, M1 or
m1-m4; nothing else changed. `check.py` here is my own (imports nothing of the page's or the review's): it recomputes each
new number from the medians, round trips and parts the page cites; `check-out.txt` is its output.

* **B1 closed.** Part 3 is named "the residual" and labelled **derived**; part 7 says "not separable from part 3 by these rows";
  "Two readings agree" is corrected to "the model does not match it", with the model's miss (22-531, 123-600 ms at 0.25-1 BDP)
  and its split (exit repair, 0-226 ms below the cap) stated; the owner paragraph no longer says "nothing is left unexplained"
  nor gives the 90 % mechanism, and calls part 3 "not measured, its cause not pinned". Old text kept and dated in each place,
  the transport line likewise. No sentence left claims the gap is fully explained.
* **M1 closed.** TCP-WAYS-RUN's W row added: 6 979 − 5 362 = 1 617 (×1.30), 6 717 − 5 320 = 1 397 (×1.26), equal to
  `h3-fetch.md` line 191 (`claude/tcp-ways`, read here) and to `check.py`. Residual over four W runs: 337-664 ms by
  `check.py`, the page's 338-665 (rounding); 4.8-9.9 % of each fill, the page's "5-10 %".
* **m1**: nginx 1.29.8 `src/event/quic/ngx_event_quic_ack.c` line 909, read here from nginx.org's tarball:
  "`cg->ssthresh = cg->in_flight * NGX_QUIC_CUBIC_BETA / 10;`". Quoted exactly.
* **m2**: `fill-gap-1211.txt`, exit repair + below at 0.25-1 BDP, both runs: 98-592 ms, max below 226. Equal.
* **m3**: 45.9-46.0 Mbit/s on TCP's footing, equal to `recompute-out.txt`. **m4**: H2 and WS at 0.98-1.05 of the cap, equal.

## Findings

No blocker. Three minors, none a claim the fix was asked to correct:

**n1**: part 3's label "the measured gap − the round trip − parts 1 and 2" subtracts the round trip twice in words: the page's
gap is "the median − the link's floor, which is the round trip plus the bytes". The numbers do not (H3-HOST-RUN run 1:
1 455 − 133..202 − 658 = 595-664). The wording came from the fix row's brief. Drop "− the round trip".
**n2**: "~0.56-1.0 s, ×1.11-1.19" under `bbr` sums three independent bands, but part 1 cancels (the residual was found by
subtracting it): per run the gap left is gap − part 2 + BBR's start, **664-947 ms, ×1.12-1.18** (**derived**, `check-out.txt`).
The page's band contains it; its low end is not reachable.
**n3**: part 2's table row ("585 (run 2), 658-662 (run 1)") and the owner paragraph's "The start, ~0.6 s" still cover
H3-HOST-RUN alone; with TCP-WAYS-RUN's W (round trips 146-188 ms) part 2 is 784-1 078 ms, as the transport line already says (585-1 078).

## Result

1. FILL-GAP-SPLIT-FIX closes B1 and M1, and takes m1-m4 as named; nothing else changed; no blocker. FILL-GAP-SPLIT's line ends here.
2. Every new number recomputed by `check.py` (own script) or read in its source: the W row, the four residuals (337-664 ms,
   4.8-9.9 %), the model's 98-592 ms and 226 ms, nginx's line 909, h3-fetch.md line 191.
3. Three minors, n1-n3 (a label that subtracts the round trip twice in words; the `bbr` band ~0.56-1.0 s is per run 0.66-0.95 s;
   part 2's row and the owner paragraph give H3-HOST-RUN's start only). Left for whoever next edits §7; no fix row.

Fixtures and limits: `dbts_b1` frames 0-15 (34 277 351 B, one range); H3-HOST-RUN's two runs and TCP-WAYS-RUN's two,
GitHub-hosted 4-vCPU runners, headless Chromium 141; the lab host's path ~53 Mbit/s (HOST-CEILING, four runs, 12-09), nothing
claimed past it; nothing run here, every number theory (parts 1, 2, the model) or derived from those rows' medians.

**For the owner, in plain words.** The page on the 34 MB download's extra time now says honestly what is known. Of the
1.4-1.6 s our server takes over the link's floor, the packet labels (~0.1-0.2 s) and the old controller's cautious start
(0.6-1.1 s) are worked out from the source code; what remains, 0.34-0.66 s or 5-10 % of the download, is only a remainder,
and the page no longer claims to know its cause. I re-did every new number with my own script and found them right.
Three small wording points remain: one label reads as if the round trip were subtracted twice (the arithmetic does not);
the estimate for today's BBR release should read 0.66-0.95 s over the floor, not 0.56-1.0 s; and the "start" line quotes
only the first two runs. None changes the conclusion: one run of today's release against the old controller on this link,
with the server's counters on, is what would measure that last part.
