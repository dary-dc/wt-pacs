state: done
started: 2026-12-23 16:19 UTC
heartbeat: 2026-12-23 16:22 UTC
by: eJPSDq1h
outputs: claude/work-ledger docs/queue/APP-ENGINE-AND-MESSAGES-FIX-REVIEW/findings.md; reviewed claude/app-options 052802888, PR 707 not merged; ready to merge

## Plan

Decides: whether APP-ENGINE-AND-MESSAGES-FIX (`claude/app-options` 052802888) closes B1 and M1 of
`docs/queue/APP-ENGINE-AND-MESSAGES-REVIEW/findings.md` and changes nothing else; ends "ready to merge" or fix rows.
1. Diff 815164026..052802888: only 5.3, 5.14, §8, §Sources and `docs/lines/app.md` touched (m1 to m4 as worded).
2. B1: re-read WebKit `c6cb3010c` at each file and line the fix cites (`WKUserContentController.mm`, `SharedBuffer.{h,cpp}`,
   `Vector.h`, `SharedMemory.cpp`, `SharedBufferCocoa.mm`); the per-API copy counts and 3–4 / 2–3 on §5.0's basis.
3. M1: Hermes's four items each sourced (O30, O31, O92, O58), theory labelled.
4. Scratch merge onto `claude/app-frameworks`: line-doc size step and `check_links.py`, base against merge.

## Resume

2026-12-23 16:21 UTC: B1 re-read at WebKit c6cb3010c (closed), M1 sources checked (closed), scratch merge onto claude/app-frameworks clean, sizes and links as base; next: findings.md and done
2026-12-23 16:19 UTC: claimed. Next: the brief.

## Result

Done: review of `claude/app-options` 052802888 (PR 707, draft) against `docs/queue/APP-ENGINE-AND-MESSAGES-REVIEW/findings.md`; findings in `docs/queue/APP-ENGINE-AND-MESSAGES-FIX-REVIEW/findings.md`.
* B1 closed: every WebKit file and line the fix cites re-read at `c6cb3010c` (*derived*): Swift's `addBuffer(_: RawSpan, ...)` copies twice in the app (span → temporary `Vector`, then `copyBuffer`), Objective-C's `NSData` form once (wrapped as `CFDataSegment`); 3–4 and 2–3 on §5.0's basis, 3–4 being 5.2's scheme count.
* M1 closed: Hermes's four items present; O30, O31, O58 quotes found verbatim; no JIT and threads labelled *theory*.
* m1 to m4 as worded; nothing outside 5.3, 5.14, §8, §Sources and the line doc changed.
* Scratch merge onto `claude/app-frameworks` clean; line docs within 12 288 bytes; `check_links.py` the same 3 unresolved on base and merge.
* Minors for the gathering row: the read-only "mapped, not copied" omits the partial edge pages copied and the under-a-page fallback; the line doc's "fix review next" is stale.
Ready to merge: `claude/app-options`, 052802888 (into `claude/app-frameworks`; not merged here).
Fixtures and limits: WebKit trunk `c6cb3010c` (not what an iPhone ships); Chromium and Hermes at `HEAD`/`main`, O30 and O31 fetched 2026-12-23; nothing built, run or timed.
For the owner, in plain words: the fix is right. Swift's way of handing an iPhone page raw bytes copies them twice in the app, so it costs what the existing way costs, and the page now says so per API; the shipped-engine question is answered point by point. Two small wording points wait for the tidy-up. Nothing is asked of you.
