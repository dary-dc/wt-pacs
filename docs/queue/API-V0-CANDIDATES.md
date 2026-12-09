state: blocked
started: 2026-12-09 12:06 UTC
heartbeat: 2026-12-09 12:09 UTC
by: xpjv1P7C
outputs: claude/api-v0-candidates d0b95fcbf from claude/release-v0 5ae01d87e (docs/design/api-v0.md §4 *Candidates from the owner's reading*, §8, the plain words; docs/lines/client.md); draft PR 513 into claude/release-v0 (the branch the gather merges into; the sibling rows opened none); not merged

## Resume
2026-12-09 16:18 UTC: blocked by API-V0-CANDIDATES-FIX-REVIEW (the second review round): its B2 open, H2's "first" is taken by `decodeFirst` (the keep-ahead's decode part) though the page says it is free. The owner's: accept with one line naming it, or one more fix round.

Done 2026-12-09 12:09 UTC. Next: API-V0-CANDIDATES-REVIEW (blind, a session other than xpjv1P7C), then API-V0-GATHER.

## Result

Code read at `claude/release-v0` `5ae01d87e`; nothing built, nothing run (labels: **read** for the code, **theory** where said).

* **E, one way to start a downloader**: the view's downloader is started and dialled by the page (`View.dial`), the exact one
  by the view worker (`DownloaderClient.connect` without `dialled`); six Worker-and-link lines written twice in `view.js`.
  E0 keep, E1 one private maker (nothing moves), E2 one page-side start (moves the exact dial one hop earlier, theory a tie,
  so timed by `firstExactMs` and boot stamps interleaved). Recommended **E1**.
* **F, the first want on the page**: the page computes it with the controller's `wantFrom` and `memoryWindow`; it already
  differs from the controller's in two of four shapes (`?window=v0`: none sent; `?delivery=level`: the wholes `n + i`
  missing), and `store.link` re-sends (read, not run). F1 `View.dial` asks one controller function; F2 trades the overlap,
  ruled out. Recommended **F1** with a test that the dial's want equals the controller's first want.
* **G, the wrap twice**: each has its own caller (the page reads `view.current` at once; the cine's clock counts without
  end and only the controller's wrap loops it). Recommended **G0, keep**.
* **H, "fill" four ways**: the wire's fill (the glossary's one entry), the page's mode, the downloader's decode priority
  (`queue.fill`), the `fill` command (gone with D1). Recommended **H1**: the priority renamed `head`/`rest`, a glossary row
  for the mode. Checks: `scripts/check_links.py` 0 unresolved; docs only, the rest of the gate not run.

**For the owner, in plain words.** While you read the client you noticed four things that looked doubled or muddled; each is
now written on the API page with its choices and nothing changed in the code. The two downloaders are switched on in two
different ways; tidying the repeated lines is free, but making them start the same way would move when the lossless line
dials, so it would need a timing first. The page works out which frames to ask for first using the view's own rule; for the
level delivery it gets the list slightly short and the view quietly sends the right one a moment later, so moving the rule
back into the view's module, with a test that the two agree, removes that drift. The slice number wraps around in two places,
but each place serves a different caller, so keeping both is the simple answer. And "fill" means four things; the one inside
the downloader, a priority for decoding, could be renamed so the word keeps its wire meaning and the page's mode.
