state: done
started: 2026-12-24 23:05 UTC
heartbeat: 2026-12-24 23:11 UTC
by: 7AqvTXoF
outputs: claude/app-features-by-route, a1f558f34, PR 838

## Resume

2026-12-24 23:10 UTC: 12-24 23:55: page corrected at b24ed4d32 (C1-C5; bcd.txt regenerated). Next: line doc, scratch-merge onto claude/app-options and gate's line-doc size step, PR 838 body, done.
2026-12-24 23:06 UTC: 12-24 23:20: findings verified against client/ at 2b7610d05; BCD 8.1.14 recomputed (bcd.txt same). Next: edit docs/app/evidence/features-by-route.md on claude/app-features-by-route (B1 floor 119, B2, M1, m1-m4), add rows to bcd.py, regenerate bcd.txt.
2026-12-24 23:05 UTC: claimed. Next: the brief.

## Result

Done. `docs/app/evidence/features-by-route.md` corrected in place on `claude/app-features-by-route` `b24ed4d32` (line doc `a1f558f34`), PR 838 body updated; each change dated and marked C1–C5.
B1 (C1): the Android WebView floor is 119, set by `Promise.withResolvers` at the viewer's start (*source*: MDN 8.1.14); n35 lists the built-ins with their files and first versions; `bcd.py` +18 rows, `bcd.txt` regenerated (the old rows unchanged, recomputed). Also found: a BYOB reader's `{min}` (140, iOS `false`), under the lab's `readMin` only.
B2 (C2): n2 on I-net and I-app "partly" (runners' stall *measured*; VS's 20 s step bound would not see a 15 s stall, *derived*; a device not known); n34 (context lost/restored) added to §1 and §3; §In short and §6 item 11.
M1 (C3): `prefer-software` in n6, n7, §6 item 1. m1 to m3 (C5), README line.
m4 (C4), new: WebKit's own preferences file disables WebGL, OPFS, IndexedDB, WebCodecs AV1 and WebTransport in Lockdown Mode (*source*, WebKit main `2136abd80`); app web views follow the device by default (*source*, Apple). Shipped iOS not run (*theory*); WebAssembly there not known.
Fixtures: reading only; MDN 8.1.14; Safari 27.2 on GitHub macOS runners (virtual GPUs); no device.
Gate: not runnable here (`--quick --no-browser` stops at prerequisites: the WASM client's build missing); line docs within size on the merge onto `claude/app-options`; comment budget ok. A row name (the probe's) stands in §6 from before; left for the minors round.
For the owner: the page now says our viewer needs Android's web view 119 or newer, that on Apple's engine the drawing is the open risk (it freezes on the test Macs, a real iPhone not checked), and that an iPhone in Lockdown Mode would show no picture in any app that keeps our page.
