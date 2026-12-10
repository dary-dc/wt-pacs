state: done
started: 2026-12-10 17:18 UTC
heartbeat: 2026-12-10 17:18 UTC
by: 11K6rX6F
outputs: this file; the transport line's entry on claude/h3-host-build 8871104bd; nothing run against the host, no PR
## Resume
2026-12-10 17:18 UTC: claimed (docs/queue-2026-12-09.md: HOST-OUTAGE and RANKED-DEEP-CAUSE running; H3-HOST-RUN-FIX done 17:02 by KKHZUkY1; none of H3-HOST-RUN, its review or its fix by this session).
2026-12-10 17:18 UTC: done. Nothing to resume.
## Findings

Read against `docs/queue/H3-HOST-RUN-REVIEW.md`: `git diff 6f17b7466 8863ad451..e66df8bb6` on `claude/h3-host-build` (the fix's two
commits), and `docs/queue/H3-HOST-RUN.md` before and after `4bc8b561f` on `claude/work-ledger`.

* **B1 closed.** Every place the review named now carries a dated correction beside the struck old text: h3-fetch.md §Reading's
  lead, the C1f/frame-0 bullet, C2a and C0, "So the run says", *Against the predictions*' C1f clause and the plain words;
  §8.1's measured paragraph; the `levers.md` row; the transport line; H3-HOST-RUN's Result item 4 and plain words. A grep of the
  four docs for the starting/initial window, "cautious" and "warm" finds no unstruck line naming the starting window as the
  cause of the small-transfer gap, and none pointing the owner at a setting on that ground; the window remains only in C1x's
  bullet, by construction (W's never-used session), as the brief allows. Each candidate (nginx unpaced where quinn paces, ACK
  handling, the slow-start exit; C2a's idle restart) is labelled untested; C0's gap is W's dial, a protocol cost.
* **Numbers checked against `H3-HOST-RUN-REVIEW/rederived.txt`**: 16 028 B, 12 000 B, +0.8 % [+0.5, +1.3], +0.2 % [−1.8, +1.2],
  [−8.3, +1.0] %, −1.7 to −4.0 %, 372 / 354 ms, 6 805 + 14 005 B; all equal.
* **Verdict and numbers unchanged; nothing else changed**: the diff touches four files, only by struck text and added dated
  lines; the tables, verdict section and rows untouched (the evidence's diff starts at §Reading).
* **m1 closed** in h3-fetch.md (§Reading, "So the run says", plain words) and in H3-HOST-RUN's plain words' first sentence.
* **m2 closed**: C1e's two clocks in §Fixtures and limits.
* `scripts/check_links.py` 0 unresolved (410 files), `check_personal_paths.sh` clean, on `e66df8bb6`.

**m1′ (minor, not a blocker).** H3-HOST-RUN's plain words still say, unstruck, "Overall the rule says 'not decided', because the
big load ties and one warm ask is too close to call"; the same sentence in h3-fetch.md was corrected ("~~ties~~ is too close to
call"). One word, in the status file only; no fix row.

**n1.** The C1f bullet's correction says C2's frame-0 leads (2.1 MB) are "of the same shape"; that is an inference from C1f's
tie (the same page warms both), no reading of C2 tests it. It sits under §Reading's **theory** label, so it stands as written.

## Result

1. **B1 closed**: no line in the evidence, §8.1, `levers.md`, the transport line or H3-HOST-RUN's status file names the starting
   window as the small-transfer gap's cause or points the owner at a setting on that ground; each candidate labelled untested.
2. **m1, m2 closed**; one word of m1 left unstruck in H3-HOST-RUN's plain words (m1′, minor).
3. **Verdict and every number unchanged**, each corrected number equal to the review's `rederived.txt`; nothing else changed.
4. **Fixtures and limits**: H3-HOST-RUN's (two runs of 16 rounds, Azure eastus3 and eastus2 runners, 4 vCPU, Chromium 141,
   software decode; the host's ~53 Mbit/s ceiling; `dbts_b1` frames 0-15 and 40, `usb_cine` frame 37 and its AV1 coding,
   lossy-sourced). This review read documents only; nothing ran against the host.

**For the owner, in plain words**: the earlier review found that the explanation given to you for the HTTP/3 race was wrong (it
blamed our connection's starting window, and the run itself contradicts that). I checked the correction: every place that said
so now strikes it, with a dated note saying the cause is not known and naming the untested candidates, and nothing points you at
the starting window any more. The measured numbers and the rule's answer, "not decided, and the ordinary server is never worse",
were not touched. One small leftover: the run's own status note still says the big load "ties" in one sentence, where it should
say "within a few per cent"; it changes nothing you would decide.
