# LAB-TOOLS-GATHER-REVIEW: findings

Blind review of `claude/lab-tools` `20fbb0c42` (draft PR 601 into `claude/release-v0`) against LAB-TOOLS-GATHER's brief
(`docs/queue-measure-2026-12-22.md`) and §Reviews. The reviewer wrote none of the work. 2026-12-22, a cloud container.

## Checked

* **Parents** (measured, `git log --first-parent`): seven `--no-ff` merges from the release's tip `aa8e4958e` (still its tip),
  in the brief's order, each second parent the brief's commit: 45954012a, 41066cd87, c31d7bc7e, a684cfa5a, 8e88798cf, 3687932f5,
  349dd3fed. Each matches its review's status file (MIGRATION-DOCS-INTO-RELEASE-FIX-REVIEW, NETWORK-CHANGE-SPLIT-TOOLS-FIX-2-REVIEW,
  PHONE-SPLIT-DRIVER-FIX-REVIEW, PHONE-VIEWER-DRIVER-FIX-REVIEW, H3-PHONE-CELL-BUILD-FIX-REVIEW, NATIVE-MIGRATION-CLI-FIX-2-REVIEW,
  LOCAL-LINK-PROBE-FIX-REVIEW); 586 was reviewed at `5ef59f0dc`, and `5ef59f0dc..8e88798cf` is one reviewer's commit adding 3 lines
  to `docs/lines/transport.md` only.
* **Conflicts** (`git show --remerge-diff` of each merge; one redone by hand, `e305829c4` + `c31d7bc7e`, same two conflicts):
  592 none; 583 `lab/session-survival/README.md`, both sections kept; 590 `page.js` (one comment, both words kept) and
  `transport.md` (both rows); 591, 585, 584 line docs only, both sides kept.
* **PR 586's merge `8a059af28`** (53 conflicting files), checked by file sets, not by reading:
  every file the merge changes against the release side is one of the 62 files PR 586's own 62 non-merge commits touch, and
  every one of those 62 is changed; 58 of them are exactly PR 586's version; the other four (`scripts/gate.sh`,
  `docs/design/lab-host.md`, `lab/session-survival/README.md`, `docs/lines/transport.md`) were changed on both sides and keep every
  line PR 586 added, but for `transport.md` (m1). The 15 files PR 586 changed only through its inner merges are the release's:
  13 were changed there only by commits already in the release; `page.js`'s PR 586 version is a release ancestor's
  (`b64dff9eb`); `path.rs` differs from the release's in formatting and one doc comment's wording only.
* **Scope** (measured): outside `lab/`, `docs/`, `scripts/gate.sh` the branch changes `server/src/transport/server.rs` (PR 592's
  only such file) and `client/transport/{consumer,downloader}.js`, `downloader.test.mjs` (PR 583's), nothing else.
* **The re-dial budget**: `client/transport/downloader.js` at `20fbb0c42` is blob `a9f3c2e2`, the same as at `56f32614f` and
  `41066cd87`; PR 590's page loads it through `lab/session-survival/worker.js` (`import "/client/transport/downloader.js"`).
* **Tests rerun here**, at `20fbb0c42`: 12 suites pass (`downloader`, `consumer`, `h3-ask`, `h3`, `fetch-range` .test.mjs;
  `collector`, `phone_net`, `h3` (host), `h3_read`, `viewer_cells`, `handover`, `switches` _test.py); `cd lab && cargo test --locked
  -p switch-client`: 16 passed. CI gate run 50936764426 at `20fbb0c42`: gate and deploy jobs success; its log shows the seven test
  lines the 586 merge carried into `scripts/gate.sh` running and passing.
* **Mutants of my own**, 5 of 5 killed: `fetch-range.js`'s `Content-Range` end bound dropped; `downloader.js`'s idle re-dial
  giving the budget back removed; its `networkChange === "redial"` dial removed; `handover.py`'s GET-before-the-switch `<` made
  `<=`; its move window's upper bound dropped.
* **After the merges**: `3e309a124` and `20fbb0c42` trim two line docs and rewrite two bare paths, no code. No open PR number dropped
  from a line doc by the gather (release.md loses 564 and 571, both merged, in PR 592's reviewed commits).
* **The simpler form**: none found; seven merges and three doc commits is the brief's shape.

## Findings

No blocker.

* **m1 (minor)**: the brief says both sides kept in every conflict; `8a059af28` keeps the release's `docs/lines/transport.md` with
  PR 586's row and owed run, dropping PR 586's ~60 lines of the HTTP/3 line's in-flight history (12-10 to 12-21). The merge
  commit says so; the file sits at 12 265 B of the 12 288 B the gate allows, the history is review narrative the line doc's
  rule (`CLAUDE.md` §Docs) keeps out, and its results live in `docs/transport/evidence/h3-fetch.md` (merged, linked). Not fixed.
* **m2 (minor, as reviewed)**: three of the gathered tools' checks are not in the gate: `lab/session-survival/switches_test.py`,
  `cargo test -p switch-client` (a member of `lab/`'s workspace, absent from the gate's `lab && cargo test` line) and the probe's
  `smoke.mjs`; none was in its own PR's gate. The build later runs name is protected only by those rows' reruns.
* **n1**: `docs/lines/release.md`'s PR 592 entry still says "its merging review owed"; MIGRATION-DOCS-INTO-RELEASE-FIX-REVIEW is done.

Not run here: `switch-client`'s `cells.sh` and `emulate.sh` (root, network namespaces), the probe's Android build and smoke
(Playwright, an emulator), the full gate (no `wasm-pack` in this container; CI's run read instead).
