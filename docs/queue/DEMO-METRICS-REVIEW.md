state: done
started: 2026-12-02 15:26 UTC
heartbeat: 2026-12-02 15:29 UTC
by: mby1p9De
outputs: docs/queue/DEMO-METRICS-REVIEW/findings.md (this branch); PR 470 not merged; rows DEMO-METRICS-FIX and -FIX-REVIEW appended
## Resume
Done. The findings were meant for PR 470's body; this session's edit of the body was refused by its permission
layer, so DEMO-METRICS-FIX copies them there first.
## Result
* PR 470 (`cb5cd3abe`) against `claude/eval-release` `5d0d454cc`: **not merged, two blockers**.
* B1: eight files conflict on the merge (cache, consumer, downloader and their tests, check.mjs, two docs); no gate
  on a merged tree is possible.
* B2: the tip already has `arrivals` and the consumer's `cached` counters and the cache's `drop()`; the PR's
  `bytesIn` and `count()` duplicate them (one concept, one name). The timing must be redone against the new parent,
  with `?window=v0` once.
* M1 (theory, spec quoted): WebTransport's `packetsLost` is the client's sent packets, not the frames' direction;
  the READMEs must say so. m1: the poll dies on one rejected call.
* Measured: the five unit files pass on the branch; 3 mutants re-run, all caught; comment budget ok.
* Fixtures: code and Node tests only; no browser, no timing by this review.
* For the owner: the panel is sound but arrived after the cache and window work changed the same files; it must reuse
  their counts and be timed again. The "loss" a browser shows is of the phone's small outgoing packets, not the image
  data, and the docs must say so.
