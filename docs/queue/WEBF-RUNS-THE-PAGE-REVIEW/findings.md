# WEBF-RUNS-THE-PAGE-REVIEW: findings

*2026-12-26, blind (this session wrote none of the work).* Under review: `docs/app/evidence/webf-runs-the-page.md` on
`claude/webf-runs-the-page` at `3a6d489ce` (PR 1013), against its brief and plan.

**Fixture.** `webf` 0.24.27 fetched from `https://pub.dev/api/archives/webf-0.24.27.tar.gz` on 2026-12-26, sha256
`783b528a14309a8d6efbf3ce62ddbd18406aa296bb55a4e1f9fc0d3433ca4618` (the page's prefix matches). Its Dart (`lib/`, 332
files) read; `strings -n 3` of `android/jniLibs/arm64-v8a/libwebf.so` (QuickJS linked in: `JS_NewRuntime` present) and of
the `ios-arm64` `webf_bridge` and `quickjs` binaries searched. The client read at the page's fixture `230602b40` and at the
branch tip. Limit: the method is the page's own (a name absent from the binaries' strings is taken as absent), not run.

## What holds

* Every P1 to P10 cell, both phones: each name's presence or absence in both binaries is as the page says (*read*);
  `index.d.ts` (34 lines) names none of them. The Dart lines cited hold (`html/script.dart:30, 128`;
  `css/style_declaration.dart:736`; `css/keywords.dart:239` with `SAFE_AREA_INSET_*` used nowhere, nor `ENV`;
  `dom/document.dart:599`; `widget/widget_element.dart:21-22`; `widget/webf.dart:180`; `bridge/native_value.dart:277,
  316, 318`; no `Texture(` in `lib/`). An unknown input `type` falls to `createInput` (`html/form/input.dart:265`), so the
  range input is drawn as a text field, as §5 predicts. No `pointer*` event type in `dom/event.dart`.
* The licence's reading (GPL-3.0; the exception only for signed subscribers) and the README lines quoted are verbatim.
* §4's sums at its fixture: 467, 117, 425 and 245, so 1 009 and 1 254, recomputed from `by-file.md` (*derived*).

## Blockers

**B1. The viewer's entry module does not stop at `crypto`.** The page (§The answer, §4's *fails* row, §5 case 1, the
plain prose) says `viewer.js` stops at `crypto.randomUUID()`, `viewer.js:96`. Line 59, `const booted = View.boot();`, runs
first and calls `new Worker(SCRIPT, { type: "module" })` (`view/view.js:25`), with no `Worker` in either bridge: the
first throw is a `ReferenceError` on `Worker`, at line 59 (*derived*, the page's own method; the same at `230602b40` and at
the tip). Nothing between line 45 and 58 throws by the same reading (`built()` is async; `head.js` resolves `viewerLab`).
The trial would read its first case as reversed. *Fix:* the line, the reason and case 1 corrected in place.

**B2. Three files counted as running call names absent by the page's own method.** `URL.canParse`,
`Element.replaceChildren` and `HTMLTableRowElement.insertCell` are not in either binary's strings (`URL`,
`URLSearchParams`, `searchParams`, `appendChild`, `append` are) (*read*):
* `viewer/dial-link.js:64` `href` uses `URL.canParse`; `dialOf` (:43) and `checkDial` (:51) call it. Counted in *runs:
  host globals WebF gives*.
* `viewer/list.js:90` `dialPort` calls `URL.canParse` at the list's load (:106, inside its `try`), so the study list
  never draws; :109 `replaceChildren`, :111-113 `insertCell`. Counted in *runs, by its APIs (theory)*.
* `viewer/strip.js:64` `counts.replaceChildren(...)`. Counted in the same row.

Recomputed (*derived*, the page's rule, each file whole): at `230602b40`, **959** code lines run by their source (467 +
67 + 425), **1 004** with the fourth row's theory (presets 29, fullscreen 16); at the branch tip (`scan.py` rerun),
**965** and **1 010**. §5 lacks the cases that check it. *Fix:* the three files moved, the counts and the plain prose
corrected, two trial cases added (`typeof URL.canParse`, `"replaceChildren" in Element.prototype`; the list drawn or
refused).

Neither moves the verdict (below route B in the web view): it widens the gap.

## Minors (none blocks; for the gathering row)

* m1. §3 quotes the exception without its last two paragraphs. In full, after "…covered by the GNU GPL version 3.":
  > This exception is an additional permission under section 7 of the GNU General Public License,
  > version 3 ("GPLv3").
  >
  > For any parts of the software not explicitly covered by this exception, the terms of the GPL v3
  > continue to apply.
  >
  > END OF THE OPENWEBF ENTERPRISE EXCEPTION
* m2. `module/websocket.dart:93` is `:94` (`void send(String? id, String? message)`).
* m3. §4's counts are at `230602b40`; the tip's client differs by 7 lines in the counted files (`pair.js` 45→52,
  `dial-link.js` 50→51, `controller.js` 425→424): say which.
* m4. The bridge holds a `PointerEvent` class and `pointerdown`/`onpointerdown` strings: a script can make one, none
  arrives from Flutter (the Dart side dispatches `touch*`). Say so in P6 and that a bridge-side translation is not read.
* m5. README § Enterprise License: "Additional features - Access to enterprise-only features and early releases". The
  cells are the open package's: scope them so.
* m6. "397" capitalised names: the rule is not stated, so not recomputed.
