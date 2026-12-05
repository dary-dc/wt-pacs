state: done
started: 2026-12-05 21:26 UTC
heartbeat: 2026-12-05 22:04 UTC
by: aUuGTTw8
outputs: commits on claude/release-2026-12-07 (PR 494), tip 972b5fe3b: ff6323d05 and 66ee3b71b (the fix), a37c6fcfe (comment budget), 126b3c4dd and 56ea8e0f1 (open-dial-first.md section 1), 972b5fe3b (docs/lines/client.md). Rows in docs/queue/RELEASE-1207-FIX/: client-probe.mjs, client-probe.txt, mut.sh, mutants.txt, gate-972b5fe3b.txt. Not merged.
## Result
**B1 closed; m1 closed.** PR 494 waits for RELEASE-1207-FIX-REVIEW, then the owner's word.
1. **The list** (`list.js`, `trustedPort` renamed `dialPort`): a dialling link's port only where the transport file names the TypeScript client or none, besides its own host and no pinned certificate. A `CLIENT=wasm` host's list writes today's links.
2. **The check** (`checkDial(dial, meta, file, client)`, `viewer.js` passing the client the dial loaded): a file that names a client other than the one dialled with is refused by name, a link kept across a `CLIENT` switch. A file naming none passes, as before.
3. **m1**: `cacheOf` moved from `viewer.js` to `dial-link.js`, unchanged; a test that a link and a dialling link share the cache for `host:443` and a capital host.
4. **Mutants**, 5 of 5 killed by the unit tests (mutants.txt), 7fb8182a8's revert among them. One more by the probe: `viewer.js` passing no client refuses the deploy's own `ts` file (client-probe.txt).
5. **Client probe** (the review's, with the file's client as an argument; headless Chromium, no series server, *measured*): file `wasm`, dialling link: `refused: the link dials with client ts, the transport file names "wasm"`; file `ts`: dials as before (handshake fails, no server). The dialling page still asks the TypeScript module first: it cannot know the file's client before the file lands, so the stale link is refused, not redirected.
6. A tried change taken back: hoisting the check before the dial's failure (66ee3b71b) was not needed, the dial's failure surfaces only at connect, after the check.
7. **Gate whole on 972b5fe3b: GATE OK in 576 s**, 61 steps, the decoders rebuilt to the committed bytes; 9 skips by name (the ingest's build, lavapipe, the fetched stacks, Firefox and the cross-codec arm, nginx). Two earlier runs failed on the container only: Playwright 1.56.1's browser missing (linked to the container's build, as RELEASE-1207 did) and Docker Hub's 429 on the decoders' pinned base image (pulled by its digest through mirror.gcr.io).
8. Nothing timed: the change adds one comparison in the list and one in the check, on no frame's path (*theory*).
Fixtures and limits: the unit tests' synthetic metadata; the probe's one synthetic AV1 view and no series server; the gate's own series; one cloud container, loopback, headless Chromium. No deploy with `CLIENT=wasm` and a trusted certificate was run.

**For the owner, in plain words.** The release review found that the list's fast-opening links always load the default (TypeScript) client, even on a host you switched to the WASM client with CLIENT=wasm. Now the list writes those fast links only when the host uses the default client; with CLIENT=wasm you get the ordinary links, which load WASM as before. And if someone opens an old fast link after the switch, the page says so by name ("open the series from the list again") instead of silently using the wrong client. A second small gap from the review is also closed: a test now guards that both kinds of link share the device's stored frames. The full check is green. Owner decision: none; its review comes next, then "merge #494".
## Resume
Done 2026-12-05 22:04 UTC. Next: RELEASE-1207-FIX-REVIEW.
