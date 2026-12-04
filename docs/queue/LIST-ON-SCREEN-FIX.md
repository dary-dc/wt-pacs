state: done
started: 2026-12-04 15:46 UTC
heartbeat: 2026-12-04 15:48 UTC
by: LMpUmtoX
outputs: docs/queue/LIST-ON-SCREEN.md corrected in place on claude/work-ledger (49ea8dce6), a dated correction line at its Result's head; docs/lines/client.md; nothing built, nothing timed
## Resume
Done. LIST-ON-SCREEN-FIX-REVIEW is due (blind, on the corrected file).

## Result

Each finding of `LIST-ON-SCREEN-REVIEW.md` closed in the design's text, old wording struck beside its correction (`docs/adr/disk-access.md` §2's way). Re-read for it (read): `series-root.sh`, `deploy/server-start.sh`, `deploy/Containerfile`, `deploy/README.md` and `pair.js` at `claude/release-2026-12-04`; `list.js` and `dial-link.js` at `claude/open-dial-first`; `demo-series.sh` at `claude/pair-check-place`; `docs/adr/study-index.md` §6.4. `-nt` checked on dash here.
* **B1**: the writer is one node step over the served folder (`<id>.metadata.json` beside `<id>.sbnd`, `series-root.sh`'s id rule, the pair check), rows without `port` and each view's dial fields apart from its link; run by `demo-series.sh`, named in `deploy/README.md` for other ingests; the page keeps `trustedPort` and adds the port; `series-root.sh` refuses to start, by name, on a missing file (with `EVERY_SERIES`) or one older than a metadata file. The silent case (served, not listed) stated, and what the time check misses (an `.sbnd` replaced alone; theory).
* **M1**: #165's numbers cited as #165's (`db` 2.8 / `app` 3.6 ms, tuned shape's worst cell, 10^6, warm, concurrency 1, local), the ADR itself theory, and the `name_family` cell's miss (17 to 20 ms against 10 ms) beside the name-search trigger.
* **m1** the pair check's fields; **m2** the real shape (`realrows.out`, 18 / 26 B gz a row at 1 000) labelled beside the synthetic (`sizes.out`, kept for identifiers); **m3** 8 to 26 rows; **m4** one limit, 10 000 rows, the phone's draw of 1 000 the unmeasured cell that could lower it; **m5** the JSON check dropped.
Fixtures and limits: bytes are *derived* from one synthetic study shape (gzip -6, random digests); nothing timed, no browser, no phone. Gate not run (no code).

**For the owner, in plain words.** The design's answer did not change: the list should download one small file that already says what each row shows, instead of every series' full description. What changed is who writes that file. The demo's preparation script cannot, because it runs before the host exists and does not know the port the links need, and other tools can also fill the host's folder. So the file is written by one small step that looks at exactly the folder the host serves, the browser adds the port as it does today, and the host refuses to start if the file is missing or older than any series beside it, so a series can never be served while silently missing from the list. The numbers were also tidied: about 26 compressed bytes a row, one file is fine up to ten thousand rows, and the October database's fast numbers are now cited with their conditions, including that its name search was slower than its own target.
