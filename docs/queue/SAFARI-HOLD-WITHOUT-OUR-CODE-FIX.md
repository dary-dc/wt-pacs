state: done
started: 2026-12-26 23:34 UTC
heartbeat: 2026-12-26 23:40 UTC
by: L3UcnMWf
outputs: claude/safari-hold-whose-fault 703988b51, PR 1015

## Resume

2026-12-26 23:39 UTC: d0f2e97e05: page §3,§4,§5.1,§5.3,§6,§7 corrected, §14(2) corrected, design.md clause. Next: line doc, scratch merge onto claude/safari-bitmap-handoff + line-doc size, gate, PR 1015 comment-free; done.
2026-12-26 23:37 UTC: ebc058cce: surface_refusals.py + test (mutants caught), rows/surface-refusals*.txt. Found: STP's kept logs carry its web content process only as forwarded lines (2-5 a round), none a refusal; bitmap/worker-bitmap rounds (not held) log the refusal. Next: m4 test claims, then page §4/§5.1/§6, §14(2), m1-m6.
2026-12-26 23:34 UTC: worktree /tmp/claude-0/sh on claude/safari-hold-whose-fault 25768098a; brief's plan is the plan. Next: IOSurface counter beside summary.py with test+mutant, then §4/§5.1/§6, §14(2), m1-m6.
2026-12-26 23:34 UTC: claimed. Next: the brief.

## Result

Done on claude/safari-hold-whose-fault 703988b51 (PR 1015, draft into claude/safari-bitmap-handoff); no new run, the verdict "not ours" stands.
B1 (measured, surface_refusals.py, 4 claims, its mutants caught; rows/surface-refusals*.txt): every Safari 27.2 round logs the web content process refused an IOSurface, 3 to 400 lines, 17 of 17 held rounds; Technology Preview 0 in 9 rounds whose web content lines (2–5, forwarded) are kept; macos-15-intel 0 (no WebGL, void).
Found beyond the review: the refusal is also in all 8 rounds of where-safari-holds-the-asks.md §17's bitmap and worker-bitmap arms, none held, so it is not enough to hold (measured); whether it is needed is not shown. bitmap-hand-off.md's rows keep no WebKit log.
§5.1 now gives two readings (theory): a WebKit change after 27.2, or a condition of these machines; only Safari 27.2 on a real Mac, or the Preview where it is refused, decides. §6's report and §7 carry the line and the caveat; design.md's Safari line gains one clause; where-safari-holds-the-asks.md §14 (2) corrected in place.
Minors: m1 build numbers per image; m2 15 rounds; m3 the two iOS three.js readings marked as the runner's; m4 the six mutants now caught (summary_test 11 claims, ios_summary_test 13; LIT_SHARE lowered to 0.005 still survives, the grid cannot sample below 5%); m5 the Preview's growing control lag in §5.1; m6 which rounds were counted (9 of 11 by own sample, 10 counting the lingering process).
Fixtures: GitHub's macOS VMs and virtual GPU, the committed kept logs (last 400 matching lines a round); no real Mac or iPhone.
Gate: scripts/gate.sh --quick --no-browser stops at its prerequisites here (WASM client not built), as for the author and the review; CI did not run on 703988b51. Scratch merge onto claude/safari-bitmap-handoff 4836f5ec9: clean, line docs within 12 288 bytes (client.md at 12 288), comment budget ok.
In plain words: our code is still not the cause. But the preview build's clean runs no longer read as proof of a fix: on these test machines today's Safari is also refused graphics memory and the preview is not, so the difference might be the machine. Only a real Mac would settle whether readers with today's Safari freeze.
Owner: whether to try Safari 27.2 on a real Mac before filing §6's report.
