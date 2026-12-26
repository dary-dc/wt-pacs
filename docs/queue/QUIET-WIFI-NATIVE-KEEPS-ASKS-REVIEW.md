state: done
started: 2026-12-26 08:34 UTC
heartbeat: 2026-12-26 08:39 UTC
by: xka7V9pC
outputs: docs/queue/QUIET-WIFI-NATIVE-KEEPS-ASKS-REVIEW/findings.md at c1563dd48; PR 978 reviewed at 22b319786; ready to merge, not merged

## Plan
Decided: review of PR 978 (`claude/quiet-wifi-native-keeps-asks` 22b319786 over `claude/reconnect-move-by-case` e7ea56ac5), blind, not merged.
1. Read the diff against the brief's form (1): TRIES/tries/GaveUp gone, `Retry` dials while owed, spacing question answered.
2. Rerun `cargo test` in client/native and lab/switch-client.
3. Mutants redone: GaveUp restored (base redial.rs with the new tests), spacing removed, spacing reset at a frame removed; each must fail a test.
4. Nothing outside the brief changed (lab/switch-client/src/native.rs line; docs corrected in place); simpler form looked for.
5. Comment budget; gate as far as the container goes, CI read.
Ends "ready to merge: branch, commit" or fix rows appended to the queue file.

## Resume

2026-12-26 08:36 UTC: 2026-12-26 08:36 UTC: diff read; client/native tests green (31). Next: switch-client tests, mutants (GaveUp restored = base redial.rs + new tests; spacing removed; reset at frame removed), findings, ledger.py done.
2026-12-26 08:34 UTC: claimed. Next: the brief.

## Result

Done, no blocker: ready to merge: claude/quiet-wifi-native-keeps-asks, 22b319786 (PR 978 into claude/reconnect-move-by-case, base e7ea56ac5 unmoved); not merged, as the row says.
Form (1) as the brief asked: TRIES, tries and GaveUp gone; re-dials 1 s apart until a frame, the system's word at once. The spacing's need confirmed by reading: closed, write and send errors re-dialled at once before, bounded only by the count.
Rerun here (loopback, us_cine_smoke, 3 frames): client/native 31 passed, lab/switch-client 31 passed, redial tests green 3 more times.
Mutants redone: GaveUp restored fails 3 tests, the brief's among them ("an owed ask was dropped"); spacing removed 2; its reset at a frame removed 1; a new one, the deferral without hang-up, 1.
Nothing outside the brief changed (one lab row line for the removed variant, docs corrected in place). No simpler form found.
Gate stops at its prerequisites here (WASM client unbuilt; building installs tools); comment budget ok; no CI run on the commit; no emulator run.
Minor m1-m4 (a fill never cleared, pre-existing; the result's "each second" holds for refused dials only; one stale table word; 1 s at most after a refusal) in docs/queue/QUIET-WIFI-NATIVE-KEEPS-ASKS-REVIEW/findings.md. Line doc not touched: the row has no branch of its own.
For the owner, in plain words: the fix that stops the app's network part giving up on pictures after six failed reconnects does what it says. Its tests fail when the old give-up is put back, and nothing else changed. It can be merged.
