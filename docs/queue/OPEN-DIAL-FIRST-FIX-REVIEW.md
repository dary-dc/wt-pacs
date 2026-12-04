state: done
started: 2026-12-04 13:46 UTC
heartbeat: 2026-12-04 14:04 UTC
by: Rv836jXa
outputs: findings here (one blocker B1; M1; N1-N3); OPEN-DIAL-FIRST-FIX-2 and -FIX-2-REVIEW appended to docs/queue-2026-11-30.md (c798f8b1f); probes OPEN-DIAL-FIRST-FIX-REVIEW/port443.mjs and stale3t.mjs. Read: claude/open-dial-first fefcdee25 against 1693b4b1d. Nothing merged; PR 491 stays a draft for the next release
## Resume
Done 2026-12-04 14:04 UTC. Next: OPEN-DIAL-FIRST-FIX-2 (a commit on claude/open-dial-first), then its review, the second round. To rerun the probes: node docs/queue/OPEN-DIAL-FIRST-FIX-REVIEW/port443.mjs <tree>; NODE_PATH=$(npm root -g) node docs/queue/OPEN-DIAL-FIRST-FIX-REVIEW/stale3t.mjs <tree> from a tree with the TS transport built.
Since (2026-12-04 14:04 UTC): scripts/gate.sh --quick exit 0 at fefcdee25 (the WASM client, the decoder vendor and the xxh3 reference built or fetched here; 30 steps skipped by name: ingest builds, nginx, Mesa, Firefox, the fetched stacks).
Since (2026-12-04 13:48 UTC): client/viewer node tests 9/9 green; 7 mutants of checkDial all killed; stale-port.mjs ok at fefcdee25, plus a silent port (UDP sink) and a refused one: both refused by name at the fix, both connect errors at 1693b4b1d; a viewer.js mutant (the file not passed) killed by the browser check, which the gate does not run. Running: scripts/gate.sh --quick at fefcdee25. Next: the findings.
Since (2026-12-04 13:48 UTC): diff 1693b4b1d..fefcdee25 read at claude/open-dial-first fefcdee25. The check runs before any connect error can surface (View.dial never rejects on a connect; view.connect comes after delivered()). Found: checkDial compares wt_url as a string, the list parses it (trustedPort): a WT_URL without :443, or with a capital in its host, gets a dialling link the check then refuses every time (node, scratch port443.mjs). Next: node tests, mutants, stale-port.mjs at both commits plus a silent port, the gate.
Claimed 2026-12-04 13:46 UTC: first due row (OPEN-DIAL-FIRST-FIX done 12:49, inputs still 57 min). Next: read the brief, OPEN-DIAL-FIRST-REVIEW's findings, claude/open-dial-first at fefcdee25 and PR 491.

## Result

Review of `claude/open-dial-first` at `fefcdee25` (the fix, from `1693b4b1d`; draft PR 491), by a session that wrote none of it. **The fix closes the review's B1, but it opens a new blocker (B1 below). One minor (M1) and three nits.**

**The fix of the earlier B1 holds** (*measured*, headless Chromium, loopback). `View.dial` never rejects on a connect failure: that failure surfaces only in `view.connect`, after `delivered()` has run `checkDial`. So the check comes first, whatever the dial did. `stale-port.mjs` with a third case added, a silent port (a UDP socket that swallows every packet), gives these results:
- **At `fefcdee25`:** both the refused port and the silent port are refused by name, in 262 and 252 ms. The served port with nothing listening still reads `connect: … Opening handshake failed`.
- **At `1693b4b1d`:** both stale ports read `connect: the downloader failed to start` (366 ms and 4325 ms).
- **A `viewer.js` mutant** that passes `{ wt_url: dial.url }` in place of the file is killed by the browser check.

**B1: the port's check compares URLs as strings, and the list parses them.** `checkDial` refuses whenever `wt_url !== dial.url`. `dialOf` writes `https://<location.hostname>:<port>/id/<hex>`. The list's `trustedPort` emits a dialling link for any `wt_url` whose *parsed* host is the page's own, with `u.port || 443`. So a host whose `WT_URL` leaves out `:443`, or has a capital letter in its host name, gets dialling links from the list that the check then refuses every time. Each refusal says "open the series from the list again", which produces the same link. *Measured with node* (`OPEN-DIAL-FIRST-FIX-REVIEW/port443.mjs`, the branch's own `trustedPort`, `dialOf` and `checkDial`):
- `https://h.example/id/…` is refused (the page dials `https://h.example:443/id/…`);
- `https://H.example:4433/id/…` is refused;
- `https://h.example:4433/id/…` is accepted.

Before the fix these links opened. `deploy/README.md` documents `:4433`, so the documented deploy is not hit. But nothing forbids port 443, which is the standard port for HTTP/3. The fix is to compare parsed URLs (`new URL(x).href`) and refuse a malformed `wt_url` by name, with a test for each spelling. Appended: OPEN-DIAL-FIRST-FIX-2 and -FIX-2-REVIEW.

**M1: the gate does not guard the fix's wiring.** `lab/page-open/stale-port.mjs` is the only check that `viewer.js` hands the transport file to `checkDial`. The gate does not run it, so the mutant above passes `scripts/gate.sh`. Put it, or its case, among the gate's browser steps.

**Nits.**
- **N1.** §1 *A stale link costs the series' kept frames* says too much. The cache's directory is named by `key`, the session URL (`cacheOf`, `cache.js` `seriesDir`). A stale *port* therefore opens a directory of its own, and the series' kept frames are untouched. Only a link older than a re-ingest at the same URL empties them. A stale-port link instead leaves an orphan directory that nothing removes (no eviction). That directory holds frames if another server answered at the old port: the dial's first ask rides it, and decodes are kept before the check refuses.
- **N2.** §1's correction says the old text "held only for a silent port, after the 5 s dial deadline". In Chromium a silent port failed at the parent in 4.3 s with `Opening handshake failed`. That is not a `DialTimeoutError`, so it was not re-dialled either (*measured*, loopback, the table above).
- **N3.** On a dialling link, `viewerTransportFile` is created with no handler. When the page refuses before `delivered()` (for example a malformed link), a failed fetch of it is an unhandled rejection in the console.

**Gate:** `scripts/gate.sh --quick` exit 0 at `fefcdee25`, 30 steps skipped by name (ingest builds, nginx, Mesa, Firefox, the fetched stacks).

**Checked and holding.** All four of the fixer's mutants are killed, and three of mine too (the URL compared by origin only, by path only, the metadata check off). `client/viewer/*.test.mjs` 9/9 green. Comment budget ok. `series-root.sh` strips `WT_URL`'s trailing slash, so `…/id/<hex>` matches. The hex of an id matches `od -tx1` for the ids it admits. A missing transport file refuses the series by name, as on a non-dialling link. The cell need not be rerun: the dial still leaves first and nothing new is awaited before it. §1 and `design.md` describe the code as built, apart from N1 and N2.

**Fixtures and limits:** a 4-core cloud container. Node unit tests. Headless Chromium on loopback, with no series server: one synthetic 24-frame 512×512 AV1 view's metadata and its transport file, no frames served. No phone, no real network, no CA-issued chain, no second WebTransport server on the old port (its case is derived from the code). No timed rerun.

**For the owner.** The earlier problem is fixed, and I checked it in a browser. If a saved link points to a port the server no longer uses, the page now tells you to reopen the series from the list, within a quarter of a second. Before, it showed a bare connection error. The fix brought a new problem. The page checks the link's address against the server's address file by comparing the two as text. Two addresses can mean the same place and be written differently: `host` and `host:443` (443 is the default port), or a capital letter in the host name. On a server set up either way, every link from the list would be refused, and reopening from the list would not help. The documented setup writes `:4433`, so it is not affected. The cure is to compare the addresses as addresses, a one-line change, and a fix row is queued for it. Nothing for you to decide.
