# WASTE-TRANSPORT-LINE-DOC-TRIM-REVIEW: findings

Blind (this session wrote none of the work), 2026-12-22, of `claude/waste-transport` at `dab7b1743` against its parent
`5fde34b7a`, PR 631. No run: the brief decides nothing and measures nothing. No blocker.

## What was checked, against the brief's plan

* **The diff.** One file, `docs/lines/transport.md`: four PR rows out (#589, #604, #609, #619), the head names them and
  `git show 5fde34b7a:docs/lines/transport.md`, #631's state cell moved (the procedure's step 7). Nothing else changed.
* **Size** (*measured*, `wc -c`): 12 643 bytes at `5fde34b7a`, 11 385 at `dab7b1743`, 903 under 12 288. The gate's own
  line-doc loop (`scripts/gate.sh` line 89), run on both trees: fails at the parent ("transport.md is 12643 bytes, over
  12 288"), passes at the fix. That failing parent is the step's mutant.
* **Links**: `scripts/check_links.py` on both trees, the same 3 unresolved before and after (`docs/av1/queue.md:180`,
  `docs/cloud-queue.md:9`, `:230`); 2 links fewer checked, the two pointers to `port-only-change.md` in the removed rows,
  whose target is still linked from `docs/transport/design.md`'s evidence.
* **Each removed entry finished** (`gh api` 2026-12-22 18:30 UTC; `git merge-base --is-ancestor`): #589, #604, #619
  merged into `claude/release-v0` 15:23 UTC with #623 (`822bfd511`, merged); every one of the four heads (`cb9cb82ca`,
  `401704b4d`, `517c43bc9`, `1a0b0fecf`) is an ancestor of `origin/claude/release-v0`.
* **Oldest finished first**: the rows left (#391, #403, #473) are open drafts awaiting the owner, unfinished; nothing
  finished was left in for a newer row.
* **Simpler form**: one more row out would not have been needed; fewer would have left under ~400 bytes of room. The
  choice is the brief's.

## Minors (no fix row: each is tracked elsewhere or is wording in the ledger)

* **m1**: #604's removed cell carried "the dev image's build still owed". That is not finished: `image.yml` failed on
  `claude/release-v0` at `822bfd511`, `55da266aa` and `524e57ed0` (`gh api` actions runs). It is the release's image,
  tracked by IMAGE-PUSH-RETRY in `docs/queue-measure-2026-12-22.md`, and telemetry is the client line's subject
  (`docs/lines/README.md`), so the transport file was the wrong home for it; nothing to restore here.
* **m2**: PR #609 is still open on GitHub (base `claude/server-port-change-window-review`), its head in the release by
  #623; it is now in no line doc's PR table. The coordinator closes it, or a line doc names it.
* **m3**: the trim's Result says the 3 unresolved links are "all in docs/cloud-queue.md"; one is `docs/av1/queue.md:180`.

## Gate

`scripts/gate.sh --quick --no-browser` stops at its prerequisites in this container
(`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; `gate.log` here). No CI check ran on `dab7b1743`
(`gate.yml` fires on `claude/release-*`, not this branch). The two repo steps this docs change touches, rerun by hand
above, pass.

## Verdict

Ready to merge: `claude/waste-transport`, the commit this review's line-doc update lands at (named in the status file),
whose only change over `dab7b1743` is #631's state cell in `docs/lines/transport.md`.
