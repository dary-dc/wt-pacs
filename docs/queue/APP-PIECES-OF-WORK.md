state: done
started: 2026-12-26 17:11 UTC
heartbeat: 2026-12-26 17:21 UTC
by: CDZk8chR
outputs: claude/app-pieces-of-work 4c7e3ec9c, PR 1005

## Resume

2026-12-26 17:17 UTC: docs done at 4c7e3ec9c; next: gate --quick --no-browser, PR into claude/app-docs-gather, done
2026-12-26 17:17 UTC: pieces-of-work.md pushed a7657b40d; next: correct features-native-routes.md table in place, README pointer, docs/lines/app.md, size check, PR
2026-12-26 17:14 UTC: m1-m5 closed at 9ae207fe1 on claude/app-pieces-of-work; next: write docs/app/evidence/pieces-of-work.md (page drawn, A, B in full, C over our Rust, complete rewrite), correct features-native-routes.md table
2026-12-26 17:12 UTC: claimed; branch claude/app-pieces-of-work from origin/claude/app-docs-gather 863b412e6 (local); next: read client/ workers and messages, write docs/app/evidence/pieces-of-work.md
2026-12-26 17:11 UTC: claimed. Next: the brief.

## Result

Done, read only. `docs/app/evidence/pieces-of-work.md` on `claude/app-pieces-of-work` 4c7e3ec9c, draft PR 1005 into `claude/app-docs-gather`.
It draws today's page: its four threads, which module owns each state, and every message with how often it comes, its order and what happens on a restart. It then gives A, B in full (from the form-B-whole trial at d42b8d2a0), C over our Rust and a complete rewrite (theory only). For each it marks every piece kept, replaced, new or doubled, lists each channel both ways and the build, signing and tests added, and has a standing-cost table: which viewer change is made in how many places and languages.
Finding (derived): A is the only app route in which a viewer change is made once. B, C and D double the planner, the store, the paint (GLSL and WGSL, kept equal), the decoder glue, the cache, the survival rules and the wire for as long as the browser ships. B adds its message contract. B's trial had to learn five reconnect rules the browser already had.
features-native-routes.md corrected in place: B's count is only what is added to client/native (about 3 300 lines that already hold a transport, decoders, painter, store and plan). PR 997's minors m1 to m5 closed.
Fixtures and limits: one 56-frame dbts_a1 series (B also its AV1 view). One Android 16 emulator and iOS 18.6 and 26.2 simulators, behaviour only. No phone and no time. The renderer's death and D were run nowhere.
Nothing to fix from it: the unhandled cases it names (renderer killed, B's Rust thread lost) are in lab trials of routes not chosen, and are owed by whichever is built.
Gate --quick --no-browser --parts lab OK, 190 s. Line-doc size checked by hand. CI did not run.
Plain words: A keeps one viewer. B, C and D each make a second viewer under the first and keep both equal for good. The old line counts did not show that.
