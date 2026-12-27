# RELEASE-GATHER-14-REVIEW: findings (2026-12-27, blind; measured in a 4-core cloud container, Node 22, cargo debug)

Tree: `claude/release-gather-14` at `c955fdc5c` (PR 1044, draft, into `claude/release-v0`), on gather 13's `f85ee6319`.

1. Second parents (read with `git log --first-parent`): 1026 `881427310`, 1029 `886b3b60c` (= ADMISSION-CROWDED-BY-SESSIONS-FIX-REVIEW's
   "ready to merge"), 1030 `ae7a0090e`, 1034 `48fbc4c1e`, 1037 `cd98efd2e`, 1036 `4abf36d05`, 998 `453d084cb`: each the brief's.
2. Conflicts: each merge redone with `git merge-tree --write-tree` on its two parents. Four merges' trees equal the automatic ones; the other
   three differ from them only in the files merge-tree names: `docs/lines/transport.md` (1029, 998), `downloader.test.mjs` and
   `docs/lines/client.md` (1037), `docs/lines/client.md` (1036). The test-file resolution keeps both sides' tests and one closing line
   naming both: no test dropped, no default, no result changed.
3. Mutants on the joined tree, my own (srv.sh/srv.log, dl.sh/dl.log), each alone, restored after:
   S1 (1029) WebTransport `place.established()` removed: survives the four tests named for it, killed by the full lib suite
   (`one_address_is_bounded_only_once_half_of_the_bound_in_all_is_taken`, 211 pass, 1 fail). This is the reviews' "M9", which
   both 1029's review and gather 14 described as "moved after the origin check" while their script only deletes it; it is caught.
   S2 (1026) planner told there is always exact room: killed (`exact_frames_read_and_unsent_are_bounded`).
   D1, D2 (1034) closed-session guard weakened; overtaken dial adopted: killed (4 and 2 checks). D3, D4 (1037) hang timer armed on the
   second frame; never-up decoder not failed: killed (1 check each).
4. Reruns: the 30 `client/**/*.test.mjs` suites green; series-server lib baseline green in the filters above. CI run 52037761203 on
   `c955fdc5c` (pull_request): parts, deploy, gate (product, native, lab), gate-passed all success.
5. Outside the merges: four comment/doc wordings (handoff.rs, patch_crate.sh order matches WHAT, held-ack-rtt.md's median rule dated
   12-27 and matching `rounds.py`'s `median_low`), line docs. PR 959 and CHANGE-DURING-RESUME-DIAL are not ancestors.
Minor m1: the 1029 mutant's name in the two earlier logs says "moved"; it is a removal. No change asked.
Limits: loopback and Node stand-ins only; behaviour, not time; no phone; `gate.sh` not run here (no WASM build in the container), CI's is read.
