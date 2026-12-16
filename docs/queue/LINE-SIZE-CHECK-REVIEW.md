state: blocked
started: 2026-12-16T03:31Z
heartbeat: 2026-12-16T03:44Z
by: QNEswPTN
outputs: none merged; findings here. Reviewed claude/line-size-check 5bf65482e (PR 540, draft) on claude/release-v0 458c6c1c3
## Resume
Review done, no blocker in the change. Not merged: the row's merge needs the gate green on the merged tree, and the
new step fails there. Unblocks when PR 539 is merged into claude/release-v0 and docs/lines/client.md is at most
12 288 bytes; then: merge claude/line-size-check --no-ff into claude/release-v0, run the step (and the gate where the
WASM client is built), push. No row trims client.md yet.
## Result
* Blind, against the brief (N4 of `docs/design/worker-usage.md` on claude/worker-usage: "a size check per line file of
  about 12 KB"; the brief: over 12 288 bytes fails, naming the file and its size). The diff is 6 lines: one gate step
  after the comment budget, one paragraph in `docs/lines/README.md`. Correct as written; `run` exits the gate on a
  non-zero step (gate.sh l.47-58); the step is not skipped by `--quick`.
* Measured, the step's command alone, on a fixture of the five oversize line docs cut to exactly 12 288 bytes: passes
  (exit 0, "line docs within 12 288 bytes"); client.md at 12 289 fails naming "docs/lines/client.md is 12289 bytes".
  Mutated: limit raised to 20 000 passes the 12 289 file; `>` made `>=` fails the 12 288 files. Both caught.
* Merged tree (458c6c1c3 + 5bf65482e, trial merge, not pushed): the step fails on client.md 14 905, codecs.md 23 922,
  plan.md 29 225, release.md 65 265, transport.md 28 296. With claude/line-docs-release-review 5779699b6 (PR 539's
  fix) merged on top, clean: client.md 14 905 alone. The author's note holds.
* `check_links.py` and `comment_budget.sh` pass on the merged tree. Full gate not run: it stops at its prerequisites
  here (no built WASM client); the author had the same limit.
* m1 (minor): the step has no test of its own beyond this mutation; the gate's other checks keep theirs in *_test.py.
  Not a blocker at 3 lines.
* Fixtures: the line docs of claude/release-v0 458c6c1c3 and claude/line-docs-release-review 5779699b6; byte counts
  by `wc -c`; nothing on the lab host.

For the owner, in plain words: the size check is right and small, and it catches what it should. It is not merged,
because the row may merge only with the gate green, and today it would turn the release branch red: four line docs
wait on PR 539, and client.md, even after its rewrite, is 2.6 KB over. Two things unblock it: PR 539 merged, and
client.md trimmed by someone. That trim has no row yet; the coordinator should queue one.
