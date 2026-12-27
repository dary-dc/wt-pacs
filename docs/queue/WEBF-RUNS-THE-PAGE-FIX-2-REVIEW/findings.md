# WEBF-RUNS-THE-PAGE-FIX-2-REVIEW: findings

*2026-12-27, blind (this session wrote none of the page, its review, its fix, the fix's review or the second fix).* Under
review: `6d790cf0a..7efcfd091b` on `claude/webf-runs-the-page` (PR 1013, one commit, the page and `docs/lines/app.md`),
against `docs/queue/WEBF-RUNS-THE-PAGE-FIX-REVIEW/findings.md` B1 and n1 to n3.

**Fixture.** The client's source read at `3a6d489ce` (`client/viewer/head.js`, `client/viewer/viewer.js`,
`client/viewer/dial-link.js`, `client/view/presets.js`); `deploy/README.md:197`, `deploy/NEW-MACHINE.md:63`. Limit: read
only, nothing run in WebF; the absence of `WebTransport` in WebF is the page's P7 (strings of 0.24.27's binaries), not
re-read here.

## B1: closed (*derived*, read at `3a6d489ce`)

* `head.js:36` `const webTransport = typeof WebTransport !== "undefined";` is false in WebF, so `head.js:38`
  `const dialling = webTransport && q.has("port") && (q.get("delivery") ?? "view") === "view";` is false for every link.
* `head.js:41`: not dialling, `viewerTransport` is `viewerTransportFile`, the series' `dev-transport.json`, which names
  `wt_url` (`deploy/README.md:197` `"wt_url": "https://$DOMAIN:4433/id/…"`; `NEW-MACHINE.md:63` checks for it).
* `viewer.js:296` `dial: transport.wt_url === undefined ? dialOf(q, q.get("series"), location.hostname) : null` gives
  `null`; `dialOf` and `dial-link.js:64`'s `URL.canParse` are not reached at load.
* `viewer.js:55` `presetOf(q)` (`presets.js:19-25`) reads only `preset`, `fill`, `window` and `localStorage`: no
  dialling field (`port`, `n`, `size`, `bits`, `lossy`, `fp`) is refused there. Then `viewer.js:59` `View.boot()` throws
  on `Worker` for any link.
* The page's clause corrected in place, as `disk-access.md` §2 does: the claim, its refutation (`head.js:38`), the
  corrected claim, dated 2026-12-27.

## §5 case 1: agrees with the source

"with any link, a dialling one's `port`, `n`, `size`, `bits`, `lossy`, `fp` included, `viewer.js` throws `ReferenceError`
on `Worker` at line 59 … reversed if … a dialling link is refused naming the link": as derived above.

## Nothing else changed

The diff's hunks: §The answer's screens bullet (B1), the verdict (a rewrap, no word changed), the method (n1), §5 case 1,
the plain prose (n2), `docs/lines/app.md` (date, one clause). `dial-link.js` stays in *fails*. `check_links.py`: 4
unresolved, all elsewhere and pre-existing. The branch merges cleanly onto `claude/app-docs-gather` (`docs/lines/app.md`
12 287 bytes there). This row's line-doc commit `8e0572fef4` (12 283 bytes) changes one clause.

## Minors (none blocks)

* m1. n3 only in part: the verdict's second line is 117 characters, its third 147 (`under them is native. **It ranks
  below route B …`), still past the page's width. Wording only.
* m2. Case 1 assumes the series' transport file is served and names `wt_url`; a page whose file is missing is refused at
  `viewer.js:49` (`refused: … answered 404`) before `:59`. A deployment fixture, not a link; the trial should name its
  server.

**Ready to merge: `claude/webf-runs-the-page`, `8e0572fef4`.**
