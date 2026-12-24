# BBR-START-FOR-RELEASE-FIX-REVIEW: findings (2026-12-24)

Blind review of BBR-START-FOR-RELEASE-FIX (`claude/bbr-start-for-release` 3fb8b6850..3ef4c0d92, PR 785) by §Reviews of
`docs/queue-measure-2026-12-22.md`. The reviewer wrote none of the work.

1. **Nothing outside the brief** (checked): three commits, three files, four lines. `cc_trace.rs`: the test's doc drops
   "quinn's BBR enters ProbeRtt at its first batch, before it has an estimate" and the assertion reads `Startup`; the test's
   claim (a traced BBR writes the inner window and its mode) is kept. `docs/transport/design.md`: m1's theory clause, its own
   commit. `docs/lines/transport.md`: one clause. No other file of the crate changed.
2. **Claim rerun** (measured, this container): 3ef4c0d92 merged `--no-ff` onto `claude/release-v0` f893d7743 in a scratch
   tree; `cargo test -p cc-classify -p server-telemetry` green (7 and 33 passed). That tree differs from the fix row's merge
   tree 37752cad1 in `docs/lines/transport.md` alone (the line-doc commit came after it).
3. **Mutant redone** (measured): `bbr-clock-at-start` dropped from `scripts/patch_crate.sh` line 18: the test fails at
   `cc_trace.rs:268`, `left: String("ProbeRtt")`, `right: "Startup"`; 32 passed, 1 failed.
4. **CI's gate on the merge tree, every job** (read by `gh api`): run 51481551031 at 37752cad1: deploy, parts, gate
   (product), gate (lab), gate (native), all success; `gate (lab)` runs `cargo test -p cc-classify -p server-telemetry`
   (`scripts/gate.sh` line 426), the step B1 failed in. To cover the line-doc commit too, the reviewer pushed 3886b943b
   (37752cad1 merged `--no-ff` with 3ef4c0d92, no force; its tree equals the scratch tree's) to
   `claude/release-bbr-start-for-release`: run 51485119912: deploy, parts, gate (product) success; lab and native not run, by design
   (`gate.yml` line 14: a push's parts come from its diff with the push before, here `docs/lines/transport.md` alone), so
   those two parts' reading is run 51481551031's on 37752cad1, whose code and tests are the same.
5. **Simpler form** (looked for): the assertion could be dropped, but then the test would no longer show the mode column is
   written; asserting the patched mode is the least that keeps the claim, and makes the test a second check of the patch.
6. **Line doc size**: `docs/lines/transport.md` 12 214 bytes on the merge tree, under 12 288. Comment budget ok.

No blocker. No new minor.

Ready to merge: `claude/bbr-start-for-release`, 3ef4c0d92 (merge tree `claude/release-bbr-start-for-release` 3886b943b).
