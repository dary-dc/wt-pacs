state: done
started: 2026-12-27 01:47 UTC
heartbeat: 2026-12-27 01:52 UTC
by: vuRpUdXx
outputs: ready to merge: claude/release-gather-14, c955fdc5c, PR 1044

## Resume

2026-12-27 01:52 UTC: findings pushed (docs/queue/RELEASE-GATHER-14-REVIEW/, ledger 1394b871f, its message mistakenly another row's); next: ledger.py done
2026-12-27 01:47 UTC: merges checked: second parents match, conflicts only merge-tree's (transport.md, client.md, downloader.test.mjs); next: mutants on c955fdc5c3 in /tmp/wt-r14 (server.rs, downloader.js), cargo/node tests, CI run 52037761203
2026-12-27 01:47 UTC: claimed. Next: the brief.

## Result

Done. Ready to merge: claude/release-gather-14, c955fdc5c (PR 1044, draft into claude/release-v0, after 999). No blocker.
Blind review against the brief and plan (findings: `docs/queue/RELEASE-GATHER-14-REVIEW/findings.md`).
Second parents: each of the seven merges' is the commit the brief names (1029's, `886b3b60c`, is its fix review's).
Conflicts (measured, `git merge-tree` redone on each merge's parents): four merges equal the automatic tree; three differ only in the files merge-tree names (two line docs, `downloader.test.mjs`); the test file keeps both sides' tests, no default or result changed.
Mutants (measured, my own, on the joined tree, cloud container): server.rs S1 (1029, WebTransport place never established) killed by the full lib suite, S2 (1026, exact room always granted) killed; downloader.js D1–D2 (1034) and D3–D4 (1037) killed.
Reruns: 30 Node client suites green; CI run 52037761203 on `c955fdc5c` all jobs success. `gate.sh` not run here (no WASM build), CI's read.
Outside the merges: four wordings and line docs only; PR 959 and CHANGE-DURING-RESUME-DIAL not in the tree.
Minor: the earlier logs call the 1029 mutant "moved after the origin check"; it is a removal, and the whole suite catches it. My findings commit on the ledger (`1394b871f`) carries another row's commit message by my mistake; its content is only this row's files.
Fixtures and limits: loopback server tests and Node stand-ins; behaviour, not time; no phone.
For the owner, in plain words: the one PR that gathers both defect hunts' fixes was put together correctly. Each piece is the reviewed version, the only clashes were in notes and in one test list, and those were joined without losing anything. I broke the shared code on purpose in six ways and the tests caught every one. CI is green. It can be merged after 999.
