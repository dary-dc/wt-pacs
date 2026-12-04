state: done
started: 2026-12-04 12:26 UTC
heartbeat: 2026-12-04 12:49 UTC
by: fGGxwS1c
outputs: claude/open-dial-first fefcdee25 (from 1693b4b1d: 77d225cab code and tests, 9024f9efb browser check, fefcdee25 docs); draft PR 491 body updated; for the next release, not merged
## Resume
Done 2026-12-04 12:49 UTC. Next: OPEN-DIAL-FIRST-FIX-REVIEW (a session that wrote none of it).

## Result

**B1 fixed.** On a dialling link, `head.js` again fetches the series' transport file beside the metadata. The dial does not wait for it. Once both land, `checkDial` refuses the link by name ("open the series from the list again") when the URL it dialled is not the file's `wt_url`, or when the file pins a hash. This holds whether the old port is refused, silent or another server's. **Measured in a browser** (`lab/page-open/stale-port.mjs`, headless Chromium, no series server): a link to a refused port reads `refused: the link dials https://127.0.0.1:4999/..., the transport file names "https://127.0.0.1:4433/..."`. At `1693b4b1d` the same link read `connect: the downloader failed to start`, so the check fails there. A link to the served port with nothing listening still fails its connect. `open-dial-first.md` §1 is corrected in place.
**M1**: a test with `lossy`'s keys in another order. **N1**: the `codec` default is gone. **Mutants**: the URL check off, the hash check off, `canonical` replaced by `JSON.stringify`, and a missing `wt_url` accepted. All 4 are killed.
**M2 named, not changed**: the cache is opened before the dial, under the link's identity, so that a reopen asks nothing kept. Opening it after the check would put the dial back behind the metadata. A stale link therefore empties the series' kept frames once.
**N2 and N3** are in §4. **The cell is not rerun**: the dial still leaves first, and the file is fetched together with the metadata, as on today's link (*theory*: it lands with the metadata; not timed).
Gate: `scripts/gate.sh --quick` exit 0 at fefcdee25. 30 steps were skipped by name (nginx, numpy, Mesa, the fetched stacks, ingest's build, Firefox).
**Fixtures and limits**: node unit tests, and one browser check of the page's refusal on a synthetic 24-frame AV1 view's metadata, with no frames served. No phone, no CA-issued chain, no timed run of the fix.

**For the owner.** The review found one real problem. If a saved link pointed at a port the server no longer uses, the page showed a bare connection error instead of telling you to reopen the series from the list. The page now reads the server's address file alongside the series' description, as it already did for ordinary links, and checks the link's address against it. A stale link now gets the clear message. The connection still opens straight away, so the saved round trip should remain; this is from theory, not re-timed. One cost stays and is written down: a stale link makes the device forget the frames it kept for that series, so the next open downloads them again. Avoiding that would cost the round trip the link exists to save. Nothing for you to decide.
