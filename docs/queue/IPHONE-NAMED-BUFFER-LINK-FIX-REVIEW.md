state: done
started: 2026-12-27 23:52 UTC
heartbeat: 2026-12-27 23:55 UTC
by: X5Ywp8J2
outputs: claude/work-ledger docs/queue/IPHONE-NAMED-BUFFER-LINK-FIX-REVIEW/findings.md (e12a83178); reviewed claude/iphone-named-buffer-link 3081a97d0 (PR 1080)

## Resume

2026-12-27 23:54 UTC: 2026-12-27 23:54 UTC: reviewed 3081a97d0: B1 diff, run 52184899878 artifact = committed rows, ratios and seed order recomputed, m3 read from relay.log; next: comment budget, links, line-doc size on scratch merge, findings, done
2026-12-27 23:52 UTC: claimed. Next: the brief.

## Result

done 2026-12-27: no blocker. Ready to merge: claude/iphone-named-buffer-link, 3081a97d0 (PR 1080, draft, into claude/app-docs-gather). Not merged.
B1 is closed. `auto` now maps to buffer-slots in one expression. In the rows, auto took buffer-slots in 8 of 8 visits, exact, at 0.063 to 0.223 ms a notice for the string. The mutant was rerun in the same job and read 1.39 ms a notice, so the check tells the two forms apart.
B2: the protocol (0bb9e9ffd) was pushed before run 52184899878 was created. The rows are byte-identical to the run's artifact, and each round's order matches the seed. The ratios were recomputed by round with this row's own script: buffer-slots was at or below the scheme in 1 of 6 rounds, with a geometric mean of 1.29. The derived bounds (0.109 at a tie, 0.388 at 0.90, 0.798 at 0.79) also hold.
m1 and m3 hold, and the old words are quoted verbatim. The new figure reaches page-kept-whole §1, the app README and the line doc.
Gate steps run here: the comment budget is ok, the links show the same 3 unresolved as the base, and the line doc is 12 286 bytes on a scratch merge. The whole gate was not run (no wasm-pack here), and CI's gate does not run on this base.
Minors, for the gathering row: "ws below buffer-slots in 6 of 6" is really 5 of 6 (round 5). `hasPrefix("buffer")` sends a misspelt buffer argument to buffer-slots.
Fixtures and limits: the iOS 27.2 simulator on a shared runner, one job. That shows behaviour and ratios between arms. No iPhone's time.
For the owner, in plain words: the fix does what the review asked. The lab's "pick what the system offers" setting now picks the cheaper form of the shared memory, and a deliberately broken build is caught. The six new rounds really show the memory costing the page about a third more than the app's web address, so keeping the web address is right. Two small wording slips are left for the tidy-up row. The branch is ready to merge.
