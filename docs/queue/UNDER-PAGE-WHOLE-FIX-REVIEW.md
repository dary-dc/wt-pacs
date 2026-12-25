state: done
started: 2026-12-25 23:24 UTC
heartbeat: 2026-12-25 23:56 UTC
by: VgsE8rtU
outputs: docs/queue/UNDER-PAGE-WHOLE-FIX-REVIEW/findings.md (b0a993e01); CI 51840469224 attempt 2; no branch, no PR

## Plan
Decided by the brief: blind review of PR 920 (`claude/under-page-whole-fix` ba2b8b87c into `claude/under-page-whole`), not merged.
1. Diff against the base e26cc3de0: nothing outside the brief changed; the simplest form (option 1, flag removed) as the plan names.
2. M1 of UNDER-PAGE-WHOLE-REVIEW: (a) every ask in flight at a session's end asked again (exact, on demand, fill); (b) an ask on a dead session redials, not ends `serve`. Read whole.rs; where Rust tests are possible here, run them.
3. Rerun the claims: recompute the 3 waits and the mutant's 30 005 ms from the committed rows; rerun the `unwired` mutant on CI (push of this row's branch fires the fix's workflow only if its trigger names it; else read CI 51840469224's mutant job and its rows) and redo it locally where the code builds.
4. The protocol pushed before the first counted run (3fd6ed061 before 2d284cedd's run).
5. Verdict: "not merged"; blockers append a fix row and its review; minors to the gathering row.

## Resume

2026-12-25 23:38 UTC: Waiting on CI 51840469224 attempt 2 (android job rerun for the unwired mutant). Findings so far: M1(a) closed; M1(b) not closed (blocker); on-demand r3 step a drive.js start race (show 1 sent twice before show 0); next: copy attempt 2's rows, write docs/queue/UNDER-PAGE-WHOLE-FIX-REVIEW/findings.md, append fix row and review
2026-12-25 23:27 UTC: Read PR 920 diff (whole.rs, Kotlin, Swift, verdict.py); recomputed check 8 from the committed rows (224/178/459 ms; unwired 30 005 ms; base 29 998-30 033 ms); M1(a) closed by reading, M1(b) NOT closed (six '?' on ask/fill remain in serve); android job reran as attempt 2 of CI 51840469224 for the mutant. Next: wait for attempt 2 (gh api repos/dary-dc/wt-pacs/actions/runs/51840469224/jobs?filter=latest), copy its rows to docs/queue/UNDER-PAGE-WHOLE-FIX-REVIEW/, write findings.md, append fix rows
2026-12-25 23:24 UTC: claimed. Next: the brief.

## Result

Done, not merged (the brief). One blocker, B1: UNDER-PAGE-WHOLE-REVIEW's M1 (b) is not closed. Every ask and fill in whole.rs's serve keeps its `?`, so a write on a session that died without the system's news ends the app's view for the visit instead of dialling again (theory, from the code; no visit exercises it). Fix rows appended: UNDER-PAGE-WHOLE-FIX-2 and its review.
M1 (a) closed (theory, from the code): the loop redials the view and the exact series at once while anything is pending, and asks it all again.
Rerun (measured, behaviour only; CI 51840469224 android job, attempt 2 at 2d284cedd; one Android 36 emulator on a standard runner, loopback servers, a runner's times): every check passed; unwired killed at 30 003 ms; change 199 / 154 / 399 ms, fill whole. Recomputed from the committed rows: 224 / 178 / 459 ms and 30 005 ms as the page says; the base rows fail the tightened check (about 30 s). Protocol 3fd6ed061 is the parent of the measured commit.
Minors m1 to m3 (the first attempt's red on-demand step is a driver start race, show 1 sent twice; Wi-Fi back closes healthy sessions; an exact redial has no pause) for the gathering row: docs/queue/UNDER-PAGE-WHOLE-FIX-REVIEW/findings.md.
Gate not run (nothing merged); CI's gate did not run on PR 920. The line doc (docs/lines/native.md) lives on PR 920's branch, not pushed by a review; the fix row updates it.
For the owner: the fix works. When Wi-Fi drops mid-load the app reconnects in well under a second on the emulator, and turning the fix off brings back the 30 s wait. One gap is left: if a connection dies without the phone announcing a network change, the app's view can still stop for good on the next request. A small fix row is queued for it.
