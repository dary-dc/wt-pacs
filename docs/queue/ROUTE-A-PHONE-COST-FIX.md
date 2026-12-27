state: done
started: 2026-12-27 17:06 UTC
heartbeat: 2026-12-27 17:07 UTC
by: XTXqZGDi
outputs: claude/work-ledger, 207e9c8782, no PR

## Resume

2026-12-27 17:06 UTC: claimed. Next: the brief.

## Result

Text only, nothing run on a phone. `docs/queue/PHONE-ROUTE-A-COST-2026-12-27.md` §Results corrected in place on claude/work-ledger at 207e9c8782, the old words quoted:
* B1: the (a) − (b) at peak line no longer reads the median against the predicted 20 MB; this sampling neither meets nor refutes it, nor places 0.897 against 0.9. The resolved reading is after 15 s: (a) − (b) median 7 MiB, −2.7 to 48.4 by round (measured; the findings' "−2" is −2.7 truncated).
* m2: the sampling bullet now says the quoted peak is a post-fill transient (27 of 28 visits, 0.8 to 4.0 s after the fill's end, 90–127 MiB above the 15 s reading in every (a), (b), Chrome visit but (b)'s round 1 at 22 MiB); Compose has no such transient (0–19 MiB), so the findings' "every other visit of every arm" is narrowed to those three arms. The two bounds are carried by the findings' derived margin (474–576, 633–684 MiB against a largest rise of 267), labelled derived.
* m1: Compose's bytes 1.33 (1.22–1.56).
Rechecked here from rows.jsonl and the review's samples.py over visits.tar.gz. Tables' figures unchanged. No line doc names this record; none updated.
Fixtures: one S23, one series, one 5 GHz Wi-Fi, one day, memory read about every 2.2 s.
For the owner: the earlier text said route A's extra memory over the page's own transport was under the predicted 20 MB at peak. That peak is a brief spike after loading that the memory reader catches once at random height, so it cannot say that; the steady reading 15 s later shows route A about 7 MiB above. The decision ("stands") is unchanged.
