state: done
started: 2026-12-30 22:00 UTC
heartbeat: 2026-12-30 22:08 UTC
by: cSmnXXTM
outputs: docs/queue/LIST-UNDER-WAY-LIMIT-FIX-REVIEW/findings.md (ledger 8e3b61966); PR 1103 reviewed at c07d78497, not merged

## Plan

Blind (this session wrote none of LIST-UNDER-WAY-LIMIT, its review or its fix). Second round: ends "holds" or blocked for the owner. Against the brief and the findings' words:
1. B1: read quinn-proto 0.11.19 from crates.io (send_buffer.rs, streams/send.rs, state.rs) against the model's new `Quic.room()`; the §1 quotes checked verbatim; the loss holes and reset path read; the piece writer's arm read against `link.rs:305`.
2. Predictions pushed before the rows: `016b72471` before the first commit of `under-way-window.jsonl`; §7 unchanged since.
3. Rows recomputed: rerun a few slices byte for byte at `c07d78497`; the reader script's counts (idle 166-199 of 812, S+p2MB 0 outside loss, c725 stops 400/337/217 vs 739/563/274) recomputed from the jsonl; §4's 2 842 rows.
4. Mutants: the segment count's two named mutants rerun, one of my own (free on partial ack).
5. B2, m1-m3 checked by their fix words; nothing outside the brief changed (diff fd01909a5..c07d78497); gate log read; line doc size.
Findings in docs/queue/LIST-UNDER-WAY-LIMIT-FIX-REVIEW/findings.md on the ledger. Not merged.

## Resume

2026-12-30 22:06 UTC: 22:35 counts recomputed (under-way-window.txt identical; own script agrees, stops, loss sums); mutants: holes-ignored 0/12 as page; free-at-prefix killed 13/13 (page says 7/13, its form not committed); reset clause never reached. Next: B2/m1-m3 wording, diff outside brief, findings
2026-12-30 22:05 UTC: 22:20 quinn-proto 0.11.19 read: model count matches buffered(); 4 slices rerun byte for byte (2080 rows). Found: 40 identical stray N.args.jsonl (11 MB) committed in 45d0365a3. Next: under_way_window.py recompute, own idle counts, mutants
2026-12-30 22:01 UTC: 22:05 plan pushed. Next: read diff fd01909a5..c07d78497, quinn-proto 0.11.19 source, rerun slices
2026-12-30 22:00 UTC: claimed. Next: the brief.

## Result

Holds. B1, B2 and m1–m3 are closed by the findings' words, and there is no blocker. Findings: `docs/queue/LIST-UNDER-WAY-LIMIT-FIX-REVIEW/findings.md` (ledger 8e3b61966).
Reviewed blind: `claude/list-under-way-limit` `c07d78497` (PR 1103, draft, not merged).
* B1: the model's count is quinn-proto 0.11.19's, checked against the crate's source (`buffered()`, `ack`, `split_to`, the reset path), and the quotes are verbatim.
* The predictions (`016b72471`, 21:46) came before the rows (`6bb86d5f9`, 21:51). §7's theory and predictions are unchanged since then.
* B2: four slices (2 080 rows) and two slices of §4 (288 rows) were rerun byte for byte. `under-way-window.txt` came back identical, and a script of this review recomputed every count, stop and sum the page quotes.
* Mutants: the "holes ignored" mutant changes 0 rows as is and 12 under loss, as the page says. Freeing at the prefix changes 13 and 13, not the page's 7 and 13, but it is killed either way.
* Minors:
  * n1: 40 identical stray `N.args.jsonl` files (11 MB) are on the branch and must be removed before it merges.
  * n2: prediction 4's `S+q2MB` miss is not reported, and its count reads 7 where §6 reads 6.
  * n3: the mutant's form is not committed, and the reset clause is never reached by the rows.
  * n4: the prose says 4 MB keeps "a third" of the gain; the rows show about half.
  * n5: the frame's head and body are two segments, not one.
  * n6: the line doc omits the pieces.
Scope: a deterministic model, links up to 103 Mbit/s, no CPU. The gate's repo steps were run by hand: the comment budget, the line-doc size, and the links, whose failures are the base's. No code was pushed.
For the owner: the corrected simulation matches the library the server ships, and its numbers reproduce. 2 MB with each image in 64 kB pieces stands, giving 0.34 s on a jump against today's 0.56. Remove the stray files before merging. Still the owner's call after the trial: the size, 2 or 4 MB, and its CPU cost.
