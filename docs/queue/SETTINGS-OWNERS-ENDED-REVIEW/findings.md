# SETTINGS-OWNERS-ENDED-REVIEW: findings (2026-12-25, blind)

Reviewed: `claude/release-gather-9` at `1e306505f` (draft PR 892 into `claude/release-v0`), against the brief, the
coordinating session's 17:20 note and the row's plan. Fixture: the tree itself, in this container; no WASM client build
here, so `scripts/gate.sh` stops at its prerequisites (as the fix row found) and its tree-only steps were run by hand
(`gate.log`). CI read, not rerun.

## Checked (measured, this container)

* **Merge `7b7239eb8`**: parents `88f4a5dce` and `9c7399ff8` (the release's tip, still its tip at 18:22). `--remerge-diff`
  shows one conflict, `docs/lines/client.md`, resolved by taking the release's line, which is the branch's line plus
  "a test's timer leak (#893)": a union, nothing lost. Nothing else in the merge differs from a clean merge.
* **After the merge** (`7b7239eb8..1e306505f`): six files only: `scripts/unset_settings.sh`, `scripts/settings-owners.txt`,
  `docs/what-the-product-runs.md` §Guard, its `guard-checks.log`, `docs/lines/client.md`, `docs/lines/release.md`.
  Nothing under `client/`, `server/`, `ingest/` or a workflow. The line-doc edits are trims; no PR or open item dropped.
* **The rule reads the tree alone**: `LEDGER` and `live_row` are gone; no reference to the ledger branch is left in the
  script or `scripts/gate.sh`. An owner passes when it has a row's form (`^[A-Z][A-Z0-9-]+$`) or is a path whose file exists.
* **Claims rerun** (each red/green as `guard-checks.log` says): green as committed; green with `--congestion` owned by
  `SIMPLIFY-NOW` (a done row); red with the owner line removed, with an empty owner, with `lab-flags`, with
  `deploy/NOPE.md`; green with `deploy/README.md§Limits`.
* **Mutants redone**: (1) any non-empty owner taken for a row: `lab-flags` goes green (caught). (2) A path owner's file
  not checked: `deploy/NOPE.md` goes green (caught). Tree restored, `git status` clean.
* **Red without the change**: `7b7239eb8`'s script and owners file on this tree, with the ledger fetched: exit 1, 14
  "not a live row" lines (SIMPLIFY-NOW's 6, UNCALLED-CODE's 8), as the brief's Found says.
* **PR 839 not in the tree**: its merge `eb40e2afb` is reverted by `9ac4bb5df`; `askDepth()`, `runGaps`, `headMs` and
  `docs/client/evidence/ask-depth-by-link.md` are absent from `client/`, `docs/ARCHITECTURE.md`, `docs/adr/` at `1e306505f`.
* **CI**: run 51822014312 (pull_request, on PR 892's merge with `9c7399ff8`): gate product, lab, native, deploy, parts,
  gate-passed all success.
* **By hand**: comment budget ok; guard exit 0; line docs within 12 288 bytes; `check_links_test.py` OK;
  `check_links.py` 3 unresolved (`docs/av1/queue.md:180`, `docs/cloud-queue.md:9`, `:230`), the same 3 on the release
  tip `9c7399ff8`: not from this change.
* **Simpler form looked for**: a dated expiry depends on the clock (turns red by itself, against the 17:20 note); taking
  the guard out of CI loses the missing-owner and missing-page checks; pages for every lab flag is more work for the same
  rule. The form chosen is the simplest that depends on the tree alone. Its cost (an ended row's claim stays green) is
  said in §Guard's *What it does not see*.

## Minors (none blocks; no fix row)

* **m1** A malformed owner (`lab-flags`, empty) prints the same line as no owner ("set by no product file, deploy file or
  owner"); the old script named the rejected owner. A reader of a red CI line looks in the owners file either way.
* **m2** Nothing checks that an owners line still names a setting the code reads: once PR 894 lands, the eight
  `RELEASE-GATHER-10` lines stay and pass unseen. Pre-existing (#858), unchanged here; the removal's reviewer should
  drop them with the settings.
* **m3** `docs/what-the-product-runs.md` §Guard's reworded paragraph has two lines well past the file's wrap; wording only.
* **m4** Pre-existing (#858): `scripts/settings-owners.txt` holds queue-row names in the product tree, which
  `CLAUDE.md` §Names keeps in the work ledger; the new rule accepts them by form. §Guard itself no longer names them.

ready to merge: claude/release-gather-9, 1e306505f
