state: done
started: 2026-12-25 06:40 UTC
heartbeat: 2026-12-25 06:48 UTC
by: 8GVCMES7
outputs: claude/channels-joined, d7297b7b0, PR 868

## Resume

2026-12-25 06:47 UTC: All edits pushed d7297b7b0; line-doc size ok on merge with page-native-channels; running scripts/gate.sh --quick --brief, log to docs/queue/CHANNELS-JOINED-FIX/gate.log; then done
2026-12-25 06:46 UTC: B1-B4, M1-M5 pushed 516d7c73f; next: check order unchanged, line doc, scratch merge + line-doc size, gate, draft PR state, done
2026-12-25 06:44 UTC: B1-B4, M1-M3 pushed 18bf54936; next M4 (NC Metal r16Unorm, pins C3/C15/C17, attach cost), M5 (RBC N-co)
2026-12-25 06:43 UTC: B1-B4, M1 pushed 00562823e; next M2 Skia R16, M3 Godot, M4 NC, M5 N-co
2026-12-25 06:42 UTC: B1-B4 pushed f3eba89b1; next M1-M5 (EW JIT, WS Skia R16/Godot, NC Metal/pins/attach, RBC N-co)
2026-12-25 06:42 UTC: B1-B3 pushed on claude/channels-joined ead3014d0; next B4 (XP JavaScriptReplyProxy @UiThread), then M1-M5
2026-12-25 06:40 UTC: Claimed; brief's own plan; editing claude/channels-joined (PR 868) B1-B4, M1-M5 in docs/app/evidence/{routes-by-channel,routes-wide-search,channels-native-code,channels-cross-platform,engine-without-web-view}.md
2026-12-25 06:40 UTC: claimed. Next: the brief.

## Result

Done 12-25 on `claude/channels-joined` (PR 868, draft into `claude/page-native-channels`), commits ead3014d0..d7297b7b0: B1–B4 and M1–M5 of `docs/queue/CHANNELS-JOINED-REVIEW/findings.md` corrected in place, each correction marked with its date, its source fetched again 2026-12-25 (*read*/*source*; nothing run or measured).
B1: Valdi's `<custom-view>` takes a `UIView` or `View` (`docs/docs/native-customviews.md` l.5, quoted); only a GPU surface in it is unread; the owner's decision now reads "whether a Metal or Surface view in a Valdi `<custom-view>` is read next".
B2: Skip's `ComposeView` quoted (skip.dev skip-ui); RBC's Skip condition back to WS's "if iOS is the first platform".
B3: RBC §2 quotes JNA direct mapping ("near that of custom JNI", FAQ l.190, l.194; UniFFI CHANGELOG l.300); ~10X kept for interface mapping only.
B4: XP's Capacitor cells: `JavaScriptReplyProxy` is `@UiThread` and Capacitor posts `resolve` with no hop (MessageHandler.java:97, PluginCall `resolve`, same at the pin and on main): "our thread calling in" is accepted by its code, against WebView's contract.
M1 EW: iOS JIT entitlements exist only for a browser engine's web content extension (BrowserEngineKit, S16). M2 WS: Skia has `R16UNorm`/`R16Float` red. M3 WS: LibGodot embeds, desktop only; Godot's R16 "may be unsupported on mobile". M4 NC: Metal r16Unorm "All" from Apple4; C3, C15, C17 pins fixed; attach cost "no figure found" with jni-rs's "expensive". M5: XP §8 corrected (the trial's Kotlin interface implemented in Swift, read in `lab/compose-app`); RBC's N-co cell says both.
No reordering: no corrected cell moves a route. Minors left to the file's minors row. Line-doc size step green on a scratch merge onto `claude/page-native-channels`. Gate not run past its prerequisites here: `client/transport/wasm/pkg` is not built in this container and building it fetches a tool (`docs/queue/CHANNELS-JOINED-FIX/gate.log`); its doc-link step run alone: 3 unresolved, the same 3 as before the fix; CI did not run.
For the owner, in plain words: the review found four places where our pages said "not found" or quoted the wrong number although the sources said otherwise. Valdi and Skip both document how to put a native view of ours inside their screens, so the open question is narrower: whether our GPU drawing view works in that slot. The Android binding we would use is cheaper than the page said. One web-shell claim about threads was wrong, which only weakens a route already out of the front. Nothing changes in the recommended order.
Owner's decision (unchanged but reworded): whether a Metal or Surface view in a Valdi `<custom-view>` is read next.
