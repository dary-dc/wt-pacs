# The `claude/release-*` copies, 2026-12-25 01:05 UTC

Read at `origin/claude/release-v0` `2b7610d05` after `git fetch --prune`. Of the 88 refs that match `claude/release-*`, one is
`claude/release-v0` itself, which leaves 87 copies. **Nothing is deleted.**

*Contained* is `git merge-base --is-ancestor <tip> claude/release-v0`, or else the branches that are not copies and whose
history holds the tip (`git branch -r --contains`, the first three). For a tip that no other branch holds, *unique
changes* counts the non-merge commits whose patch is in no commit of the release
(`git rev-list --count --cherry-pick --right-only --no-merges release...tip`). Most of those are merge previews, probes
or mutants marked "not for merge".

Totals: 53 are in the release, 17 are in a living branch, and 17 are in no other branch.

| copy | tip | date | contained | unique changes, subject |
|---|---|---|---|---|
| `claude/release-2026-12-03` | `1d02a7188` | 2026-12-04 | in claude/release-v0 |  |
| `claude/release-2026-12-04` | `abc59e2c7` | 2026-12-04 | not in the release; in claude/api-v0-d1,claude/ask-bound,claude/cert-renewal |  |
| `claude/release-2026-12-07` | `972b5fe3b` | 2026-12-05 | not in the release; in claude/cert-renewal,claude/ci-release-trigger,claude/client-calls-t |  |
| `claude/release-app-shell-phone-cell` | `1c9d52fc2` | 2026-12-25 | **in no other branch** | 44: Merge branch 'claude/app-shell-phone-cell' into HEAD |
| `claude/release-apple-versions-floor-fix` | `9086453cb` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-asks-first` | `83d56fb8c` | 2026-12-03 | in claude/release-v0 |  |
| `claude/release-bbr-start-for-release` | `3886b943b` | 2026-12-24 | **in no other branch** | 8: Merge claude/bbr-start-for-release 3ef4c0d92 (the line doc) into the merge tree |
| `claude/release-by-hand-reports-fix` | `8a184d6ea` | 2026-12-24 | **in no other branch** | 0: Merge claude/by-hand-reports into claude/reports-in-server-build (CI mirror for  |
| `claude/release-by-hand-reports-fix-review` | `e3654ac54` | 2026-12-24 | **in no other branch** | 1: Merge remote-tracking branch 'origin/claude/by-hand-reports' into HEAD |
| `claude/release-by-hand-reports-review` | `7876a9ae2` | 2026-12-24 | **in no other branch** | 0: Merge commit 'af18cf444' into HEAD |
| `claude/release-cache-write-no-copy` | `1d66170e1` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-check-windowed-series-fix-ci` | `7d4622077` | 2026-12-24 | not in the release; in claude/check-windowed-series-fix |  |
| `claude/release-ci-probe` | `0492a60ae` | 2026-12-06 | not in the release; in claude/ci-release-trigger |  |
| `claude/release-crafted-port-race` | `d278782da` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-crafted-port-race-ci` | `faeb42871` | 2026-12-23 | **in no other branch** | 1: CI read only, not for merge: docs/lines/release.md under 12 288 bytes so the gat |
| `claude/release-emulator-check` | `cf31bcd8d` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-fill-cut-cost` | `df3eadc59` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-fix-ci` | `6b9f97296` | 2026-12-01 | in claude/release-v0 |  |
| `claude/release-fix-layout` | `1bf49c180` | 2026-12-01 | in claude/release-v0 |  |
| `claude/release-fixes-review` | `014822c5e` | 2026-12-01 | in claude/release-v0 |  |
| `claude/release-g6-left-out-798` | `58bc4e0bd` | 2026-12-24 | not in the release; in claude/visit-records-switches |  |
| `claude/release-g6-left-out-805` | `d82805bef` | 2026-12-24 | not in the release; in claude/lab-stamps-out |  |
| `claude/release-gather-2` | `9b067f95b` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-gather-3` | `30c3a4c3f` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-gather-4` | `407396ba9` | 2026-12-24 | in claude/release-v0 |  |
| `claude/release-gather-4-run` | `4a752ded7` | 2026-12-24 | **in no other branch** | 36: release-gather-4-run: the direct path's rows (hold clean check, run 51470519393) |
| `claude/release-gather-5` | `a4172890d` | 2026-12-24 | in claude/release-v0 |  |
| `claude/release-gather-6` | `f177083f8` | 2026-12-24 | in claude/release-v0 |  |
| `claude/release-gather-fixes` | `4a4e1d1cd` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-gather-product` | `822bfd511` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-gather-studies` | `55da266aa` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-in-flight-on-release` | `16d3d984f` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-lab-tools` | `0e3174c89` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-label` | `982410ed6` | 2026-12-01 | in claude/release-v0 |  |
| `claude/release-line-size` | `d38be878b` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-loaded-silence-review` | `b0aea33ac` | 2026-12-24 | not in the release; in claude/native-c0-fill-moves,claude/native-first-version-phone-arm,claude/native-keep-alive-arm |  |
| `claude/release-local-link-ios` | `8d6648d3d` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-main-by-pr-checks` | `2c51990a5` | 2026-12-24 | not in the release; in claude/main-by-pr-checks |  |
| `claude/release-main-by-pr-checks-review` | `b1d647bfb` | 2026-12-24 | **in no other branch** | 12: gate.yml: parts fails on purpose, to read gate-passed with every leg skipped (sc |
| `claude/release-main-by-pr-review` | `89a5432e4` | 2026-12-24 | **in no other branch** | 8: docs/lines/release.md: within its size |
| `claude/release-migration-docs` | `53baca07f` | 2026-12-21 | in claude/release-v0 |  |
| `claude/release-migration-docs-probe` | `27068011a` | 2026-12-21 | **in no other branch** | 1: Probe only, not for merge: the three study links the gate stops at made to resol |
| `claude/release-migration-docs-review` | `45954012a` | 2026-12-21 | in claude/release-v0 |  |
| `claude/release-minor-fixes` | `bdf9ac275` | 2026-12-21 | in claude/release-v0 |  |
| `claude/release-native-shared-switch-parts` | `f35462251` | 2026-12-24 | not in the release; in claude/native-c0-fill-moves,claude/native-first-version-phone-arm,claude/native-keep-alive-arm |  |
| `claude/release-nearby-small-window-fix-review` | `a5f5c27ee` | 2026-12-24 | in claude/release-v0 |  |
| `claude/release-nearby-window-on-gather-6` | `d55cf7c38` | 2026-12-24 | not in the release; in claude/nearby-strip-design |  |
| `claude/release-network-change-split-tools` | `41066cd87` | 2026-12-21 | in claude/release-v0 |  |
| `claude/release-next` | `19b9465fa` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-next-fix` | `5744c8d26` | 2026-12-04 | in claude/release-v0 |  |
| `claude/release-old-base-audit` | `ce543bdca` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-one-server-pair` | `e9e576fbf` | 2026-12-24 | in claude/release-v0 |  |
| `claude/release-one-server-pair-mutant` | `5cc5339b4` | 2026-12-24 | **in no other branch** | 1: mutant for review: the template's /wt/<id>/ location removed (not for merge) |
| `claude/release-page-messages-trim` | `e7fc1e539` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-painter-restored-limits` | `0b9e372e2` | 2026-12-24 | in claude/release-v0 |  |
| `claude/release-painter-start-lost` | `7145610c8` | 2026-12-24 | in claude/release-v0 |  |
| `claude/release-phone-short-sitting` | `524e57ed0` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-port-378` | `0b17603d2` | 2026-12-02 | **in no other branch** | 4: docs/lines/client.md: PR 463 |
| `claude/release-port-378-merged` | `ff9e732dc` | 2026-12-02 | **in no other branch** | 4: Merge PR 463 (claude/release-port-378): one re-ask of a lost exact ask |
| `claude/release-port-change-ipv6` | `517c43bc9` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-probe-loopback` | `e51f8915c` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-readers-devices-review` | `f10a295e8` | 2026-12-24 | not in the release; in claude/readers-devices,claude/report-apple-devices |  |
| `claude/release-reconnect-cases` | `8caa3aae8` | 2026-12-24 | in claude/release-v0 |  |
| `claude/release-reconnect-silence` | `9926a3b53` | 2026-12-24 | not in the release; in claude/native-c0-fill-moves,claude/native-first-version-phone-arm,claude/native-keep-alive-arm |  |
| `claude/release-redial-fill-once-review` | `06c42fd83` | 2026-12-24 | **in no other branch** | 0: Merge claude/redial-fill-once (PR 822) onto claude/release-v0: the reviewed tree |
| `claude/release-relay-hop-cost` | `d487a748b` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-removals` | `709c30963` | 2026-12-01 | in claude/release-v0 |  |
| `claude/release-reports-behind-tunnel` | `6280cb2bf` | 2026-12-24 | in claude/release-v0 |  |
| `claude/release-review` | `f4658307e` | 2026-12-03 | in claude/release-v0 |  |
| `claude/release-safari-draws-review` | `11a2919db` | 2026-12-24 | **in no other branch** | 1: lines/release: within 12 288 bytes on the merge of the Safari check into the rel |
| `claude/release-server-bound-address` | `7145fc00b` | 2026-12-24 | not in the release; in claude/server-bound-address,claude/server-test-ports |  |
| `claude/release-server-test-ports` | `24da600da` | 2026-12-24 | not in the release; in claude/server-test-ports |  |
| `claude/release-slow-link-loaded` | `e7f5e5df7` | 2026-12-24 | not in the release; in claude/native-c0-fill-moves,claude/native-first-version-phone-arm,claude/native-keep-alive-arm |  |
| `claude/release-studies` | `f491dead8` | 2026-12-21 | in claude/release-v0 |  |
| `claude/release-summary` | `c1ed5df17` | 2026-12-17 | in claude/release-v0 |  |
| `claude/release-switch-driver-from-ready` | `5b917b0dc` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-telemetry-into-product` | `401704b4d` | 2026-12-22 | in claude/release-v0 |  |
| `claude/release-texture` | `409f8bbd1` | 2026-12-01 | in claude/release-v0 |  |
| `claude/release-url-aliases-out` | `4c3a0a486` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-visit-records-switches` | `11a9709bf` | 2026-12-24 | not in the release; in claude/visit-records-switches |  |
| `claude/release-wire-asks-trim` | `c359e3427` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-wire-asks-trim-fix` | `e78d86b0d` | 2026-12-23 | in claude/release-v0 |  |
| `claude/release-ws-controller` | `7cbe995d0` | 2026-12-23 | not in the release; in claude/ws-controller |  |
| `claude/release-ws-switch` | `e7ee656bc` | 2026-12-02 | **in no other branch** | 5: crafted.mjs: ?client=ws proven by a TCP connect on the transport file's port, no |
| `claude/release-ws-switch-merged` | `cfada6a7d` | 2026-12-02 | **in no other branch** | 5: Merge PR 464 into claude/eval-release: ?client=ws, the WebSocket transport chose |
| `claude/release-ws-switch-merged-2` | `78283ea2a` | 2026-12-02 | in claude/release-v0 |  |
| `claude/release-ws-tunnel-one-address` | `e572c9760` | 2026-12-24 | in claude/release-v0 |  |
