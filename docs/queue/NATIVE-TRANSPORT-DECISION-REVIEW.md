state: done
started: 2026-12-24 20:37 UTC
heartbeat: 2026-12-24 20:42 UTC
by: NLo5a6i1
outputs: docs/queue/NATIVE-TRANSPORT-DECISION-REVIEW/findings.md; fix rows NATIVE-TRANSPORT-DECISION-FIX(-REVIEW); reviewed claude/native-transport-decision 985f1eb9a, PR 823

## Plan
Blind review (§Reviews) of PR 823, `claude/native-transport-decision` 985f1eb9a: `docs/app/decision.md` against the brief's seven steps.
1. Attack first: "the page kept is cheap enough on an iPhone" — what evidence the page has for an iPhone (none run?), how sure it says it is, whether the recommendation leans on it.
2. Attack first: every benefit credited to migration that a connection opened early also gives (half frame, asks owed, server's place, window, handshake).
3. Each brief item placed (1)-(7); sources quoted verbatim, checked against the fetched text; numbers traced to their pages with fixtures; theory/measured/source labelled.
4. The skeptic's two cases at their best; the simpler form looked for; nothing outside the brief changed; line-doc size on the merged tree.
Ends "not merged" with findings in docs/queue/NATIVE-TRANSPORT-DECISION-REVIEW/findings.md; blockers append fix rows with their reviews.

## Resume

2026-12-24 20:41 UTC: 21:05 sources refetched (BCD d5cfd1af411c, Chromium 829f8af76ce4/a6efb8f6292c, SIGCOMM e0e622044a20): verbatim; numbers traced; merged tree line docs + links pass. Drafting B1 (iOS page kept not 'every line': ios-shell i1, guard relaxed, no threads) and B2 (noticing on Android: Chrome's change + the client's dial-on-change arm; S<=0.2 s NC §8). Next: findings.md, fix rows.
2026-12-24 20:38 UTC: 20:45 plan pushed 22332bad5; decision.md read (985f1eb9a). Next: trace numbers and quotes to the evidence pages, attack the iPhone claim and migration-vs-early credits.
2026-12-24 20:37 UTC: claimed. Next: the brief.

## Result

Done: two blockers, fix rows appended; not ready, not merged. Findings: `docs/queue/NATIVE-TRANSPORT-DECISION-REVIEW/findings.md`, on PR 823 `claude/native-transport-decision` `985f1eb9a`.
Holding: every brief item placed; the three sources fetched again, sha256 equal, quotes verbatim (BCD 8.1.14 change_event, Chromium 159 session and context files, SIGCOMM 2017 §7.2); the numbers traced to their pages and fixtures; migration credited only X(F) − X(f), as NM §4 gives; line docs and links pass on app-options merged with the branch; docs only.
B1 (the brief's first attack): on iOS the page kept is not today's page: ios-shell.md gives the relay or shared memory, not both, so the guard relaxed (an open owner decision) and the decoders on one thread; the page prices the iPhone only by memory and paint, owes no decode time, and gates iOS on an iPhone sitting though no Apple device is at hand.
B2: noticing, step 1's first reason, is weighed without Android's own signal: Chrome Android and WebView have `change`, and the downloader already holds a dial on it (cfg.networkChange, untimed on a phone), while Safari has none and iOS is deferred; the plain words credit "the phone switching" where network-change.md §8 measured the OS at about 0.2 s of 1.6–2.7 s, and S to the ready connection where holding mobile up gives it to a move too.
Minors m1–m3 (2–7 % not 2–8 %; Safari's wait is runners' behaviour; a path probed ahead not priced, quinn cannot) for the gathering row.
Appended: NATIVE-TRANSPORT-DECISION-FIX and its review, not before 12-24 20:40. The line doc moves with the fix (this review owns no branch).
In plain words: the decision page is careful and its sources check out, and it is right that moving the connection matters less than noticing the change and keeping a second one ready. But on an iPhone our page inside an app loses its decoders' threads, a cost not on the list to measure, with no iPhone at hand; and on Android the browser already tells our page of a change and our client can act on it, so the app's first advantage is largest on the iPhone the advice puts off. The fix rewrites those parts; the direction may stand.
