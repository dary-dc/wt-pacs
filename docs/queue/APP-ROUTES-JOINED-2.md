state: done
started: 2026-12-28 14:32 UTC
heartbeat: 2026-12-28 15:34 UTC
by: PkecFuAg
outputs: claude/app-routes-joined-2 4fc5afbd2, PR 1094 (draft into claude/app-docs-gather); kit run 52317762382 at 6406546b0

## Resume

2026-12-28 15:17 UTC: 15:17 kit run 52317762382 sitting still running; waiting.
2026-12-28 15:06 UTC: 15:06 PR 1094; kit run 52317762382 built, sitting in progress. Next: its rows into docs/app/evidence/links-on-a-phone/dry-run-52317762382/, APK sums, done.
2026-12-28 14:47 UTC: 14:47 draft PR 1094 into claude/app-docs-gather at 9997bf093. Waiting on kit run 52317762382 at 6406546b0. Next: read its rows (12/12, 4/4 exact and proved), commit rows under docs/app/evidence/links-on-a-phone/, APK sums in the Result, done.
2026-12-28 14:46 UTC: 14:46 docs corrected, line doc rewritten (9997bf093); fix row IPHONE-SHELL-RELAY-KEY appended. Waiting on kit run 52317762382 at 6406546b0 (gh api repos/dary-dc/wt-pacs/actions/runs/52317762382). Next: read its rows (12/12, 4/4), commit them, PR into claude/app-docs-gather, done.
2026-12-28 14:42 UTC: 16:55 kit workflow route-a-phone-kit-2-joined run 52317762382 at 6406546b0 (in progress); gate --quick running. Next: read the run (12/12, 4/4), pages, line doc, fix row for iOS relay key, draft PR into claude/app-docs-gather.
2026-12-28 14:41 UTC: 16:45 all 19 tips merged on claude/app-routes-joined-2 c9849a9d3 (pushed). Next: checks (gate --quick), pages per brief, line doc rewrite, kit workflow at the tip + dry run, iOS relay-key fix row.
2026-12-28 14:40 UTC: 16:20 merged through 1085 (relay changes of 1084/1085 ported main.rs->lib.rs, tested, mutated). Found: iOS lab Shell dials the relay without the launch key lib.rs now demands (fix row owed). Next: 1092, 1093, 1083, 1086; pages; kit + dry run.
2026-12-28 14:37 UTC: 15:40 merged through 1078 + the crossing test (carrier 24/24; mutant: reset keeping held places fails it) on claude/app-routes-joined-2. Next: 1080, 1084, 1085, 1092, 1093, 1083, 1086 --no-ff; pages; kit route-a-phone-kit-2 + dry run.
2026-12-28 14:34 UTC: 15:05 merged 1067,1068,1070,1072,1073,1074,1076,1082,1079 on claude/app-routes-joined-2 (pushed). Next: 1077+1078, 1080+1084+1085+1092+1093, 1083+1086; then ring/hold crossing test; pages; kit + dry run.
2026-12-28 14:33 UTC: 14:45 branch claude/app-routes-joined-2 from claude/app-docs-gather; merged 1067, 1068. Next: merge 1070, 1072, 1073, 1074, 1076+1082+1079, 1077+1078, 1080+1084+1085+1092+1093, 1083+1086 --no-ff; then the ring/hold crossing test; pages; kit build + dry run.
2026-12-28 14:32 UTC: claimed. Next: the brief.

## Result

Done 12-28: `claude/app-routes-joined-2` (from `claude/app-docs-gather`), draft PR 1094 into it; only documents changed after the kit's commit `6406546b0`. All 19 tips merged `--no-ff` at their reviewed commits (none moved): 1067, 1068, 1070 (holds 1069), 1072, 1073, 1074, 1076 (holds 966) + 1082 + 1079, 1077 + 1078, 1080 + 1084 + 1085 + 1092 + 1093, 1083 + 1086. Left out: 1090, 1071.
Conflicts, both sides kept: README's link table and §Results, six evidence pages, the shell's give-back (1078's life check with 1076's `optInt`), the lab app's visits. Unforeseen: 1076 brought the relay as a library, so 1084's and 1085's relay changes (written in `main.rs`) were carried into `lib.rs` with 1085's three tests; mutated (whole-envelope patch applied: the three fail).
The crossing: new carrier test `a_reset_ring_tells_full_only_for_the_new_lifes_places`; mutated (a reset keeping the dead life's places fails it, the old reset tests pass). The page's held count is per gift, so it dies with its page.
Pages corrected in place: the S23 route-A cost was a debug build of the app, so 1.05 at the fill's end is no verdict (README, `decision.md`, `routes-compared.md`); the named buffer's two-round 0.89/0.92 × superseded by six rounds' 1.29 × at its sources; scroll and cine not read on a phone.
Kit `route-a-phone-kit-2` at `6406546b0`, run 52317762382 (new workflow `route-a-phone-kit-2-joined`): 12 of 12 and 4 of 4 exact and proved; `page-whole.apk` 07a1e9937db0fd3201fbbb28697b31bf187317e2985616934a747785eed21083, `page-whole-debug.apk` af0e532c0d255df14d6ff99a27b8f29d6f618affd9f17e3005fa924d2de22c6e. Fixtures: one API 36 emulator round, behaviour only.
Checks: carrier 24/24, relay 4/4, TS client tests and `session.js` pin, server-telemetry 37/37, readers' tests, comment budget, links (same 3 unresolved as the base), line doc 12 216 B. Not run: `gate.sh --quick` stopped at prerequisites (no wasm-pack), so the transport contract did not run; CI's gate does not run on a PR into this branch.
Found: the iOS lab shell dials the joined relay without its launch key (read): IPHONE-SHELL-RELAY-KEY and its review appended.
In plain words: every reviewed app branch is now one branch, and the phone kit built from it passed its rehearsal on an emulator; the phone should run exactly the two APKs whose sums are above. Two things to know: the earlier "about Chrome's processor" figure came from a slower debug build, so it is not a verdict yet; and the iPhone lab rig needs a small fix before it can run against this branch.
