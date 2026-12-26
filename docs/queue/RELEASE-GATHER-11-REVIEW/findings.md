# RELEASE-GATHER-11-REVIEW: findings (2026-12-26, blind)

Reviewed: PR 972, `claude/release-gather-11` `26597eb66`, into `claude/release-v0` `2c2fc1849` (still the release's tip). This session wrote none of it.
Fixtures: one cloud container, git 2.43.0, node 22.24.0, the repository's Rust toolchain; nothing timed; no daemon started.

## 1. Each PR's tree is the commit its review named (read, git and `gh api`)

The first-parent chain from `2c2fc1849` holds 11 merges and one non-merge commit (`26597eb66`, line docs only). Each merge's second parent:

| PR | second parent | named ready by | PR head now |
|---|---|---|---|
| 905 | `bbb16a357` | SIMPLIFY-BUILD-AND-DEPLOY-REVIEW | same |
| 911 | `849cca0fb` | DECODER-THREADS-OUT-FIX-2-REVIEW | same |
| 915 | `b3362d04d` | INITIAL-WINDOW-WORDS-UNDER-BBR-REVIEW | same |
| 903 | `24f4441d7` | PAGE-FAILURES-SHOWN-FIX-2-REVIEW | same |
| 844 | `273c00677` | KEPT-RELAY-AT-LAUNCH-REVIEW | same |
| 913 | `a81df4d24` | PHONE-CHROME-BY-PACKAGE-REVIEW | same |
| 914 | `0863c6284` | PHONE-CHROME-BY-PACKAGE-FIX-REVIEW | same |
| 902 | `1c6651116` | ADOPTED-GAIN-OR-TRADE-REVIEW | same |
| 918 | `30180ecd3` | ADMISSION-PER-ADDRESS-WHEN-CROWDED-FIX-REVIEW | same |
| 919 | `3c7ab972d` | JUMPS-THAT-WAIT-FIX-REVIEW | same |
| 946 | `4ced36228` | SERVER-TEST-PORT-PAIR-REVIEW | same |

Each status file is `state: done` and its Result names that branch and commit ready to merge; DONE.log shows no later review of any of them.

## 2. Each merge against its parents (read)

Each merge re-made with `git merge-tree --write-tree <first> <second>`; the files where the committed merge differs from that tree are its hand resolutions:
905: `docs/defaults.md`, `server/README.md` (the release's removed stall flags and 905's removed `cubic-classify`, both kept), `docs/lines/release.md`.
911, 902: `docs/lines/client.md`. 915: none. 914: `docs/lines/app.md`. 918: `docs/defaults.md` (918's admission rows over the release's, the initial-window pointer moved to `tuning.rs:64–66` after 905). 946: `docs/lines/transport.md`.
903: the imports of `viewer.js` and `screen.test.mjs` are the union of both sides (checked name by name); `downloader.test.mjs`'s closing line is both sides' union except `start on need`, whose test the release no longer has (no `startOnNeed` at `2c2fc1849` or the tip): right.
844, 913: `lab/viewer-shell/serve.sh`'s header comment, one wording kept; `docs/lines/app.md`.
919: `view.js`'s doc line and `viewer.js`'s events hold both `step` and `restored`. Every resolution is the union each side meant.

## 3. Nothing the brief leaves out is in the tree (git)

916, 917, 924, 935, 936, 939, 941, 950: no head is an ancestor of `26597eb66`; none of their 24 added files is in the tree; no file they modify equals their head's.
839 stays reverted (`9ac4bb5df`). `--hold-sessions` is in `server/src/main.rs` and `lab_levers.rs`. The default controller is still `Bbr` (`tuning.rs`, `#[default]`), only the lab's `CubicClassify` removed (905). No list on the wire: `docs/WIRE.md` changes only the admission bound (918); `reports.rs` takes visit-report schema 7 (919).

## 4. A test red without its change (measured, this container)

918: with `crowded &&` removed from `admission.rs` on the merged tree, `cargo test admission` fails 2 of 7 (`under_half_of_the_bound_in_all_one_address_is_not_bounded`, `the_defaults_admit_128_from_one_address_and_256_in_all`); restored, the server's whole `cargo test` passes (197 + 10, 4 ignored).
The client tests of every file a resolution touched pass on the tip: `downloader`, `cache`, `screen`, `view`, `controller`, `telemetry` and the rest of `client/view*/` (node, exit 0).

## 5. CI (read, `gh api`)

Run 51913797410 (`pull_request`, PR 972) on `26597eb66`: deploy, parts, gate (product), gate (lab), gate (native), gate-passed all success. `scripts/gate.sh` was not run here (the gathering row's log shows it stops at the WASM prerequisite in such a container).

## Minor and nit (no fix row)

* n1: `26597eb66` trims `docs/lines/release.md`'s gather-7 entry, dropping "owed: the ruleset, the owner's" and "786, which needs #773". 786 is closed; the ruleset is owned by `docs/deploy/design.md` and `docs/deploy/evidence/main-by-pr.md`. Nothing lost. Line docs at most 12 281 bytes.
* n2: 915's merge message names no change (`Merge PR 915 (claude/initial-window-words, b3362d04d)`). Cosmetic.

**Ready to merge: claude/release-gather-11, 26597eb66.** Not merged.
