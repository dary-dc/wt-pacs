state: done
started: 2026-12-26 08:24 UTC
heartbeat: 2026-12-26 08:32 UTC
by: PC1qhmPn
outputs: claude/quiet-wifi-native-keeps-asks 22b319786, draft PR 978 into claude/reconnect-move-by-case

## Resume

2026-12-26 08:29 UTC: Code f09564b24, docs+line doc pushed; mutants 3/3 killed. Next: gate (--brief --log /tmp/wt-ledger/docs/queue/QUIET-WIFI-NATIVE-KEEPS-ASKS/gate.log), scratch merge onto claude/reconnect-move-by-case for line-doc size, draft PR into it, done.
2026-12-26 08:28 UTC: f09564b24 on claude/quiet-wifi-native-keeps-asks: TRIES/GaveUp gone, spacing in redial(), 4 tests changed, green. Next: mutants (GaveUp restored = base code with new tests; no spacing; no reset at a frame), evidence correction in docs/native/evidence/shared-switch-parts.md, line doc, gate, draft PR into claude/reconnect-move-by-case.
2026-12-26 08:24 UTC: claimed. Next: the brief.

## Result

Done. `client/native/src/redial.rs` no longer fails owed asks after six dials: `TRIES`, the count and `Outcome::GaveUp` are removed (form 1, the page's). A re-dial on the default network starts no sooner than 1 s after the last began, until a frame arrives; the system's word dials at once.
By reading: `retry_at` spaced only a failed dial or bind; a session closing before a frame, a failed write and a failed send re-dialled at once, bounded only by the count, so the page's spacing was needed and is in.
Tests (loopback, behaviour only, no emulator or phone run): twelve refused dials fail no ask and the dial that opens answers an ask and a fill's run; eight silent accepted sessions re-dialled at least 1 s apart, the ask answered on the ninth; the spacing waived by a frame and the system's word. Mutants killed: GaveUp restored (base code: 3 tests fail), spacing removed (2), its reset at a frame removed (1); five reruns green.
On a truly dead network the frames stay pending and a dial starts each second; only the caller's own limit (the switch client's 120 s) ends the wait.
Docs corrected in place: docs/native/evidence/first-version.md rule 5, shared-switch-parts.md §6; line doc within size after a scratch merge.
Gate: stopped at its prerequisites here (the WASM client unbuilt; building it installs tools); cargo test of client/native and lab/switch-client and the comment budget green. CI did not run.
Fixtures: us_cine_smoke (3 frames), loopback relay; no timing claim beyond test spacing.
For the owner, in plain words: the app's network part used to give up on the pictures it was fetching after six failed reconnects, exactly as the web page did on a Wi-Fi that silently stopped carrying. It now keeps trying, once a second, and the pictures arrive as soon as any network carries again.
