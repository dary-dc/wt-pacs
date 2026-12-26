state: done
started: 2026-12-26 07:41 UTC
heartbeat: 2026-12-26 08:12 UTC
by: J1oDvg7q
outputs: claude/controller-studies-gather, 68364e04b, draft PR 975

## Resume

2026-12-26 08:05 UTC: 11:15 waiting on CI run 51918232576 (68364e04b); result drafted; next: read CI, ledger.py done
2026-12-26 07:54 UTC: 11:00 all minors closed or answered, tip 68364e04b; local: comment budget ok, links 3 (base's), line docs within, gate stops at WASM (log on ledger); next: CI run 51918232576 on 68364e04b read to its end, then ledger.py done
2026-12-26 07:53 UTC: 10:45 939 n1-n3, 955 n1-n3 (ledger page) closed; next: 950 n1-n3 links-and-needs.md, 941 n1 controllers.py docstring, then CI, result
2026-12-26 07:52 UTC: 10:25 960 n1 n2, 935 n1-n4 closed (pushed); next: 939 n1-n3 controllers-in-code.md, 955 n1-n3, 950 n1-n3 links-and-needs.md, 941 n1 controllers.py docstring
2026-12-26 07:51 UTC: 10:05 964 m1-m3 m6 m7 closed (tests, 7 mutants fail; page), m4 m5 m8 m9 to answer; next: 960 n1 n2, 935 n1-n4, 939 n1-n3, 955 n1-n3, 950 n1-n3, 941 n1-n3
2026-12-26 07:50 UTC: 09:50 963 m1 tests (90be42281, 3 mutants fail), n1-n3 page, n4 ledger; 965 done; ledger M1-M4 done; next: 964 m1-m9 on controller-tests.md, then 960, 935, 939, 955, 950, 941
2026-12-26 07:49 UTC: 09:30 965 m1 m2 closed (8907d25b5, mutant < fails the new test); next: 963 m1 tests (on_end_acks, clone_box), n1-n4; then 964, 960, 935, 939, 955, 950, 941 pages
2026-12-26 07:48 UTC: 09:20 ledger M1-M4 on PHONE-SITTING-C.md closed (f54c4208c); next: 965 m1 README, m2 test; then pages' minors
2026-12-26 07:47 UTC: 09:00 merges + line doc pushed, draft PR 975 opened; cargo test ok (197 default, 220 lab-levers); next: minors page by page (941 n1 controllers.py docstring; 950 n1-n3; 955 n1-n3; 939 n1-n3; 935 n1-n4; 960 n1-n2; 963 m1 tests, n1-n4; 964 m1-m9; 965 m1-m2; ledger PHONE-SITTING-C M1-M4)
2026-12-26 07:46 UTC: 08:35 all ten merged (b977e22fd, pushed); each PR's added lines present at the tip (checked); minors read: 941 n1-n3, 950 n1-n3, 955 n1-n3, 939 n1-n3, 935 n1-n4, 960 n1-n2, 962 n1-n2, 963 m1-m3+n1-n4, 964 m1-m9, 965 m1-m2, ledger PHONE-SITTING-C M1-M4; next: line doc, then minors per page
2026-12-26 07:44 UTC: 08:15 merged through 963 (293f89914, pushed; 963's conflict: gather 11 (#905) removed CubicClassify/lab-classify, kept 963's CubicClassifyBound only); next: 964 624044379, 965 7fe193cac, then line doc, minors
2026-12-26 07:43 UTC: 08:00 merged 941 950 955 939 935 (8c0009069, pushed; transport.md kept ours, rewritten at end; design.md conflicts unions); next: 960 7b68ddb2f, 962, 963, 964, 965
2026-12-26 07:42 UTC: 07:50 claimed; base 26597eb66 (PR 972 not merged); next: merge 941 ac59e1f0f, 950 7aa2cd56f, 955 b7ebe7a2f, 939 212c61e99, 935 1a1f5c5be, 960 7b68ddb2f, 962 0c12a0c78, 963 75e913092, 964 624044379, 965 7fe193cac --no-ff onto claude/controller-studies-gather
2026-12-26 07:41 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26. **Draft PR 975**, `claude/controller-studies-gather` `68364e04b` into `claude/release-v0`. It sits on `claude/release-gather-11` `26597eb66` (PR 972, reviewed ready, not merged). It replaces the single PRs: 941 `ac59e1f0f`, 950 `7aa2cd56f`, 955 `b7ebe7a2f`, 939 `212c61e99`, 935 `1a1f5c5be`, 960 `7b68ddb2f`, 962 `0c12a0c78`, 963 `75e913092`, 964 `624044379`, 965 `7fe193cac`, each merged `--no-ff` at the commit its last review named. 958 and 959 are not in it. No branch was left out.
Conflicts: the line doc in every merge (rewritten as one entry, 12 284 B). `transport/design.md` in 955, 939, 962 and 963: unions. In 963, `main.rs` and `tuning.rs`: gather 11 (#905) had removed `CubicClassify` and `lab-classify`, so only 963's `CubicClassifyBound` was kept. No result changed: every line each PR adds outside the line doc is at the tip (checked by git).
Minors closed in place, dated, on the branch: 941 n1: `check()`'s claim narrowed.; 950 n1–n3: the 1.4× figure is 5G's, §5.2's 1.4–5.4× range added, the list of rate falls restored.; 939 n1–n3, 935 n1–n4 and 960 n1–n2: wording and figures from their sources.; 963 m1: `on_end_acks` and `clone_box` now tested (3 mutants fail); m3 (pointer kept); n1–n3 on the page.; 964 m1–m3, m6 and m7: one test per bound (7 mutants fail), the P cell's bytes and its wait named.; 965 m1 (in-flight can err low by one probe, ≤ 1 452 B) and m2 (100 ms gap pinned, the `<` mutant fails).
On the ledger: PHONE-SITTING-C M1–M4 (`f54c4208c`, M1 first: on mobile the quiet samples include the wake); CONTROLLER-DECISION page n1–n3; CONTROLLER-CANDIDATE-IN-LAB's Result (n4).
Answered, no change: 941 n3: the wide range stands until a decision needs a size.; 955's note for the default and 962 n2: they belong to PR 959 and to a third rate script.; 963 m2: there are two copies of the classifier, and one goes when the candidate is promoted.; 964 m4: share the harness when a third one comes. m5: one flow seen, untested. m8: the new label is right. m9: already on the page.; 962 n1 and 941 n2: the line doc is now within its size.
Checked here (one cloud container, nothing timed): `cargo test` 197 (default) and 220 (`lab-levers`); `link_facts_test`, `summary_test` and `tally.test` pass; the comment budget is ok; links show the base's 3; `scripts/gate.sh` stops at the WASM prerequisite (log beside this file). CI run 51918232576 on `68364e04b` is green in every job (deploy, parts, gate native, product and lab, gate-passed; read by `gh api`).
In plain words: the ten reviewed studies of how the server should control its sending rate, and of what phones' links do, are now on one branch. Each is exactly as its reviewer approved it. Where two touched the same lines, both were kept. The small corrections their reviewers left are made or answered. Nothing was measured again and no default changed. Merging PR 975 brings in all ten at once, after PR 972.
Owner: whether to merge PR 975 (after PR 972) into `claude/release-v0`, and to close the ten single PRs it replaces.
