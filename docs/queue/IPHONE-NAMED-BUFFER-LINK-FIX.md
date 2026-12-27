state: done
started: 2026-12-27 22:56 UTC
heartbeat: 2026-12-27 23:50 UTC
by: zmsXQ7zz
outputs: claude/iphone-named-buffer-link 3081a97d0 (PR 1080); claude/iphone-named-buffer-link-fix-run 44e2554f6 (run 52184899878)

## Plan

Decided: B1 (`--link auto` takes each slot as its own buffer) and B2 (Q4 between buffer-slots and the scheme) on
`claude/iphone-named-buffer-link` (PR 1080). B1: `offerLink` maps `auto` to `buffer-slots` (one expression; Shell.link
reports the form), nothing else. B2's protocol, pushed to the page before its run: one xcode-27 job on the row's own
branch `claude/iphone-named-buffer-link-fix-run` (new workflow, push-only, contents: read), check visits only, arms
buffer-slots, scheme, ws and auto interleaved by seed, eight rounds; the first six rounds where buffer-slots and the
scheme are both exact are counted; "no more than the scheme" holds only at buffer-slots <= scheme in 5 of 6; the
smallest ratio the rounds can show derived from runs 52171714477 and 52178820880. Then the mutant (auto back to the
one buffer) once, its string a notice read. m1 named in the Amendment; m3 read from run 52178820880's relay.log
artifact. Checked: figures recomputed from rows.jsonl; the review's rows beside the counted run's; old words quoted.

## Resume

2026-12-27 23:50 UTC: results pushed at 3081a97d0; cause row appended; next: done
2026-12-27 23:47 UTC: rows of 52184899878 and 52184825008 pushed; buffer-slots <= scheme in 1 of 6 counted rounds (second row of the decision); auto took buffer-slots 8 of 8, mutant 1.39 ms a notice. Next: results, verdict, plain words, page-kept-whole and README lines, cause row for the scheme's stalls, line doc
2026-12-27 23:31 UTC: still waiting on run 52184899878 (visits in progress); then rows, table, results, verdict
2026-12-27 23:11 UTC: waiting on run 52184899878 (claude/iphone-named-buffer-link-fix-run 44e2554f6); local gate stopped at its prerequisite (no wasm-pack in the container, not installed); next as the line below
2026-12-27 23:00 UTC: protocol 0bb9e9ffd and fix 988135f58 pushed on claude/iphone-named-buffer-link (the PR's own workflow fired one [setup] round: run 52184825008); counted run 52184899878 on claude/iphone-named-buffer-link-fix-run at 44e2554f6 (eight rounds of check visits + auto mutant). Next: wait for 52184899878, download its artifact, commit rows under runs/fix-52184899878-44e2554f6-ios27/, table, results, verdict, plain words, grep docs/app docs/native docs/client for 0.89/0.92, line doc, gate, PR comment-free, done.
2026-12-27 22:56 UTC: claimed. Next: the brief.

## Result

done 2026-12-27: `claude/iphone-named-buffer-link` at `3081a97d0` (PR 1080, draft, into `claude/app-docs-gather`); run branch `claude/iphone-named-buffer-link-fix-run` at `44e2554f6` (new workflow, push-only, contents: read).
B1: `offerLink` maps `auto` to buffer-slots (`988135f58`, one expression). Run 52184899878 (iOS 27.2 simulator, xcode-27, iPhone 16, dbts_a1): auto took buffer-slots 8 of 8, exact, string 0.063 to 0.223 ms a notice; mutant (auto back to one buffer) 1.39 ms a notice. iOS 26.5 auto took the scheme, exact (run 52184825008).
B2: protocol pushed at `0bb9e9ffd` before the run (5 of 6 rule; the rounds tell apart only ratios outside about 0.84 to 1.19, *derived*). Measured: buffer-slots at or below the scheme in 1 of 6 counted rounds, geometric mean 1.29 x (0.81 to 1.92); all 32 visits exact. Decision's second row: the scheme stays the iPhone's link, the buffer noted with its price. The old verdict and plain words are quoted and withdrawn; page-kept-whole §1, docs/app/README.md and the line doc are corrected with the run named.
m1 named in the Amendment; m3 read from relay.log (now committed): the page closed each redial after 6 to 15 s, and the server answered re-asks 3 to 11.5 s late; the server's side is not read.
The scheme's fill stopped short in 2 of 12 visits. Appended IPHONE-SCHEME-CHECK-STOPS-SHORT-CAUSE and its review.
Gate: the local gate stopped at its prerequisite (no wasm-pack in the container, not installed); CI's gate does not run on this PR's base. Comment budget ok, links as base (3), line doc 12 286 bytes on a scratch merge.
Fixtures and limits: simulators on shared runners, behaviour, and ratios within one job; no iPhone's time.
For the owner, in plain words: we had said that the app's shared memory cost the page's main thread a little less than the app's own web address. Six fresh, interleaved rounds show it costs about a third more and wins only one round in six. So the web address stays the iPhone's link. The lab's "pick what the system offers" setting now picks the cheaper of the memory's two forms. The web address itself sometimes stopped part-way through a load in the simulator; that is the next thing to find out.
