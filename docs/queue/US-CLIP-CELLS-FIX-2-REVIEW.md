state: done
started: 2026-12-06 20:37 UTC
heartbeat: 2026-12-06 20:37 UTC
by: oLH9oQVX
outputs: findings in this file; nothing changed on claude/us-clip-cells (read at ed2cf3579), nothing merged, no PR
## Resume
Done. Nothing to resume.
## Result
No blocker. Read: `git diff f0c984a26 ed2cf3579` (two files, 15+/10-), each new number against
`docs/queue/US-CLIP-CELLS-FIX-REVIEW/fixcheck.out` and §Result items 3-4 of that row's status file. Labels: nothing measured or
re-derived here; every number checked is *derived* (the re-review's), from US-CLIP-CELLS's *measured* rows. Fixtures as the row's:
`uscine_crc1`-`3` (21-28 frames, 552 x 421, 32/s, grey liver, one scanner), `usb_cine` (a check); one 4-core cloud host,
headless software decode, a clean 19 ms relayed link, no loss. `scripts/check_links.py` at ed2cf3579: 0 unresolved (395 files);
the rest of the gate not run (docs only, no code).

1. **The diff changes only what F1 and F2 name**, plus a citation of the re-review's table in the Scope and a dated "re-reviewed"
   clause in `docs/lines/codecs.md` (bookkeeping, no claim). Every place the two over-claims stood is narrowed: §3 item 3, Scope,
   §5, codecs.md; a grep of both files at ed2cf3579 for "both sides", "exactly", "follows", "four frames", "in flight" finds none left.
2. **Every new number is in fixcheck.out**: "within 1 % on the sound clips" below *G*\* (+0.5 to +0.8 %); 75-83 ms at 1.25 x *G*\*
   (medians 83, 80, 75) and 38-49 ms at 2 x (49, 38, 49); "the fit less sure, the link not full" (slopes 0.81-0.95 and 0.69-0.86);
   §5's "about 40 to 85 ms" rounds 38-83. Labels: both **derived**, as the re-review words them.
3. **F2's words match the re-review's**: "about four frames share the link at once (**derived** from frame 0's lag; whether the
   client, the server's sending or the transport's stream scheduling sets that depth is not isolated)"; §5 in plain words, codecs.md
   short. No cause is named.
4. **N1 (nit, not owed): FIX-2's item 3 kept §2's dated amendment "the downloader keeps several frames in flight" as written.** I
   agree a pre-registration is not rewritten; a reader of §2 alone still meets a side named that §3 says is not isolated. If anyone
   touches §2, a five-word pointer ("which side: §3 item 3") would close it without rewriting the record.
5. **N2 (pre-existing, not FIX-2's): queue-row names in a `docs/` evidence file** (§2's heading, §3 item 3, §Answered since:
   US-CLIP-CELLS, US-CLIP-CELLS-REVIEW, CLIP-RATE, COLOUR-PIXELS, COLOUR-VIEW-MEASURE, COLOUR-VIEW-REVIEW), against `CLAUDE.md`
   §Names; the `claude/work-ledger:docs/queue/...` raw-row paths are the repository's common form (11 evidence files use it). For
   the release's docs sweep, not for this row.

**In plain words, for the owner.** The last fix to the clip page was meant to soften two sentences that said more than the timings
show, and it does exactly that and nothing else. The page now says the clip starts when the simple theory predicts only below the
threshold speed, and 40 to 85 ms later above it, with those numbers marked as worked out from the timings rather than measured
directly; and it no longer blames our downloader for the four frames travelling at once, since nobody has shown whether the page,
the server or the transport sets that. I checked each new number against the re-review's own table and they all match. Two small
notes, neither needing a row: an older dated paragraph still says "the downloader", kept on purpose as the record of the dry run;
and the page names queue rows, which the repository's rules keep out of `docs/`. The decision stands: the exact clip alone above
the rate, the light preview first below it.
