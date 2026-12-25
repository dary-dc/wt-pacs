state: done
started: 2026-12-25 20:42 UTC
heartbeat: 2026-12-25 20:45 UTC
by: iKmpPidG
outputs: claude/features-native-routes, ddbddd48a + bb8af91f6, PR 888 (draft, not merged)

## Resume

2026-12-25 20:43 UTC: page fixed at ddbddd48a on claude/features-native-routes (PR 888); next: line doc, gate, done
2026-12-25 20:42 UTC: claimed. Next: the brief.

## Result

B1 closed on `claude/features-native-routes` at `ddbddd48a` (line doc `bb8af91f6`), draft PR 888, not merged.
`docs/app/evidence/features-native-routes.md`: §What every route shares now owes two pieces (the series named on the raw connection, noticing a change). "A loss longer than one dial" is moved to a paragraph of its own, owed only in Cu and B. It quotes, *read* at `851d5130c`, `view.rs` `redialling`'s `dial_bounded(url, hash, &Windows::default(), held).await?` (called by `window.rs` 415) and the painter's `dial(url, cert, &Windows::default()).await?` at `3b24e66a2`. Against them it sets `sessions`'s `Ok(s) => break s` / `tokio::time::sleep(RETRY).await` (`RETRY` 500 ms, no limit), which the compose, rn and flutter cores spawn; the Swift core is the Compose core at `1c84df7b6`. A and Cv: depends on the part not yet written (*theory*).
Closing table: the shared pieces are about 30 lines, not 40; B ≈ 350 (340 + 8), Cu ≈ 540 (530 + 8); Cn "as B's plan", unchanged at 530. §Nothing to fix names the defect as owed only in Cu and B; §For the owner says two small things, plus the retry only where the window's Rust or the painter is the core.
Checks: `check_links.py` gives 3 unresolved, the same 3 as the base (exit 1 on both). `scripts/gate.sh --quick` stopped at its prerequisites: the WASM client is not built, and building it would install binaryen and wasm-bindgen, which a worker may not do (log: `docs/queue/FEATURES-NATIVE-ROUTES-FIX/gate.log`). CI did not run on PR 888 (no check runs on `bb8af91f6`). The change is docs only. m1 to m3 are left for the row that gathers minors.
Fixtures and limits: wording only, read against code at the three commits named; nothing run.

For the owner, in plain words: the page said every app route still had to learn to keep retrying when the network stays away. The code the app trials use already retries every half second with no limit. Only the desktop window's code and the painter under the page give up after one try. The page now says so, and the extra work for those two routes is about 8 lines each.
