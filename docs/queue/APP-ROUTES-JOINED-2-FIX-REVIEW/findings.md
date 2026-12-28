# APP-ROUTES-JOINED-2-FIX-REVIEW: findings (2026-12-28)

Reviewed blind: `claude/app-routes-joined-2-fix` at `750239f4b6` (PR 1096, draft, into `claude/app-routes-joined-2` at `4fc5afbd29`, its merge base).

Checks, measured in this container:
* Diff to the joined tip: `lab/loopback-relay/src/lib.rs.orig` deleted (443 lines) and one line added to `docs/lines/app.md`; nothing else.
* The deleted file is byte-identical to `lib.rs` in merge `29899bbb42`'s first parent: the patch backup B1 named. No file on the joined tip names it (`git grep lib.rs.orig` empty).
* `git ls-files '*.orig' '*.rej'` on the fix tip: empty.
* `cargo test` in `lab/loopback-relay` at the fix tip: 4 of 4 pass (built without the file, so nothing compiled from it).
* No file the kit builds from changed: a `.orig` is not a Rust module, nothing `include_str!`s it, and the other change is a line doc.
* `docs/lines/app.md` 12 272 bytes (the gate's limit 12 288); comment budget passes.
* Three commits, author and committer as CLAUDE.md names, no trailers.

Not run: `scripts/gate.sh --quick --no-browser` stops at its prerequisites (the WASM client is not built: no `wasm-pack` here); log `gate.log` beside this file. CI does not run on a PR into this branch.

Minor: m1, the line-doc line is outside "the one deletion" in the brief's words, but the procedure's step 7 asks for it; accepted.
Simpler form: none; the change is a single `git rm`.

No blocker. ready to merge: claude/app-routes-joined-2-fix, 750239f4b6
