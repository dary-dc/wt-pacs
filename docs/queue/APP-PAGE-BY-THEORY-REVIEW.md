state: done
started: 2026-12-26 15:05 UTC
heartbeat: 2026-12-26 15:14 UTC
by: fT36RZNx
outputs: review of claude/app-page-by-theory df27685b6, PR 997; findings ebe54d8b5 on claude/work-ledger

## Plan

Decided: whether PR 997 (`claude/app-page-by-theory` df27685b6 into `claude/app-studies-gather`) is ready to merge.
Checks, each from the brief, cheapest first:
1. Diff against 789a547ae: only `docs/` pages, nothing outside the brief changed.
2. `git grep` the A3 and twin ratios (1.90, 1.73, 1.21, 1.82, 1.98 and kin) over `docs/` on the branch: none stands as route A's cost.
3. Every viability word in `docs/app/README.md`'s route frames: a source named, and the source says it.
4. Every result kept in the results table: what ran on the device read in the code at its run commit (Carrier.kt, relay, client processes, network).
5. Gaps listed as questions; no verdict on building; line-doc size on the merged tree.
Blockers append APP-PAGE-BY-THEORY-FIX and its review; else "ready to merge: branch, commit". Nothing merged.

## Resume

2026-12-26 15:09 UTC: 15:35 grep, viability sources and every results row checked at its commit (no blocker so far; minors: rust-app link, 'under 0.1 s', run.sh line). Next: gate --quick --no-browser --parts lab running, then findings.md and done.
2026-12-26 15:06 UTC: 15:15 plan pushed (236e158e7); diff read, Carrier.kt finding confirmed at 63d2333c8. Next: git grep ratios over docs/, viability sources, result rows' device processes at their commits (worktree /tmp/wt-rev at df27685b6).
2026-12-26 15:05 UTC: claimed. Next: the brief.

## Result

Done 2026-12-26: blind review of claude/app-page-by-theory df27685b6 (draft PR 997 into claude/app-studies-gather, base 789a547ae unchanged). Read only; nothing pushed to the reviewed branch, nothing merged.
No blocker. The core fault is confirmed in code: Carrier.kt at 63d2333c8 dials ws://10.0.2.2:47100/, a loopback-relay started on the host by serve.sh, so the page-kept arm held no QUIC client.
No ratio of A3 or its emulator twin stands as route A's cost anywhere in docs/ (git grep of 1.90, 1.98, 1.73, 1.71, 1.56, 1.21, 1.82, 2.03 and "twice"): every hit is scoped or is another subject.
Each viability word has a source. Every kept result was read at its run commit: 15 of 18 rows match their code; 3 rest on sitting A's ledger rows, which match. No row puts our QUIC in the app when it ran on a host, and no row leaves arms on two networks unsaid. 15 gaps are listed, with no verdict on building.
Minors m1-m5 (none blocks): the all-Rust flick's link names the wrong branch; "under 0.1 s" should read about 0.1 s (93-113 ms); a run.sh line is off by one; the lone frame's bbr-bound arm is mislabelled; the decision-table framing is still unscoped in two pages. Details: docs/queue/APP-PAGE-BY-THEORY-REVIEW/findings.md.
Gate: --quick --no-browser --parts lab OK in 196 s on the tree (a fast-forward merge); two lab tests skipped for absent tools; product and native parts not run (docs only). CI did not run. Line doc 12 251 bytes. No line doc was edited, because a review pushes nothing to the branch it reviews.
Fixtures behind the results reviewed: emulators, simulators, CI runners and one S23. Behaviour only; no time from them is a phone's.
Ready to merge: claude/app-page-by-theory, df27685b6.
In plain words: the rewritten app page is sound. It explains each way of building the app from its sources, and it correctly withdraws the "twice the memory" figure, because that test never ran our network code on the phone. It can be merged; five small wording and link fixes can follow later.
