# SIMPLIFY-BUILD-AND-DEPLOY-REVIEW: findings (2026-12-25, blind)

Reviewed: PR 905, `claude/simplify-build-and-deploy` at `bbb16a357` (11 commits on `claude/release-v0` `9c7399ff8`), against
items 30, 32, 33, 35-39 of `docs/queue/what-stays-list.md` and the brief. This session wrote none of it (the work's `by:` is
another session's). Fixtures: one cloud container (cargo 1.100.1, no wasm-pack, no container runtime started) and CI's
standard runners as read by `gh api`; nothing timed.

## Verdict

No blocker. **Ready to merge: `claude/simplify-build-and-deploy`, `bbb16a357`.** Not merged (the row's table line).

## Checked (measured: run here, unless "read")

* Each commit removes what its item says and no more: 30 the script and its mentions; 32 the tag in `image.yml` and
  `name-main-images.sh` (+ its test); 33 `VIEWS` from `web-files.sh`, `Containerfile`, `compose.yml`; 35 the mode's two lines;
  36 the feature in `server/` and `window-harness`, both locks' five crates, the gate step, the script's `-z` arms; 37 the
  feature, dependency, enum variant, three tests, the absence check's clause; 38 three members, six `COPY` lines, six
  lines in each ignore file, the lab workspace's members; 39 the gate step. The other files are their documents, corrected in place.
* No user left: `git grep` of the tree for every removed name outside `docs/`: only `lab/cc-classify/` itself (its run
  pinned to `9c7399ff8`, said) and the disk bench's arm patches, whose context now names the removed `lab-classify` lines
  (they apply at their result's commit: item 39's point). Every `claude/*` branch with `app`, `native`, `deploy` or
  `release` in its name, its own added lines: only `claude/deploy-dry-run` (2026-10-21) adds a gate step running
  `build-arm64.sh`, a branch two months stale; `claude/native-notes` (11-15) and `claude/release-safari-draws-review` name
  the crate or the tag in docs only. `lab/`'s `target-dir = "../target"` keeps `emulator_switch.sh`'s and
  `noise-ingest/run.py`'s binary paths valid.
* Builds: `cargo metadata --locked` exact on the root; `cargo test --locked -p series-server` 193 passed, under
  `lab-levers` 212, the image's dev features `-- lab_lever` 5; `cd lab && cargo test --locked -p cc-classify -p noise-ingest
  -p http3-get` green (cc-classify's 7). A bare root `cargo test --workspace` stops at `from-parser`'s missing libopenjph
  (needs `ingest/tools.sh`, as the root `Cargo.toml` says), not this change.
* Mutants redone: `-stats` back in `name-main-images.sh`: its test fails 4 checks; `client/view/store.js` dropped from
  `web-files.sh`: its test exits 1; the refusal loop given `WEB_SET=product`: exits 1.
* CI read: on `bbb16a357` gate (product, lab, native), deploy, gate-passed: success (run 51824459764, `pull_request`); the
  image workflow on `1e9c55869` (run 51823539273, `workflow_dispatch`): success; `bbb16a357` changes one doc line after it.
* Merged in a scratch tree onto the release's tip `f238db911`: one conflict, `docs/lines/release.md` only (m1);
  `scripts/gate.sh` auto-merges. On the merged tree: line docs within 12 288 bytes (`release.md` 12 278), comment budget,
  `check_links.py`, `gate-parts_test.sh`, `web-files_test.sh`, `name-main-images_test.sh` green.

## Minors (no fix row: §Rules of this file, the gathering row at the end)

* **m1.** `docs/lines/release.md` conflicts with the release's tip (both edit the *Last verified* line and *In flight*):
  take the branch's two hunks and keep the tip's gather-9 entry; the merged file is 10 bytes under the line-doc bound.
* **m2.** Words left true only before the change: `lab/cc-classify/src/lib.rs:2-3` ("`series-server --features
  lab-classify` wraps `cubic-restart` in it"); `docs/paths-inventory.md` §S9's paragraph still "keep" (the table row says
  removed) and row B4 still recommends moving `noise-ingest` to `ingest/` (it went to `lab/`'s workspace);
  `docs/surface-census/server.md:88`, `:180` (S9 "keep").
* **m3.** Simpler form: `lab/scripts/cert_chain_cells.sh`'s `bin_of` now returns `$T/bin` for every variant (inline it);
  `deploy/web-files_test.sh`'s `for bad in "WEB_SET=lab"` is a loop of one.
