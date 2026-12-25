state: done
started: 2026-12-25 21:50 UTC
heartbeat: 2026-12-25 21:53 UTC
by: ftVhZZPZ
outputs: docs/queue/COMPUTER-NATIVE-REASONS-REVIEW/findings.md (claude/work-ledger 67921be66); reviewed claude/computer-native-reasons 0f00d6127, PR 926, not merged; COMPUTER-NATIVE-REASONS-FIX and its review appended

## Plan

Decided: a blind review of PR 926 (`claude/computer-native-reasons` 0f00d6127), reading only; not merged.
1. Read the page against its brief's five reasons and the table/summary it owes.
2. Reason 1 by file count: recount the files and lines the page cites at its base; check the verdict says it counts the
   form that keeps the page whole, and that forms with native screens or a native decoder and painter are counted beside
   it (there a browser on computers is a second viewer).
3. Open every quoted page (official sources) and check each quote word for word.
4. Corrections in place (app-on-computers' Linux claim) checked against the cited commit.
5. Findings in `docs/queue/COMPUTER-NATIVE-REASONS-REVIEW/findings.md`; blockers append a fix row and its review; minors as minors.
Checked by: each finding names file:line, the source and the recount command.

## Resume

2026-12-25 21:50 UTC: Plan pushed; page read. Next: recount §1 at aa62b4f8d, open sources, findings.md
2026-12-25 21:50 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: blind review of PR 926 (`claude/computer-native-reasons` 0f00d6127), reading only, not merged. Findings: `docs/queue/COMPUTER-NATIVE-REASONS-REVIEW/findings.md` (claude/work-ledger 67921be66).
B1 (blocker): the answer to reason 1, "a browser on computers adds no new code", holds only where the phones keep the page whole, and the page does not say so. The phone's form is open (decision.md §4: page kept, decoders native, no page). Recounted at aa62b4f8d: with native screens the whole page, about 20 500 lines of code and tests, plus 36 browser workflows, is kept for the browser only, a second viewer. With a native decoder, `client/decode` (3 334 lines and its WASM builds) is kept the same way. The page also leaves out `client/native` (3 480 lines, a paused native decoder, painter and window) and counts the Compose, RN and Flutter trials as shells when they are native viewers.
Otherwise reason 1 stands for the page-kept form: 993, 1 439, 420 and 10 078 recounted exact; the WebTransport client is kept anyway as the way back (decision.md l. 385).
Minors m1–m5: `common` is 955 lines, not 928; P-ARM's ×1.1–1.5 is against SSSE3, not AVX2; S25 says "Flexible Vectors", not 256-bit; WebKitGTK also has no OPFS; S1's licence is GitHub's.
Sources: 24 opened with curl; every quote checked was found word for word. GitHub pages are outside this session's scope and were not opened.
Appended: COMPUTER-NATIVE-REASONS-FIX (on PR 926's branch) and its review.
For the owner: the page's "keeping the browser on computers is free" is true only if the phone app keeps our page. If the phones get native screens, a browser on computers means keeping a second viewer. Then the same reason argues for one form everywhere.
