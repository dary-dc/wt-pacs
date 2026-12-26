# DEPLOY-CANDIDATE-REVIEW (2026-12-26, blind)

Reviewed: `claude/release-next` at `1a5f523243b4f87f1013ac2853f1e0a3dcb445a9` (draft PR 1021 into `claude/release-v0`), the work of
DEPLOY-CANDIDATE (`by: De2zSC4b`), PEER-ACK-TEST-UNDER-DEFAULT (`JbTbSdV9`) and DEPLOY-CANDIDATE-AGAIN (`f7k3KpLx`); this session wrote none of it.

## History
`f85ee6319`, `50aacdd88` and `origin/claude/release-v0` are ancestors of the tip; the old tip `19b9465fa` is an ancestor of
`f85ee6319` (a fast-forward). First parent from gather 13: `501e042fd` (the only merge), `6bbd26c74`, `1a5f52324`. Author and committer `dary-dc` on all three.

## The merge read against its parents
`501e042fd` = `f85ee6319` + `50aacdd88`. `git merge-tree` of the two parents conflicts in exactly the three documents the message names
(`docs/defaults.md`, `docs/transport/design.md`, `docs/lines/transport.md`); `server/src/main.rs`, `transport/server.rs`, `transport/tuning.rs`
auto-merge, and the merge's tree differs from the automatic tree in those three documents only: no code was edited by hand.
* `defaults.md` `--initial-window-bytes`: gather 13's sourced form (quinn-proto lines) kept, its controllers reordered for the new default
  (12 000 under Cubic and `cubic-restart`, 240 000 under `bbr`), #959's correction dated 12-26 added; `tuning.rs:73–75` is right at the merge.
  `--max-sessions` and `--max-sessions-per-address`: gather 13's later admission text kept (half of the bound; corrected 12-25). Both sides kept.
* `transport/design.md`: Decided keeps #959's controller row, which supersedes gather 13's `bbr` row (dropping that row is right: one decision,
  one row); the initial-window row says each controller's own with the default first; the fast-link item keeps gather 13's Chrome-158 reading
  and #959's "the release's default is `cubic-restart` again"; T1 keeps #959's head and gather 13's LTE and `cubic-classify-bound` readings. Both sides kept.
* `lines/transport.md`: both sides' entries; trimmed in `6bbd26c74` to 12 285 B (release.md 12 287 B), under 12 288.
`6bbd26c74` touches the two line docs only. `1a5f52324` touches the server test and `computer-receive-cost.md` §5.5 only.

## Claims rerun
* CI on the tip, read 20:30 UTC: gate (product), (lab), (native), deploy, parts, gate-passed, and `image.yml` run 51999453563
  (`workflow_dispatch`, branch `claude/release-next`, this sha): server-tests-arm64, image amd64, image arm64, manifest — all success.
* Pulled anonymously (pull token, no credential): the joined tag is a manifest list, amd64 `sha256:a41b908c…6346`, arm64 `sha256:4042b998…df1f`;
  each platform tag's body hashes to its list entry.
* The flag, **measured** on the amd64 image's own loader (`DEPLOY-CANDIDATE/extract1.sh`, `run.sh`; one 4-core cloud container, loopback, nothing timed):
  banner `congestion=cubic-restart` by default, `congestion=bbr` under `--congestion bbr`. `deploy/BY-HAND.md` line 74 ends `--bind "$ADDR" --websocket`:
  the flag goes after it, as the Result says.
* Mutant: `tuning.rs:138` (ACK_FREQUENCY) not sent, `peer_ack_every_ten_cuts_a_quinn_client_s_acks` fails (default 1 326, at 10: 1 332 ACKs);
  restored, it passes. One cloud container, debug build, loopback.

## Findings
* **M1 (major, does not hold the deploy).** DEPLOY-CANDIDATE's brief (added 18:50, the row started 18:47) asked, "In the same branch, before the
  images", to correct `deploy/README.md`: it still says (line 935) "a JSON object of `schema` 1 to 6", while `reports.rs:130` keeps `1..=7` and
  `client/viewer/telemetry.js:3` sends `SCHEMA = 7`. Not done; DEPLOY-CANDIDATE-AGAIN's brief carried only steps 3–5. The README is not in either image,
  so the images stay valid.
* **m1 (minor, carried from DEPLOY-CANDIDATE's Result).** Still calling `bbr` the default at the tip: `docs/design/wire.md:157`,
  `docs/transport/link-conditions.md:138`, `docs/surface-census/server.md:27`.
* Simpler form looked for: none; the merge added nothing beyond the two parents.

Action: DEPLOY-CANDIDATE-DOCS and its review appended, after PEER-ACK-COUNT-WORDING-REVIEW (one row at a time on the branch, the deployed tip not moved under the deploy rows).

## Verdict
Ready to deploy: `claude/release-next`, `1a5f523243b4f87f1013ac2853f1e0a3dcb445a9` (nothing to merge: it is the branch's tip). Not merged.
Scope: history, diffs and CI read; flag and mutant on one cloud container; arm64 pulled, not run; no browser, no host, nothing timed.

For the owner, in plain words: the commit to deploy is what it claims to be — gather 13 plus the controller change, joined without any hand edit
to code, its three document conflicts resolved so that both sides' facts survive. Every CI check and both images are green, and the controller
switch works on the published image. One small thing the coordinator asked for was missed: the operator guide says the server keeps report
versions 1 to 6 when it keeps 1 to 7. It does not affect the images or the deploy; a doc-only fix is queued after the deploy.
