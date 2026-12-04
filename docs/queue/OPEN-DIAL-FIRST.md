state: done
started: 2026-12-04 09:46 UTC
heartbeat: 2026-12-04 10:47 UTC
by: Lco9fGkP
outputs: claude/open-dial-first 1693b4b1d (from claude/release-2026-12-03 1d02a7188), draft PR 491 into main; docs/client/evidence/open-dial-first.md; rows lab/page-open/rows/list-click-1204-{run1,run2,mutant}.jsonl; harness lab/page-open/list-click.mjs
## Resume
Done. The review is OPEN-DIAL-FIRST-REVIEW (a session that wrote none of it); LIST-PRELOAD may start (its need is met). For the next release, not merged.

## Result

**Built.** A dialling link: where the host's transport file names the page's own host with no certificate hash (a trusted certificate, as the deploy with a supplied one), the list writes six fields into an AV1 view's link (port, n, size, bits, lossy, fp; about 70 B). The page then reads no transport file, starts the downloader and dials before it awaits the metadata (View.dial; the view worker joins that downloader), and checks every field against the metadata before drawing anything: a stale link is refused by name. Exact and level deliveries, plain series, and the development host (pinned hash) keep today's open. AV1 views only, since they carry no digests the decoders need at start. The cache's identity is now key-order independent (a view's kept frames are dropped once).

**Measured** (pre-registered at 341ce3e49 before any timed run; lab/page-open/list-click.mjs, nginx deploy template TLS+HTTP/2, one --root server, relay 100 Mbit/s at 40/80/160 ms, warm HTTP cache, device cache off, headless Chromium, 4-core container, relay on its own core). Run 1 (12 rounds): 6/6/7 paired, under the rule's 8, nothing claimed; its "shown" column was a harness defect (it read the dial's start), fixed. Run 2 (20 rounds, registered before it ran): 16/10/16 paired; frame 0's last byte slope 6.26 -> 5.29 rt (-0.97), frame 0 painted 6.22 -> 5.32 rt (-0.90); dialling earlier in 42 of 42 paired rounds, about 48 ms at 40 ms, 99 at 80, 170 at 160. Mutant (dial after the metadata): ties (slopes 6.21 vs 6.20). Verdict by the rule: saves round trips. A stale link (n+1) refused with nothing painted, in the browser (killed with the check off).

**Fixtures and limits.** One synthetic 12-bit study, 24 frames 512x512, its exact HTJ2K series and its AV1 view Q 8 G 8 through the product's ingest. Not measured: a phone, a lossy or slow link, a cold first visit, frames from the device's cache, a CA-issued chain, real DBT sizes, a list of thousands.

Gate: scripts/gate.sh --quick green at 1693b4b1d (skips named in PR 491).

**For the owner.** Today a click in the list opens the viewer, which asks the server for the series' description and connection address, waits a full round trip for them, and only then opens the connection that brings pictures. Now the list writes the few numbers the connection needs into the link, so the viewer opens the connection at once and reads the description while it opens; when the description arrives, the viewer checks the link told the truth before showing anything, and refuses a stale link by name. On our test machine this took one round trip off the time to the first picture, every time (about 50 ms on a 40 ms link, 170 ms on a 160 ms one), and a copy of the page that waited for the description before dialling gained nothing, so the gain is the early dial's. It needs a certificate the browser trusts, which the deployment's own domain has; the development host keeps today's open. Nothing for you to decide: it is on wherever it applies, by the cell's rule, and goes to the next release after its review.
