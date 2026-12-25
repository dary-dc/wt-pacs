state: done
started: 2026-12-25 20:04 UTC
heartbeat: 2026-12-25 20:07 UTC
by: 7t7RfWHD
outputs: claude/link-share-or-pass, a82a0bf5a, PR 899

## Resume

2026-12-25 20:07 UTC: a82a0bf5a pushed to claude/link-share-or-pass (PR 899): B1, m1-m3 fixed; check_links 3 unresolved before and after, line doc 6405 B; next: gate --quick, then ledger.py done
2026-12-25 20:05 UTC: B1, m1-m3 checked at their tags (all hold); next: edit docs/app/evidence/link-share-or-pass.md on claude/link-share-or-pass (§The answer 1/5, §2.1, §1.1, §1.2/§2.2 BYOB, §3 a15 row, §5, owner's paragraph), one commit, push, PR 899
2026-12-25 20:04 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: one commit `a82a0bf5a` on `claude/link-share-or-pass` (draft PR 899 into `claude/app-docs-gather`), reading only, nothing run.
B1 fixed in place: Android's port is **3 + D above 64 KiB, 4 + D at or below** (derived: the inline `BigBuffer`, `big_buffer.cc:87-92`, serialised into the message, `big_buffer_mojom_traits.cc:56-59`, `array_serialization.h:144`; the renderer's `copy_from`), a floor since the inline message's crossing (ipcz) is not read; "only the message's size limit goes" corrected in place; §The answer 1, 4, 5, §2.1, §Fixtures and the owner's paragraph changed, and the one line each of `docs/app/README.md` and `docs/lines/app.md`.
m1: WebView's in-process network service now derived (`aw_main_delegate.cc:255-257`); that WebView's browser process is the app's own stays theory.
m2: iOS's BYOB read (`readMin`) +1 (`ReadableByteStreamController.cpp:324`; default reader by transfer, `:364`): control 4 + D from the document, 5 + D from a worker.
m3: §3 row for a file read under `loadFileURL:allowingReadAccessToURL:` (*WA* a15): out for the origin, counts theory.
Every line checked at the findings' tags (Chromium 162.0.8239.0, WebKit-7626.1.17.10.8): all hold. The decision's outcome does not move: shared memory (1 + D) still beats the control.
Checks: `check_links.py` 3 unresolved before and after (none in these files); the line doc 6 405 B of 12 288 on the merge with `claude/app-docs-gather`. `scripts/gate.sh --quick` stops at its prerequisites in this container (the WASM client's build missing); CI did not run.
For the owner: the review was right that the app's message channel costs one copy more than the browser's own connection for pieces of 64 KiB or less, so it only ties the browser for large pieces; shared memory is still the cheaper route, and nothing about the direction changes. Owner's decision: none.
