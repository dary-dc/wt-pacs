state: done
started: 2026-12-22 17:09 UTC
heartbeat: 2026-12-22 17:11 UTC
by: BQ2gYcyK
outputs: claude/waste-transport, 65855e8c4, PR 631

## Resume

2026-12-22 17:10 UTC: 055d20e08 on claude/waste-transport: n1–n4 corrected in transport-waste.md and design.md; next the line doc, then done
2026-12-22 17:09 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22 on `claude/waste-transport` at `65855e8c4` (PR 631, draft, not merged): n1–n4 of WASTE-TRANSPORT-FIX-REVIEW corrected in place, each a dated note where the text was, in `docs/transport/evidence/transport-waste.md`, `docs/transport/design.md` and `docs/lines/transport.md`. No code, no rows, no new run.
n1 (*derived* from `lab/transport-waste/rows`, `hwm_rise_kb` is KiB): numbers quoted alone are now labelled MiB; where set against a decimal MB (the table's floor, the ratios, Amendment 4's MB predictions, the 4.4 MB frames, the 5 000-session products) converted to MB: relay 16.9 (11.8) MB, loopback 16.0–17.1 (9.2–11.4), lever 12.5 (3.9); products 85/63/59/19 GB. No prediction's verdict moves (view 11.8 still in 8–12, 3.9 still under 4).
n2: loopback's ratio on its own floor (frame plus under 0.1 MB): 7–8× exact, 16–24× view; relay's 7× (20×). The finding wrote 16–23×: 11.40 MB over the largest view frame 0.485 MB is 23.5, so 24.
n3: plain words say "a fresh server's session holds 9 to 17 MB of memory", the frames' cause left as theory. n4: ACKs 350–354.
Checked by: every changed number recomputed from the rows (a scratch script over memory, counted, split, idle); `scripts/comment_budget.sh` green; the gate not run (docs only; this container has no built WASM client, as earlier rows on this branch found). Fixture unchanged: one session at a time, synthetic dbts_b1-sized series, the product's downloader, loopback and one lossy 20 Mbit/s 40 ms relay.
For the owner, in plain words: the memory figures were in binary megabytes while the page compared them with decimal ones, so they were about 5 % low; correcting that and comparing each path against its own minimum changes no conclusion: a fresh server's session still holds many times the memory it needs, and the fix and its decision stay as queued. WASTE-TRANSPORT-UNITS-REVIEW is next.
