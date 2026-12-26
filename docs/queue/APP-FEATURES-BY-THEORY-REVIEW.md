state: done
started: 2026-12-26 17:41 UTC
heartbeat: 2026-12-26 17:46 UTC
by: u4hoyNoi
outputs: claude/work-ledger docs/queue/APP-FEATURES-BY-THEORY-REVIEW/findings.md; reviewed claude/app-features-by-theory f3249bc90, PR 1007

## Plan

Blind review of PR 1007 (`claude/app-features-by-theory` at `f3249bc90`) against its brief. Decided by: (1) twenty cells drawn by a seeded random
draw from the full table, each read against its cited source (fetched where the network allows; a source not reachable said so);
(2) every "no" cell opened at its source; (3) no cell resting on our code or a trial (grep for `client/`, trial pages, commits as a
cell's source); (4) every feature of the release's viewer (`client/viewer`, `client/view`, `client/transport` at the release's tip) has
its row; (5) the seven in-place corrections to `features-native-routes.md` read; (6) line-doc size on the merged tree. A wrong cell
that moves a direction is a blocker with a fix row and its review; wording is a minor. Ends "ready to merge: branch, commit" or fix rows.

## Resume

2026-12-26 17:42 UTC: 2026-12-26 17:42 UTC: plan pushed; reading PR 1007 at f3249bc90; next: BCD 8.1.14 check of MDN cells, every no at its source, 20 seeded cells, feature coverage vs client at 2c2fc1849
2026-12-26 17:41 UTC: claimed. Next: the brief.

## Result

Done: ready to merge: claude/app-features-by-theory, f3249bc90 (PR 1007 into `claude/app-docs-gather`); not merged. Blind, reading only.
Checked: all sixteen MDN cells against `@mdn/browser-compat-data` 8.1.14 (every version as quoted); every "no" at its source (WebKit `UnifiedWebPreferences.yaml`, `WKScriptMessage.body`, `HttpEngine`, Android's formats, RN AppState and Slider, Valdi); twenty cells by a seeded draw over 251 (`draw.py`), each quote found verbatim but one; no cell rests on our code or a trial; every control of the release's viewer (`2c2fc1849`) has its row.
Blockers: none; no wrong cell moves a route's verdict.
Minors m1 to m7 for the gathering row (findings.md): the iOS message-port "no" cites the page-to-app direction, the app-to-page one (`callAsyncJavaScript`, the same six types) agrees; RN and MAUI rotation and MAUI full screen cite pages that do not hold them; one Slint quote not verbatim; one cell leans on our own page; network-change reaction already ships but is filed as an app's addition; iPhone full screen's two readings; the Result's "seven" against six listed.
Merged tree: line docs within 12 288 bytes; links 4 unresolved, the same 4 as the base. Gate not run (docs only); CI did not run.
Problems found: none in the product; the page's minors are wording and sources, gathered as the file's rules ask, no fix row.
For the owner: the table is sound. Where it says a way to build the app cannot do something, the platform's own documents say so; where it says "possible if", the condition is the documented one. A few cells point at the wrong page or overstate an absence, and none of those changes which way of building the app can do what.
