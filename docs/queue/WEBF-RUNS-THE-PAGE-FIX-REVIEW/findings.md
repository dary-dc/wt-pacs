# WEBF-RUNS-THE-PAGE-FIX-REVIEW: findings

*2026-12-27, blind (this session wrote neither the page, its review nor its fix).* Under review: the fix of
`docs/app/evidence/webf-runs-the-page.md`, `3a6d489ce..6d790cf0a` on `claude/webf-runs-the-page` (PR 1013, three
commits, two files: the page and `docs/lines/app.md`), against `docs/queue/WEBF-RUNS-THE-PAGE-REVIEW/findings.md`.

**Fixture.** `webf` 0.24.27 fetched again from `https://pub.dev/api/archives/webf-0.24.27.tar.gz`, sha256
`783b528a14309a8d6efbf3ce62ddbd18406aa296bb55a4e1f9fc0d3433ca4618` (the page's). `strings -n 3` (GNU 2.42) of
`android/jniLibs/arm64-v8a/libwebf.so`, `ios-arm64` `webf_bridge` and `quickjs`, each name searched as a whole word. The
client read at `230602b40` and `3a6d489ce`; `scan.py` rerun at `3a6d489ce`. Limit: the page's method (a name absent from
the strings is taken as absent); nothing run in WebF.

## What holds

* **B1's main claim** (*derived*): `viewer.js:59` `View.boot()` reaches `new Worker` (`view/view.js:25`); no standalone
  `Worker` string in either bridge (only `JS Worker`, a thread's label). The 15 modules `viewer.js` imports, transitively,
  run nothing at their top level that is absent (`new URL(…, import.meta.url)`, `TextEncoder`, `performance` are present
  or called later); `viewer.js:16-58` call only present names (`URLSearchParams`, `matchMedia`, `classList`, `append`,
  `querySelector`; `built()` is async; `head.js` sets `viewerLab` and `viewerTransport`, `Object.hasOwn` in QuickJS).
* **B2** (*read*): `canParse`, `replaceChildren`, `insertCell` have 0 hits in all three binaries (`URL`,
  `URLSearchParams`, `appendChild`, `append` are present). `list.js:90` (`dialPort`, called at `:106` inside the load's
  `try`), `:109-113`; `strip.js:64`; `dial-link.js:64` (`:62` at `230602b40`).
* **Counts** (*derived*): at `230602b40` from `by-file.md`, 467 + 67 + 425 = **959**, + 29 + 16 = **1 004**; at
  `3a6d489ce` from `scan.py`, the counted files sum 1 122 with `list.js` (112), so **1 010** and **965**. As the page says.
* **m1** the exception's last three paragraphs now quoted, verbatim to `LICENSE:525-531`. **m2** `module/websocket.dart:94`
  is `void send(String? id, String? message) {`. **m3** both client commits named. **m4** P6 now says a `PointerEvent`
  class and `pointerdown`/`onpointerdown` are in the bridge (1 hit each, arm64 and iOS), none arrives from Flutter, a
  bridge translation not read. **m5** README line 269 quoted (its bold and check mark dropped), the cells scoped to the
  open package. **m6** the rule stated; 2 756 recomputed — as **distinct** strings (`sort -u`); with repeats, 3 835.
* Nothing else of the page changed: the diff's hunks are §The answer's screens bullet and verdict line, the source note,
  the method, P6, P7, §3's quote, §4, §5's three rows, the plain prose. `check_links.py`: 4 unresolved, all elsewhere
  and pre-existing. `docs/lines/app.md` is 12 288 bytes merged onto `claude/app-docs-gather` (clean merge) and onto
  `claude/release-v0` (that merge conflicts in five client and lab files, not this change): at the limit, not over.

## Blocker

**B1. The fix's new clause on a dialling link is false.** §The answer now says "a dialling link is refused one step
earlier, at `:56`, where `URL.canParse` is missing (`dial-link.js:64`)", and §5 case 1 is narrowed to "with a link that
does not dial" on that ground. In WebF no link dials (*derived*, the viewer's source at both commits):
`head.js:36` `const webTransport = typeof WebTransport !== "undefined";` is false (no `WebTransport` in either bridge,
P7), so `head.js:38` `const dialling = webTransport && q.has("port") && …` is false and `viewerTransport` is the transport
file, which names `wt_url` (the server writes it: `deploy/README.md:197`, `check_equivalence.sh:62`). Then
`viewer.js:296` `dial: transport.wt_url === undefined ? dialOf(…) : null` gives `null`, `dialOf` never runs and
`URL.canParse` is not reached at load. Every link, a dialling link's fields included, throws first at `:59` on `Worker`.
The trial (WEBF-RUNS-THE-PAGE-TRIAL, which waits on this review for case 1) would find a dialling link reversed against
§The answer. *Fix:* the clause corrected in place (the claim, what refutes it, the corrected claim); case 1 for any link,
or a case added: a link with `port`, `n`, `size`, `bits`, `lossy`, `fp` throws on `Worker` at `:59`, reversed if it is
refused naming the link. `dial-link.js` stays in *fails* by §4's whole-file rule (`href` calls `URL.canParse`).

## Minors (none blocks; for the gathering row)

* n1. The method's "number 2 756" is the distinct count; say "distinct" (3 835 with repeats).
* n2. The plain prose's "(I first said …)" reads as a person; the page's other corrections are marked "*Corrected
  2026-12-26*". Wording only.
* n3. The verdict line added `URL.canParse`, `replaceChildren` and runs past the page's line width. Wording only.
