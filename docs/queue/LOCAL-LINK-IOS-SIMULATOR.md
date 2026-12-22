state: done
started: 2026-12-22 00:12 UTC
heartbeat: 2026-12-22 01:41 UTC
by: ybJ7FLMe
outputs: claude/local-link-ios 8d6648d3d, PR 616

## Resume

2026-12-22 01:17 UTC: d5f5e1215: counted run in flight; gate log at 9f3b5ca1b (local --quick stops on missing WASM transport build; gate.yml does not run on this branch). Next: rows, Results, line doc, draft PR.
2026-12-22 01:07 UTC: d5f5e1215: pilot 2 (50937221163) read: scheme-page checks clean (i1 R: secure, own COOP/COEP read back, crossOriginIsolated false, DataCloneError; i1c R both arms; i3, i3-localnet, i5 E), https checks CA fault; CA fixed. Counted run at d5f5e1215 in flight. Next: rows to docs/native/evidence/ios-shell/rows-d5f5e1215.jsonl, Results, line doc, draft PR into claude/release-v0.
2026-12-22 00:54 UTC: f9d93890e: run 50937221163 (3 rounds) in flight. Next: download artifact ios-shell-rows, commit to docs/native/evidence/ios-shell/rows-f9d93890e.jsonl, verdict.py, Results + plain words, line doc, draft PR into claude/release-v0.
2026-12-22 00:40 UTC: f9d93890e: pilot 50933844998 (6e92df3bf) read: i3/i5 as E, i1 crossOriginIsolated false + DataCloneError on scheme page, https TLS -1200 (harness); harness fixed (CA anchor, diagnostics), run 2 in flight. Next: if clean, it is the counted run; commit rows to docs/native/evidence/ios-shell/, write Results + plain words, draft PR into claude/release-v0.
2026-12-22 00:19 UTC: 00:45 6e92df3bf: page docs/native/evidence/ios-shell.md (pre-registered) + probe lab/devices/ios-shell-probe + workflow pushed; first CI run in flight. Next: read run (gh api runs?branch=claude/local-link-ios), fix harness if needed, count, commit rows to docs/native/evidence/ios-shell/.
2026-12-22 00:13 UTC: 00:30 branch claude/local-link-ios at aac822f7e: pilot workflow (lists Xcode, simulators) pushed, accepted. Next: theory page (Apple docs per check), probe app, then counted run.
2026-12-22 00:12 UTC: claimed. Next: the brief.

## Result

Done. The iOS checks of app-shell-options.md §9.4 ran on a macOS runner's iPhone 16 simulator, iOS 18.6 and 26.2: counted run 50941651719 at d5f5e1215 (page pushed before it at 6e92df3bf, two pilots disclosed), 54 rows, 3 rounds, one outcome per check throughout, no timeout.
Measured (behaviour only): i3 E: the app-scheme page opens ws://127.0.0.1 and echoes 64 KiB and 4 MiB exactly, with and without NSAllowsLocalNetworking. i5 E: a scheme response is read piece by piece. i1b, i2 and i4 E.
i1 R: the app-scheme page is a secure context with COOP and COEP, yet crossOriginIsolated is false, and posting shared WebAssembly.Memory to a worker throws DataCloneError. i1c R in both arms: no dav1d thread starts, with or without the global defined (the glue's pool posts fail).
Meaning (derived): on iOS the app-served page gets the loopback relay but no shared memory; the https page gets shared memory but no relay. The design stands with the client's isolation guard relaxed and single-threaded decoders only.
Not claimed: speed, memory, background behaviour, network change, a device (Apple: simulators "don’t replicate the performance or features of a physical device").
Gate: local --quick stops at a container prerequisite (the WASM transport build); gate.yml does not run on this branch. No product file changed.
Outputs: docs/native/evidence/ios-shell.md, lab/devices/ios-shell-probe/, .github/workflows/ios-shell-probe.yml; draft PR 616 into claude/release-v0.
Owner's decision: whether the client's start-up check may drop its isolation requirement inside an iOS app, accepting single-threaded decoding there.
