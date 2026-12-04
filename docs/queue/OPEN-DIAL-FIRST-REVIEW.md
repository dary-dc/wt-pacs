state: done
started: 2026-12-04 11:07 UTC
heartbeat: 2026-12-04 11:25 UTC
by: 535EzdGa
outputs: findings here (one blocker B1; M1, M2; N1-N3); OPEN-DIAL-FIRST-FIX and -FIX-REVIEW appended to docs/queue-2026-11-30.md (8cbd91c40); nothing merged
## Resume
Done 2026-12-04 11:25 UTC. The fix loop is OPEN-DIAL-FIRST-FIX, then OPEN-DIAL-FIRST-FIX-REVIEW (both in the queue file). PR 491 stays a draft for the next release.
Claimed 2026-12-04 11:07 UTC. Next: read the diff of claude/open-dial-first against claude/release-2026-12-03 1d02a7188, docs/client/evidence/open-dial-first.md and the rows; probes by the brief (wrong numbers, old link, series written again, rows re-derived, own certificate).
Since (2026-12-04 11:11 UTC): diff read; node tests green (dial-link, list, view 13/13, every client test); 10 mutants, 8 killed, 2 survive (test gaps); run 1, run 2 and the mutant re-derived from the rows (slopes within 0.02 rt); comment budget, check_links ok. Running: scripts/gate.sh --quick --no-browser at 1693b4b1d. Next: the findings.
Since (2026-12-04 11:12 UTC): findings written below (B1, M1, M2, N1-N3); OPEN-DIAL-FIRST-FIX and -FIX-REVIEW appended to the queue file (8cbd91c40). Running: the gate's prerequisites (wasm-pack, the WASM client), then scripts/gate.sh --quick at 1693b4b1d. Next: the gate's line, state done.

## Result

Review of `claude/open-dial-first` at `1693b4b1d` (draft PR 491, from `claude/release-2026-12-03` `1d02a7188`), by a session that wrote none of it. **One blocker (B1), two minor (M1, M2), three nits.**

**B1 — a dialling link whose port went stale is not found as the evidence says.** `open-dial-first.md` §1 *Stale*: "A series moved to another port answers the dial with nothing; the re-dial reads the series' transport file as today." In the code, `downloader.js` `firstDial` retries only a `DialTimeoutError` ("one that fails says so at once"); only a retry reaches `openSession`'s `followTransportFile`. A port that is closed (an ICMP refusal, the usual case on a host whose server moved) fails the first dial at once: the series fails with `connect: …`, no re-dial, and not the named "open the series from the list again". Only a silently dropped port re-dials, after `dialMs` 5 s. And the port is the one field `checkDial` cannot check: it is taken from the URL, where today it comes from the origin's own transport file. *Derived from the code, not run in a browser.* Smallest fix (theory): keep `head.js`'s read of `/wt/<id>/dev-transport.json`. It runs beside the metadata, so the link still dials at once and keeps its round trip. Then `checkDial` compares the link's URL with the file's `wt_url` and the empty hash, and refuses by name. Otherwise, the first dial's failure under a dialling link refuses by that name. Correct §1 in place either way. A test with the port's mutant.

**M1 — `checkDial`'s key-order independence is untested.** The mutant that turns `canonical` into `JSON.stringify` inside `checkDial` survives `dial-link.test.mjs`: the key-order test exercises `canonical` alone. Add a `checkDial` case with the metadata's `lossy` keys in another order. (Both writers today, `ingest/from-parser` `Lossy` and `same.py`, write q, g, depth, bitsStored, so nothing fails now.)

**M2 — a stale link wipes the series' kept frames.** The dial opens the cache under the link's identity before the check. `cache.js` `seriesDir` empties the series' directory on any other identity, so a stale link that is then refused drops what a fresh open kept, and the next fresh open refetches everything. Rare and recoverable. Name it in §1 at least, or open the cache only after `checkDial`.

**Nits.** N1: `checkDial`'s `codec` default "htj2k" changes only the message (its mutant survives: `undefined` vs "av1" is refused either way). N2: in the dialling arm the metadata lands 10 to 15 ms later at every delay (run 2, paired medians −15.4, −11.6 and −11.0 ms at 40, 80 and 160 ms: the downloader's start on the page's thread before the metadata is awaited). This is a fixed cost, small here, and could be larger on a phone; say so in §4. N3: §1's "reads no transport file" saves a request, not a round trip.

**Checked and holding.** Wrong numbers: each of the six fields malformed is refused by name, and each metadata field the dial used, when different, is refused before anything is drawn. Old links (no fields) open as today, and so do the exact and level links. No existing viewer URL parameter collides with `port n size bits lossy fp`. A series written again changes `fp` (and its `lossy` at another Q or G), so it is refused. Own certificate: `trustedPort` gives a port only for an `https:` transport on the page's own host with no hash, which is the deploy with `/supplied` and `EVERY_SERIES`, where `wt_url` is `…:4433/id/<hex>`, as `dialOf` builds it. The dev host pins its certificate, so nothing changes there. The cache identity matches across the two opens.

**Rows re-derived** from the raw rows (`lab/page-open/rows/list-click-1204-*.jsonl`) by my own script, true and upper medians:
- **Run 2:** to the last byte, slopes 6.26 and 5.29/5.30 rt; to the paint, 6.22 and 5.32/5.34 rt. Paired: 16/10/16, dialling earlier in all 42.
- **Mutant:** ties, 6.21 vs 6.20 and 6.15 vs 5.98/6.06.
- **Run 1:** 6.10/6.12 vs 5.07, and its `shown` equals `connect`, as the evidence says.

Every number in §4 holds within 0.02 rt and 2.6 ms (it uses the upper median).

**Mutants (10):** 8 killed (hash ignored, another host, http, partial link, the port's range, fp's case, the exact link dialling, a second downloader); 2 survive (M1, N1). Node tests green: dial-link, list, view 13/13, every client/viewer, view and transport test. Comment budget ok, `check_links` 0 unresolved, no personal path. Gate: scripts/gate.sh --quick exit 0 at 1693b4b1d in this container (the WASM client, xxh3 reference and decoder vendor built here; 28 steps skipped by name: numpy, Mesa, nginx, the fetched stacks, ingest's build).

**Fixtures and limits:** code reading and node tests in a 4-core cloud container. No browser run of B1 or M2; the cell's rows only as committed (one synthetic 24-frame 512×512 study, loopback relay); no phone, no CA-issued chain.

**For the owner.** The change lets a link from the list carry the few numbers the viewer needs to start the connection, so it starts one round trip sooner. I re-did its arithmetic from the raw measurements and it holds: about one round trip saved, on every paired trial. One thing is not as the document says. If a saved link's port is out of date (the server moved), the page does not recover. It fails with a connection error rather than saying "open the series from the list again", because a refused connection is not retried. The fix is small and costs no speed: keep reading the server's address file, which arrives at the same time as the description, and check the link against it. Until then it stays on its branch for the next release; nothing for you to decide.
