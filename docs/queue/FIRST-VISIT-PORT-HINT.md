state: done
started: 2026-12-23 09:33 UTC
heartbeat: 2026-12-23 09:53 UTC
by: jH3LfpnK
outputs: claude/first-visit-port-hint, 21c5b8f20, PR 733

## Resume

2026-12-23 09:52 UTC: Run done, results and verdict at 21c5b8f20 (hint ties 443 on dial, 7/7). Next: gate --quick, build row appended to queue-measure-2026-12-22.md, draft PR into claude/first-visit-h3-viewer, done.
2026-12-23 09:40 UTC: Protocol pushed at 46da47888 (first-visit-round-trips.md §The port's lookup). Counted run started: unshare -n ... VIEWER=port PORT_BASE=4432 ... RTTS=40,80,160 ROWS=lab/page-open/rows/port-hint-2026-12-23.json run.mjs 7 (nginx rootfs and musl-tools, iproute2 installed in the container). Next: results, verdict, build row.
2026-12-23 09:35 UTC: Branch claude/first-visit-port-hint from first-visit-h3-viewer d0f8aa8bb, pushed. Next: rig (VIEWER=port), nginx rootfs + musl-tools, pre-register, run.
2026-12-23 09:35 UTC: Branch claude/first-visit-port-hint from first-visit-h3-viewer d0f8aa8bb, pushed. Next: rig (VIEWER=port in lab/page-open/run.mjs: reader-today/hint/wt-443, dial from a WebTransport wrapper, resolver log per visit), nginx rootfs + musl-tools, pre-register §Port hint in first-visit-round-trips.md, then run.
2026-12-23 09:33 UTC: claimed. Next: the brief.

## Result

Done. `claude/first-visit-port-hint` at 21c5b8f20, draft PR 733 into `claude/first-visit-h3-viewer`; protocol pushed at 46da47888 before the first counted visit (`first-visit-round-trips.md` §The port's lookup).
Measured (63 visits, 0 VOID, 40/80/160 ms × 7 rounds, reader's page on HTTP/2): a `dns-prefetch` to `https://static.test:4433` in the viewer's HTML takes the dial from 7.05 to 6.07 round trips, level with the transport on UDP 443 (6.04), won 7/7 against today at every delay; the resolver asked `_4433._https.static.test` ~30 ms after the page landed, before the config, in every hinted visit (today: at the dial; 443: never).
Prediction 5 refuted: frame 0 does move, −1.58 (hint) and −1.39 (443) by slope, won ≥ 6/7; past the dial's one round trip the plane does not isolate the rest.
Verdict, first row of the pre-registered table: the lookup is no reason to move the transport to UDP 443; its remaining case is reach.
Fixtures and limits: one 4-core container, userspace TUN relay at 20 Mbit whose 300-packet queue dropped in every visit at 80/160 ms; stand-in resolver (one round trip, empty answer without SOA); the viewer with a 12-frame synthetic HTJ2K series; headless Chromium; nginx 1.29.8 from the release image's digest.
Appended: FIRST-VISIT-PORT-HINT-BUILD (the hint rendered from WT_URL by nginx's entrypoint) and its review.
Gate: `scripts/gate.sh --quick` stops at prerequisites here (no built WASM client; not installed, per step 6); gate.yml does not run on this base, so no CI gate; comment budget and line-doc size (12 288 bytes) checked by hand. Container needed musl-tools and iproute2 from apt for the lab rig.
For the owner: one line in the viewer's page, a hint telling the browser to look up the picture connection's address early, makes that connection ready as soon as it would be on the web's usual port, one round trip sooner than today. So the picture connection can keep its own port, leave the usual port to the page's HTTP/3, and lose nothing on a first visit; only networks that block its port remain a reason to move it.
