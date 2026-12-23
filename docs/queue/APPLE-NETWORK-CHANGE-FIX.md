state: done
started: 2026-12-23 00:49 UTC
heartbeat: 2026-12-23 01:02 UTC
by: crCoVx3r
outputs: claude/apple-network-change, 6cc8d62a2, PR 680

## Resume

2026-12-23 01:01 UTC: Quiet run 51212532825 rows f5c02cfa2 (byte-identical), verdict and moved lines 5b48de906. Next: recheck figures, line doc, PR 680 body, done.
2026-12-23 00:54 UTC: B1 corrected 7a2abde28; quiet pre-registered 35748ed1f, run 51212532825 at 8688247a0 in progress; M1-M5, m1-m6 at 254ba5c31. Next: the run's rows, verdict, the D_wt/short-loss/design lines moved; PR 680 body; line doc.
2026-12-23 00:52 UTC: B1 corrected in place (7a2abde28); quiet cell pre-registered 35748ed1f, code 8688247a0 pushed (starts the workflow run). Next: wait the run, commit rows byte-identical, verdict; M1-M5, m1-m6 meanwhile.
2026-12-23 00:49 UTC: Claimed; on claude/apple-network-change at 2a77eaabd. Next: B1 correction in place, then the quiet cell pre-registered and pushed, then its CI run; M1-M5, m1-m6 meanwhile.
2026-12-23 00:49 UTC: claimed. Next: the brief.

## Result

Done 2026-12-23. `claude/apple-network-change` at `6cc8d62a2`, draft PR 680 updated (body too), not merged.
B1 corrected in place (`7a2abde28`, disk-access §2's way): every line that read the close as Safari noticing the loss now reads, as measured, "failed at its first send after the address went, 12 of 12".
The `quiet` cell pre-registered at `35748ed1f`, pushed before its run `51212532825` at `8688247a0` (both runners, 12 rounds each, seed 1223); rows committed byte-identical (`cmp`) at `f5c02cfa2`; a run started by the rows' push (`51213858528`) cancelled before its rounds.
Measured (macOS runners, Safari 27.2, loopback, losses up to 20 s): with nothing sent, the WebTransport session was not closed by Safari through 3 s or 20 s and served the next ask on the same session, 12 of 12; the WebSocket the same, 12 of 12. Every `closed` in those rows is the page's own close 0.5 s after its last frame.
Verdict moved the page's `D_wt` and short-loss lines and the design.md line: Safari learns of a lost address only at a send; a short loss a send meets costs a re-dial, one nobody sends into costs nothing.
M1 to M5 and m1 to m5 done as worded (Apple's multipath texts re-fetched 2026-12-23; WebKit PlatformHave.h read for m4: the run contradicts the source gate on macOS 15). m6 not restored: it puts docs/lines/transport.md over the gate's 12 288 bytes. Also: the close-to-ask range is 0.002–0.012 s, not the findings' 0.002–0.008.
Checked: figures recomputed from rows; links (3 unresolved, the same as release-v0); comment budget ok. Full gate not run: docs and lab only.
For the owner, in plain words: the first Safari test always had the page asking for an image just after the network went, so it could not tell whether Safari noticed the drop or only failed when the page tried to send. The new test kept the page silent through the drop: Safari kept the connection through 3 and 20 seconds and the next image came over it every time. So on a Mac, Safari only drops the viewer's connection if it tries to send during the outage; a reader between images loses nothing. Not tested on an iPhone. The fix review (APPLE-NETWORK-CHANGE-FIX-REVIEW) is next.
