state: done
started: 2026-12-24 23:19 UTC
heartbeat: 2026-12-24 23:24 UTC
by: SxYnFpHL
outputs: findings: docs/queue/SAFARI-MIGRATION-OFFICIAL-REVIEW/findings.md (2d8c323aa); PR 843 not merged; fix rows appended

## Plan

Decided: the review is of PR 843 (claude/safari-migration-official 1c6f971c0) against its brief and plan; it does not merge.
(1) Refetch every quote in §6 of docs/transport/evidence/apple-network-change.md from its source, verbatim; a quote not found or misread is a blocker.
(2) Attack each "lost"/"kept" and the verdict: does a source say more than §6 credits (a missed official sentence, for or against)? Spot-search the places the brief names.
(3) Check the design.md line and the line doc move only what §6 supports; nothing outside the brief changed; links resolve; comment budget and line-doc size on a scratch merge into claude/release-v0; CI's run on the branch read.
(4) Check the question ready to post is neutral and names no product or person.
Ends "ready to merge: branch, commit" or fix rows (FIX and its REVIEW) appended to the queue file.

## Resume

2026-12-24 23:22 UTC: 2026-12-24 23:45 UTC: quotes refetched (all 8 Apple quotes, MPST, 26.4 notes, 26.5-27.4 notes, bug 300124, NetworkTransportSessionCocoa.mm) all verbatim; lead missed: forum threads 794613/795547/795553 (WKWebView vs multipath, a bare 'No.' of unknown author), unreadable here. Next: scratch-merge checks, CI run, findings.
2026-12-24 23:20 UTC: 2026-12-24 23:24 UTC: plan pushed; read PR 843's diff (§6, design.md line, line doc). Next: refetch every §6 quote (WWDC21 10094, WWDC22 10078, WWDC25 250, tech talk 111378, MultipathServiceType page, Safari 26.4 notes, WebKit bug 300124, chromestatus), then links/budget on a scratch merge, CI run.
2026-12-24 23:19 UTC: claimed. Next: the brief.

## Result

Done: PR 843 (`claude/safari-migration-official` 1c6f971c0) reviewed blind; not ready to merge, one blocker. Findings: `docs/queue/SAFARI-MIGRATION-OFFICIAL-REVIEW/findings.md`.
Refetched 2026-12-24: every §6 quote found verbatim (WWDC21 10094, WWDC22 10078, WWDC25 250, tech talk 111378, the MultipathServiceType page, Safari 26.4 notes, bug 300124); Safari 26.5 to 27.4 beta notes empty of the words; WebKit's NetworkTransportSessionCocoa.mm sets no multipath and skips `waiting`, as the question says.
B1: three Apple forum threads (794613, 795547, 795553) on WKWebView against NSURLSession with multipath, one with a bare "No." of unknown author, sit outside the QUIC tag §6 searched and could not be read here (a verification page); design.md's "no vendor document says it" and the plain prose's "There is none" claim more than was read. Fix row SAFARI-MIGRATION-OFFICIAL-FIX and its review appended.
Minors: m1 the T8 study links turned to bare names (6 links fewer checked); m2 no CI runs on this branch (docs steps run by hand on a scratch merge onto release-v0: budget ok, line docs within size, links 3 unresolved, the base's own); m3 WebKit bug 247943 (Apple's word on WebSocket and a lost network) unlisted; m4 WWDC years read not named.
Limits: a search and a reading, not a run; forum threads unread (verification page, 429); one auto-mode refusal (fetching the forum by another host) not worked around.
For the owner, in plain words: the earlier row quoted Apple correctly and its conclusion holds as far as it looked. But a search also turned up forum threads where developers say an app's web view does not switch networks the way Apple's app networking does, and someone answered "No." to whether it can be made to. If that answer is from an Apple engineer, it is close to the official word you wanted. The threads block automated readers; you could open them in a browser. A fix row adds them and words "nobody has said it" as "nothing found in what we could read".
Owner decision: none new; optionally open forum threads 794613, 795547, 795553 in a browser and say who wrote the "No.".
