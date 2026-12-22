state: done
started: 2026-12-22 23:36 UTC
heartbeat: 2026-12-22 23:41 UTC
by: S2Yw5Xgt
outputs: claude/transport-names-proposal, 4aee96371, PR 688

## Resume

2026-12-22 23:40 UTC: page pushed (ccfd38e66 + line doc), draft PR 688 into claude/release-v0; next: gate --quick --no-browser, then ledger done
2026-12-22 23:38 UTC: branch claude/transport-names-proposal from release-v0 524e57ed0; read census C8 C12 M7 and code; next: write docs/client/evidence/transport-and-decode-names.md, design.md Open line, lines/client.md, draft PR into claude/release-v0
2026-12-22 23:36 UTC: claimed. Next: the brief.

## Result

Done: a proposal page, nothing built: `claude/transport-names-proposal` `4aee96371`, draft PR 688 into `claude/release-v0`;
`docs/client/evidence/transport-and-decode-names.md`, one Open item in `docs/client/design.md`, the client line's Waits.
Read at `524e57ed0` (git grep, recorded rows left out); nothing run. No item changes the transport file's name, path or keys.
1. *transport* is the file's URL and its contents (pairFetched overwrites one with the other, so viewer.js:363 spells the
   URL again): key the URL `transportFile` everywhere, one `seriesAt` in pair.js. ~14 lines, 4 files. The census' "4 → 1"
   is not reachable: the URL has five spellings in the page, two in head.js, a classic script that cannot import pair.js.
2. *transport* as the client's module key: `clientModule` would touch ~45 lines in 19 files, eight lab files, one of
   which (page-open/boot.mjs) matches the downloader's source text; a key of the documented start. Left.
3. `levels` once, beside `groupLength` in the decoder's init: 3 lines, net 0; lab-only effect: a ?opts decoder keeps levels.
4. *decode*: D cannot be `decodeFirst` (a different, derived number) nor `held` (taken in wantOrder): `heldFrames`,
   ~45 lines in 14 files, optional; renaming the lab's `decode: false` costs ~60 lines and touches the device kit.
Smallest set: items 1 and 3, about 17 lines in 6 files, no lab script, no doc, nothing a deployment sees.
Gate: stops at prerequisites here (the WASM client is not built in this container); scripts/check_links.py: the same 3 unresolved links as at the base, none new; line doc 12 281 bytes.
For the owner: the page calls both the server's address file and its contents "transport"; one name and no overwrite
is ~17 lines with the levels move; the rest is readability only. Owner: build items 1 and 3; item 4 yes or no.
