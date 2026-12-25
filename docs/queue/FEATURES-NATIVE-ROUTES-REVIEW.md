state: done
started: 2026-12-25 17:26 UTC
heartbeat: 2026-12-25 17:30 UTC
by: A6rtmjgP
outputs: docs/queue/FEATURES-NATIVE-ROUTES-REVIEW/findings.md (ada0b3152); reviewed claude/features-native-routes dfe0cfb66, PR 888, not merged

## Resume

2026-12-25 17:27 UTC: 22 R cells opened in client/native at 851d5130c; running cargo test (no decode) then decode if ingest builds. Next: findings.md in docs/queue/FEATURES-NATIVE-ROUTES-REVIEW/
2026-12-25 17:26 UTC: claimed; reviewing claude/features-native-routes dfe0cfb66 (PR 888). Next: read the page, open 20 'ours has it' cells in client/native, run its tests
2026-12-25 17:26 UTC: claimed. Next: the brief.

## Result

Done, blind review of `claude/features-native-routes` dfe0cfb66 (PR 888), not merged: `docs/queue/FEATURES-NATIVE-ROUTES-REVIEW/findings.md`.
22 cells of "our Rust has it" opened in `client/native` at 851d5130c: each holds at the file and symbol named.
Run: `cargo test` (default features) 17 passed, 1 ignored; a mutant of `cache.rs` `get` (no removal of a failing entry) fails its test. Not run: the `decode` feature's tests (AV1 digests, `view.rs`), whose libdecode build needs meson, absent here and not installed per the procedure.
B1 (blocks): "a loss longer than one dial" is listed as owed by every route and in the owner's paragraph, but `view.rs` `sessions`, which every app trial's core runs (Compose, RN, Flutter, Swift via the Compose core), already retries every 500 ms while frames are wanted; only the window's `redialling` and B's painter dial once. FEATURES-NATIVE-ROUTES-FIX and its review appended.
Minors m1 to m3 (a 2 s abort timer behind "make-before-break", where `min(3, cores)` lives, `pair.js`'s 62 lines) for the row that gathers minors.
No line doc changed: the review has no branch of its own.
For the owner: the page's claims about our Rust are right but one: apps on the trials' core already keep retrying a lost network; only the desktop window and the paint-under-page trial give up after one try.
