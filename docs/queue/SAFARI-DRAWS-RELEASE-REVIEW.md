state: done
started: 2026-12-24 02:16 UTC
heartbeat: 2026-12-24 02:47 UTC
by: DND6aK7Y
outputs: claude/release-safari-draws-review, 11a2919db; findings on claude/work-ledger

## Plan

Decides: whether PR 787 (`claude/safari-draws-release`) is ready to merge into `claude/release-v0`, or which fix rows it needs.
Checks, by §Reviews, simplest first: (1) the page was pushed before the first counted run: the pre-registering commit's time
against run 51476198867's start and its head; (2) the rows are what the page says (arms, rounds, seed, images); (3) the numbers
recomputed from the committed rows (31 of 72, 13.1-16.9 s, 80 of 80 exact, 12 of 12 lost, Chrome 18 of 18); (4) the claim stays
inside the fixtures (runners' virtual GPU, not a phone, no 26.0-26.3); (5) any arm below its best (WebSocket vs WebTransport set
up alike; Chrome a fair control); (6) nothing outside the brief changed (no product code; the macOS build swap lab-only); the
line doc's size on the merged tree. Outputs: findings in docs/queue/SAFARI-DRAWS-RELEASE-REVIEW/findings.md on the ledger;
ends "ready to merge: branch, commit" or fix rows appended to the queue file. Nothing merged.

## Resume

2026-12-24 02:39 UTC: 2026-12-24 02:39 UTC: gate run 51491801233 on 11a2919db in progress (product job). Next: its conclusion, findings.md, ledger.py done.
2026-12-24 02:29 UTC: 2026-12-24 02:29 UTC: CI gate on c1d6b3c6b red only at the line-doc size (release.md 12 362); trimmed on claude/release-safari-draws-review 11a2919db (12 285). Findings drafted (m1-m3, no blocker). Next: read the gate run on 11a2919db, commit findings.md and gate.log, ledger.py done.
2026-12-24 02:18 UTC: 2026-12-24 02:18 UTC: rows recomputed (31 of 72, 13.1-16.9 s, seed order, 80 exact), pre-registration holds (74fd07546 before run 51476198867 at 9a9421433, same code). Merge onto claude/release-v0 8d8f81d40 conflicts in docs/lines/release.md, resolved; 12 362 bytes, over. Pushed as claude/release-safari-draws-review c1d6b3c6b for CI's gate. Next: read that gate run, findings.md, ledger.py done.
2026-12-24 02:16 UTC: claimed. Next: the brief.

## Result

Done: no blocker. Ready to merge: `claude/release-safari-draws-review`, `11a2919db` (PR 787's `a3021f76d` merged --no-ff onto `claude/release-v0` `8d8f81d40`, `docs/lines/release.md` trimmed); not merged.
Pre-registration holds: §1–§3 identical at `74fd07546` and the tip; the counted run 51476198867 ran on `9a9421433`, which adds only setup rows; the probe and P5 came after the setup runs and say so.
Recomputed from `lab/safari-draws/rows/counted/` (derived): the seeded order on all three images; Safari's 31 of 72 waits over 10 s, 13.1–16.9 s (every step-3, every jump, 7 of 12 returns); Chrome's 36 at most 1.1 s; 12 of 12 Safari checks lost; 80 of 80 exact at each round's end; Chrome 18 of 18 on the two Apple-silicon images.
Minors (no fix row): m1 the page says the loss came at point 3 or 4 when the rows show point 2 (step-3 or step-4) in 12 of 12 rounds; m2 a derived wait includes the previous WebDriver screenshot, which is not timed; m3 the line doc was 12 362 bytes on the merged tree, trimmed to 12 285.
Gate on the merged tree, from CI: lab, native, deploy green at `c1d6b3c6b` (product red only at the line-doc size, run 51490289659); product, deploy green at `11a2919db` (run 51491801233). In this container the gate stops at the missing WASM client build (`gate.log`).
Fixtures: GitHub's macos-26 and macos-15 runners, Safari 27.2, loopback, 80 copies of one 38 KB frame; macos-15-intel void.
Findings: docs/queue/SAFARI-DRAWS-RELEASE-REVIEW/findings.md.
For the owner: the Safari test holds up. Its plan was written down before it ran, and its numbers come out the same when worked out again from the raw records. Every picture arrives exact, and on GitHub's test Macs Safari freezes for about 15 seconds at the second step and at jumps. One sentence in the page gives the wrong step number for the freeze, and that changes nothing. A real Mac or iPhone still has to decide it before Safari readers get the release.
