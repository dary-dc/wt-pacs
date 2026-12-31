state: done
started: 2026-12-31 02:07 UTC
heartbeat: 2026-12-31 02:19 UTC
by: hr51BLNf
outputs: claude/work-ledger, docs/queue/LIST-IN-THEORY/ at de1a392b7d, no PR

## Resume

2026-12-31 02:18 UTC: page.md whole pushed. Next: check its numbers once, the line doc, ledger.py done.
2026-12-31 02:16 UTC: page.md §1-§5 pushed. Next: §6, against LIST-TWO-GAINS and LIST-UNDER-WAY-LIMIT pages (read now, after the theory), §7 the owner's explanation, then fix rows for the spec lines found wrong, then done.
2026-12-31 02:13 UTC: regions.py and regions.txt pushed to the ledger (docs/queue/LIST-IN-THEORY/). Next: page.md §1-§5, then the comparison with LIST-TWO-GAINS and LIST-UNDER-WAY-LIMIT; the trial's rows are not opened.
2026-12-31 02:09 UTC: 02:40 UTC: sources gathered (today's downloader and link.rs at release-v0 8f4e57e668, quinn-proto 0.11.19 send_window). Next: RFC quotes, the build's L and W, write docs/queue/LIST-IN-THEORY/page.md on the ledger.
2026-12-31 02:07 UTC: claimed. Next: the brief.

## Result

LIST-IN-THEORY done: `docs/queue/LIST-IN-THEORY/page.md` on the ledger (theory, sources quoted, arithmetic in `regions.py`; ORDERED-LIST-TRIAL's rows not opened).
* Today's four asks are a request window (a pipelining depth of four), by RFC 9002 §7.7 and RFC 9000 §4 neither pacing nor flow control.
* The list wins by about 3F ÷ R − m at a stop or jump while asks are owed (2 MB, 20 Mbit/s, 40 ms: 3.6 → 1.27 s), on every slow and middle link for frames of 200 KB and up.
* It loses (F/2 + L) ÷ R at a jump from rest against today's fill, whose ask outranks every unsent fill byte (0.84 → 1.27 s there): the finish rule's cost, measured against the fill, not the asks.
* It loses where W binds: 2 MiB is full only to 242 Mbit/s at 40 ms, 70 at 200 ms; and under Cubic with a long queue on small frames the reader outruns.
* Seven predictions with sign and size (P1–P7) for the trial's reader; nine comparisons with LIST-TWO-GAINS and LIST-UNDER-WAY-LIMIT: four agree, the rest explained (two the theory's scope or omission, three the model pages', one the spec's).
* Spec lines found wrong, proposed not edited: §4's "today, up to 10 MB written ahead" (true only for a fill under a queue-filling controller), and "a rate-following limit needs a patch" (ConnectionStats gives rate and min_rtt without one; its min_rtt fault stands).
* The design stands by theory on a short-queue controller below 200 Mbit/s; not on fixed 2 MiB above that or under Cubic.
Owner decision: W's size follows the controller served. Under the deployed short-queue controller, 4 MiB (costs only memory); if Cubic on long-queued links must be served, no fixed W fits both slow and fast links.
