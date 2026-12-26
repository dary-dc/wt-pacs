state: done
started: 2026-12-26 18:23 UTC
heartbeat: 2026-12-26 18:26 UTC
by: Xq87xuqc
outputs: claude/webf-runs-the-page 6d790cf0a, PR 1013

## Resume

2026-12-26 18:25 UTC: Page corrected at 048e79e85 on claude/webf-runs-the-page (pushed). Next: docs/lines/app.md pointer, line-doc size step merged onto claude/release-v0, result.
2026-12-26 18:24 UTC: Read: B1 holds for a link that does not dial (a dialling link is refused first at viewer.js:56-58 by URL.canParse); B2 sums 959/1004 at 230602b40, 965/1010 at the tip, recomputed; m1-m6 sources read. Next: edit docs/app/evidence/webf-runs-the-page.md on claude/webf-runs-the-page, push, check_links, line-doc size step.
2026-12-26 18:23 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/webf-runs-the-page.md` corrected in place on `claude/webf-runs-the-page` (048e79e85; line doc 6d790cf0a), commits on PR 1013. Read, nothing run.
Fixture: webf 0.24.27 from pub.dev, sha256 783b528a…4618; `strings -n 3` of arm64 `libwebf.so` and ios-arm64 `webf_bridge`, `quickjs`; client at 230602b40 (by-file.md) and 3a6d489ce (scan.py). Limit: a name absent from the strings is taken as absent (the page's method).
* B1 (*derived*): with a link that does not dial, the first throw is `ReferenceError` on `Worker` at viewer.js:59 (`View.boot()`, view/view.js:25); a dialling link is refused one step earlier, at :56-58, by `URL.canParse` (dial-link.js:64). §The answer, §4, §5 case 1, plain prose corrected, each marked "Corrected 2026-12-26".
* B2 (*read*): `canParse`, `replaceChildren`, `insertCell` absent from all three binaries; `dial-link.js`, `list.js`, `strip.js` moved to *fails*. Sums (*derived*): 959 / 1 004 at 230602b40, 965 / 1 010 at 3a6d489ce (was 1 009 / 1 254). Two §5 cases added (the three names; the study list drawn or refused).
* m1 exception quoted whole; m2 websocket.dart:94; m3 both client commits named; m4 PointerEvent in the bridge, none dispatched from Flutter, in P6; m5 cells scoped to the open package, the README quoted; m6 397 withdrawn, rule stated (2 756 one-word capitalised strings).
Checked: check_links no new unresolved (4 pre-existing); line doc 12 288 bytes on the merge onto claude/release-v0 (that merge conflicts in lab/session-survival/page.js, not this change). Gate not run: docs only. CI not read.
Plain words: the review was right on both counts. In WebF our viewer stops even earlier than the page said — when it starts its background worker, not at its random id — and three more screen files, the study list among them, use browser functions WebF lacks, so about 960 of our lines would run unchanged, not 1 000 to 1 250. The verdict stands and the gap widens: WebF ranks below our page in the phone's web view.
