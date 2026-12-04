state: done
started: 2026-12-04 01:12 UTC
heartbeat: 2026-12-04 01:45 UTC
by: dJ93eyKx
outputs: claude/release-next-fix 5744c8d26 (PR 488; fix 8d7ff7e8c and its follow-up, client/README.md 768c58fc6, docs/lines/release.md 5744c8d26); gate log RELEASE-NEXT-FIX-2/gate-5744c8d26.txt. Not merged: RELEASE-NEXT-FIX-2-REVIEW merges.
## Resume
Done. Next: RELEASE-NEXT-FIX-2-REVIEW (a session that wrote no PR 488 commit), then the owner's word on PR 487.
## Result
B2 fixed on `claude/release-next-fix` (PR 488), from b56b41ed1; the merge with `claude/release-2026-12-03` 328ddf081 is clean (merge-tree).
1. The fix: on a series with an exact one, the page sets `body.paired` when the pair settles, before the first paint is let through (`viewer.js`, in `paintAfter`); in the phone query (600 CSS px or less) `body.paired #lossless[hidden]` keeps its box, `visibility: hidden`. So the folded bar's rows are fixed before any picture, and the button coming and going with each picture's quality never moves the picture. Unpaired series and the desktop: unchanged by construction (no class; the rule is inside the query).
2. The cost (measured, the probe below): at 320 px, and at 360 to 393 px with the series link, a paired series' bar is always the taller one: picture 678 px high at 760 px viewport where it was 706 when the button was hidden; the bar no longer moves.
3. The check: `check.mjs --phones` gains, at 320 and 390 px with the series link and `paired`, the picture's height with the button hidden, shown (by style), hidden again, and the hidden button not seen (`checkVisibility`). Green on the fix.
4. Mutated: b56b41ed1's page, 706/678/706 at both widths, fails; the CSS rule removed, the same; `visibility: hidden` removed, "the hidden lossless button is seen" at both. Survives: the page never setting `paired` (the check sets it, the gate's series having no exact one).
5. Gate whole on 5744c8d26: GATE OK in 435 s, 13 skips by name (ingest build, numpy, pydicom, lavapipe, Xvfb, fetched stacks, Firefox, nginx), decoders rebuilt to the committed bytes (Docker Hub refused, pulled through mirror.gcr.io).
Fixtures and limits: the gate's three-frame grey HTJ2K series, no exact pair, so the paired state and the shown button are forced in the check; emulated phones in headless Chromium (SwiftShader) at 760 px high; no real phone, no WebKit; the desktop not re-measured; layout only, not timed (the brief).

**For the owner.** On a phone the button bar used to grow by a row whenever the *lossless* button appeared and shrink when it went, and since that button comes and goes as you scroll past slices you asked lossless, the picture jumped by about 14 px each time. Now, when a series has a lossless version, the bar keeps a place for that button from the start, empty while the button is hidden, so the bar's height and the picture never move while you scroll. The price is that on small phones (and mid-size ones showing the back-to-list link) the picture is those 28 px shorter all the time instead of only some of the time. On a laptop nothing changes. No decision is asked of you; the review merges it, then PR 487 waits for your word.
