state: done
started: 2026-12-26 12:43 UTC
heartbeat: 2026-12-26 13:01 UTC
by: ZvUHQqXc
outputs: docs/queue/APP-STUDIES-GATHER-REVIEW/findings.md; reviewed claude/app-studies-gather 2b57114d6, PR 990; B1, fix row appended

## Plan

Decided by the brief: a blind review of `claude/app-studies-gather` (PR 990), nothing merged, nothing rerun.
1. Each gathered PR: the merge's second parent is the commit its last review's status file names (`git rev-parse`).
2. Each conflict: the merged tree's file against each parent's (`git diff <parent> <merge> -- <file>`), no result changed.
3. Each minor in those reviews' `findings.md`: closed in the diff or answered in one line, checked against the source.
4. The two left out (966, 974): the stated conflict read in both branches.
5. The gate's steps that run here, said which. Findings in `docs/queue/APP-STUDIES-GATHER-REVIEW/findings.md`.
Ends "ready to merge: branch, commit", or blockers with their fix row and review appended.

## Resume

2026-12-26 12:51 UTC: 13:25 UTC: findings pushed (a2aa9c59d): B1 (computer M1's 20 000 on docs/app/README.md §Computers), m1-m3; APP-STUDIES-GATHER-FIX and its review appended. Next: the gate's lab,native parts on 2b57114d6 (running in /tmp/claude-0/replay), its line in findings, then ledger.py done --state done.
2026-12-26 12:47 UTC: 13:12 UTC: merges and all minors read; one finding so far (computer M1's number left on docs/app/README.md:237), ring m2 'owed' with no row. Next: gate steps on 2b57114d6 in /tmp/claude-0/replay, then findings.md and the verdict.
2026-12-26 12:45 UTC: 12:58 UTC: merges checked (9 parents = reviewed commits; replayed, only conflicted files differ; Shell.swift, android.sh, README unions read; check_links 3 = base). Next: minors from each review's findings.md against the diff 7e53bd885..2b57114d6 and 3c0d350d8..89f7d3176.
2026-12-26 12:43 UTC: claimed. Next: the brief.

## Result

Done: blind review of claude/app-studies-gather 2b57114d6 (draft PR 990 into claude/app-docs-gather); one blocker, not ready to merge; nothing pushed to the branch, nothing merged.
Checked: the nine merges' second parents are the commits their last reviews name; each merge replayed, clean files byte-identical, only conflicted files differ, each read (Shell.swift a union, not compiled; android.sh keeps 971's checks and adds 982's arms; the app page is 944's reviewed text plus the minors). The 966/974 exclusion holds (a code conflict in the loopback relay's QUIC endpoint).
Mutants redone: losses.py's fallback and table.py's controller clause each fail their tests. Gate --quick --no-browser --parts lab,native OK (five steps skipped for absent tools); comment budget ok; line docs within size; check_links 3 as the base. Product part, browsers, Swift not run; CI does not run into this base.
B1: computer-native M1's number ("a native decoder and painter ... about 20 000 lines") is fixed on its page but left on docs/app/README.md §Computers, the owner's summary page.
m1: ring m2's carrier test is "Owed." with no row; m2: page-kept-whole's Fixtures paragraph still says WebView 162 for §8; m3: PR 990's body has a Generated-by footer and self-contradicting Checks.
Appended: APP-STUDIES-GATHER-FIX and APP-STUDIES-GATHER-FIX-REVIEW. Findings: docs/queue/APP-STUDIES-GATHER-REVIEW/findings.md.
Fixtures: none new; the gathered pages' own (emulators and simulators on cloud runners, behaviour or ratios, no phone).
In plain words: the gathered branch is put together faithfully, every study at the version its reviewer approved, and no result changed when the pieces were joined. One wrong number is still on the app's main page, in the part about computers: it says a native decoder would mean keeping a second viewer of about 20 000 lines, when the study now says about 3 300. That is a one-line fix, now queued with its review. After it the branch is ready for the owner to merge.
