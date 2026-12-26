state: done
started: 2026-12-26 17:17 UTC
heartbeat: 2026-12-26 17:24 UTC
by: waekgzCS
outputs: claude/shell-react-native, 0a71b65ed, PR 1006

## Resume

2026-12-26 17:23 UTC: page and line doc pushed at 0a71b65ed; next: gate --quick --brief, then draft PR into claude/app-docs-gather
2026-12-26 17:23 UTC: page pushed (6199d52df) docs/app/evidence/shell-react-native.md; next: README route A line, line doc, gate, draft PR into claude/app-docs-gather
2026-12-26 17:18 UTC: claimed; branch claude/shell-react-native from claude/app-docs-gather pushed; next: read RN docs and react-native-webview source, write docs/app/evidence/shell-react-native.md
2026-12-26 17:17 UTC: claimed. Next: the brief.

## Result

Done 12-26: `docs/app/evidence/shell-react-native.md` on `claude/shell-react-native` at 0a71b65ed, draft PR 1006 into `claude/app-docs-gather`; theory from React Native's documents (0.89, website `ae08c875ac4b`), `react-native-webview` 17.2.0 (`d6af9c17273d`) and WebKit (`3bc7b87e74f9`) read; nothing built or run.
Found (theory): React Native is on no step of a frame's way in route A: every link of `docs/app/README.md` §A runs between the web view and our Rust, past Hermes; the community web view's own link is a string ("`data` must be a string") through the JavaScript thread, not a frame link.
Found (read): on iOS `react-native-webview` builds its `WKWebViewConfiguration` inside its view and makes that view itself (`RNCWebView.mm` 91), and registers no scheme handler; a configuration is copied at the web view's creation (WebKit `WKWebView.h`), so our page's scheme needs a patch. On Android it is open (loopback page, process-wide proxy) or reachable by subclassing (scheme, port, shared memory).
Action: REACT-NATIVE-SHELL-TRIAL builds a web view component of our own (React Native's own guide builds one) and the library on Android only; §6 is its plan. No defect of ours found.
Costs (theory, sizes not measured): a second JavaScript engine, a larger app, a later first picture after a cold start, a minor version every two months with three maintained (derived: about six months each). Gives: screens beside the page in one language; the page has none today.
Gate: `--quick` stopped at prerequisites (no WASM build in the container), nothing installed; CI did not run; documents only.
In plain words: React Native would hold our page as one of its screen pieces, but it would not touch the frames: our Rust in the app talks to the page directly, as in the plain Swift and Kotlin app. So it adds weight and upgrades and gives only an easy way to write screens around the page for both phones; on the iPhone we would write our own small web view piece for it.
Owner: whether screens beside the page (sign-in, lists, settings) are wanted; without them, React Native earns nothing for route A (theory, provisional on the trial).
