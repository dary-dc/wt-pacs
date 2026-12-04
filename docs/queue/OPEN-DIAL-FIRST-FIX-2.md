state: done
started: 2026-12-04 14:48 UTC
heartbeat: 2026-12-04 15:10 UTC
by: 5LeC2iKp
outputs: claude/open-dial-first b48ad085a (from fefcdee25: 059ce7ee5 the parsed-URL check and its tests, cd2c7e378 the stale-port check in the gate, b48ad085a the dial URL as the browser spells it, N3, docs); draft PR 491 body updated; for the next release, not merged
## Resume
Done 2026-12-04 15:10 UTC. Next: OPEN-DIAL-FIRST-FIX-2-REVIEW (a session that wrote none of it; the second round).
Since (2026-12-04 15:10 UTC): scripts/gate.sh --quick exit 0 at b48ad085a, 30 steps skipped by name.
Since (2026-12-04 15:03 UTC): the gate restarted at b48ad085a (the earlier run was cut by a checkout during it; the tree is unchanged).
Since (2026-12-04 15:02 UTC): the WASM client built, OpenJPH and xxh3 vendor fetched here; scripts/gate.sh --quick running at b48ad085a (the stale-port step passed in an earlier, timed-out run). Next: PR 491 body, the result.
Since (2026-12-04 14:49 UTC): N1-N3 and the dial URL written as the browser spells it at b48ad085a (claude/open-dial-first). Running: scripts/gate.sh --quick at b48ad085a. Next: the PR 491 body, the result.
Since (2026-12-04 14:48 UTC): B1 fixed at 059ce7ee5 (checkDial compares new URL(..).href; tests from the list's link for host, host:443, capital host; malformed refused; 4 of 5 mutants killed, the survivor lowercases the path too, equivalent while the id is hex); M1 at the next commit (stale-port.mjs in the gate, run 2; viewer.js mutant killed). Next: N1-N3, gate --quick, PR 491 body.
Claimed 14:48 UTC. Next: read docs/queue/OPEN-DIAL-FIRST-FIX-REVIEW.md B1, M1, N1-N3; fix on claude/open-dial-first (parsed-URL compare in checkDial, tests first and mutated; stale-port browser check into the gate); gate --quick; update PR 491.

## Result

**B1 fixed.** `checkDial` compares the link's URL and the transport file's `wt_url` as parsed URLs (`new URL(..).href`); a `wt_url` that is no URL is refused by name. `dialOf` now writes the URL as the browser spells it (`https://host/id/..` for port 443), so a dialling link and an ordinary link file kept frames under one directory. **Tests first** (`dial-link.test.mjs`): from the list's `trustedPort` through `dialFields`, `dialOf` and `checkDial` for `host`, `host:443`, `Host` and `HOST:4433`; the first failed before the fix (*measured*, node). **Mutants**: the string compare back, origin-only, path-only, text-lowercased, the dial URL unnormalised: 5 killed; one survivor (the whole URL lowercased, path included) is equivalent while the id's hex is lowercase.
**M1**: `lab/page-open/stale-port.mjs` is a gate browser step; the `viewer.js` mutant handing `{ wt_url: dial.url }` to `checkDial` fails it (*measured*, headless Chromium).
**N1, N2** corrected in place in `open-dial-first.md` §1 (a stale port files apart, an orphan directory; the silent port at 4.3 s, not re-dialled). A new bullet names the text compare and its fix.
**N3**: the transport file's promise has a handler on a dialling link: a malformed link with the file answering 404 left `pageerror … answered 404` before, none after (*measured*, scratch probe, headless Chromium).
Gate: `scripts/gate.sh --quick` exit 0 at `b48ad085a`, 30 steps skipped by name (nginx, numpy, Mesa, the fetched stacks, ingest's build, Firefox).
**Fixtures and limits**: node unit tests; headless Chromium on loopback with no series server, one synthetic 24-frame 512x512 AV1 view's metadata and its transport file, no frames served. No phone, no real network, no CA-issued chain, no host actually on port 443, no timed run (the dial's order is unchanged: *theory*, nothing new awaited before it).

**For the owner.** The second review found that the page compared the link's server address with the server's address file as plain text, so two spellings of the same address, such as with and without the standard port 443 or with a capital letter, were taken as different and every link from the list would have been refused on such a server. The page now reads both as addresses before comparing, and writes its own address in the browser's standard form, so one series keeps one store of frames on the device. The browser check that a stale link is refused by name now runs in the gate, so breaking it fails the gate. Two documentation lines were corrected: a link to an old port does not wipe the series' stored frames (it only leaves an unused folder behind), and the timing of a silent port was stated wrongly. Nothing for you to decide.
