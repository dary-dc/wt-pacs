state: done
started: 2026-12-24 21:50 UTC
heartbeat: 2026-12-24 21:54 UTC
by: 9EJyFnx5
outputs: claude/work-ledger 413cdc4eb, findings; PR 823 reviewed at a241c0f99, not merged

## Resume

2026-12-24 21:52 UTC: Checked: network-change §8 quote (condition dropped), downloader dial, ad333f40f/isolation-need, ios-shell quote, WebKit+bug+WWDC refetched (WWDC sha differs, sentence holds). Draft finding: Android residual gain if dial fast <1 s, branch unstated. Next: NM §2 probe, merged-tree size, write review.md.
2026-12-24 21:51 UTC: Read brief, findings, the fix diff 985f1eb9a..a241c0f99. Next: verify each changed claim against its source, refetch WebKit and WWDC22, write docs/queue/NATIVE-TRANSPORT-DECISION-FIX-REVIEW/review.md on the ledger.
2026-12-24 21:50 UTC: claimed. Next: the brief.

## Result

Done, blind review of PR 823 at `a241c0f99` (`claude/native-transport-decision`): one blocker, not ready, not merged; findings in `docs/queue/NATIVE-TRANSPORT-DECISION-FIX-REVIEW/findings.md`.
Held: the first review's B1 is closed (on iOS the page kept runs its decoders on one thread for good; harmless today, checked against `ios-shell.md`, `ad333f40f`, `isolation-need.md` and `av1-dav1d.js`; no iPhone at hand, iOS undecided). Its m1–m3 and the coordinator's (a)–(c) are closed. Nothing else changed: two files, docs only. WebKit's sentence, bug 185697 (NEW, 2018-05-16) and WWDC22 10078's sentence fetched again and verbatim; WWDC's page hashes differently (n1). Line docs within 12 288 bytes; links: the base's 3 unresolved.
B1 (the attack put first): Android-first has a stated reason (documented, phone at hand). But the page's own numbers put Android's gain past noticing at about S + T + 2.1R ≤ about 0.8 s if the page's dial on `change` is fast (*derived*: one S23; S conditional). The plain words still promise "seconds", call the noticing gain the whole app's gain, and on iOS "the whole wait". Neither outcome of the dial's timing is tied to building on Android.
Appended: NATIVE-TRANSPORT-DECISION-FIX-2 and its review. m1–m3, n1 are for the gathering row.
SIMPLIFY-AT-NATIVE and ZERO-RTT-AT-OPEN wait on this row and edit the same page. They are now due beside FIX-2, so the coordinator may want them to wait on FIX-2-REVIEW.
For the owner: the fix did what was asked. On why Android goes first, the page's own figures say an Android app may gain well under a second over the browser if our page already reacts fast to Android's signal. Android can still go first, as the place to build and try the shared network part with a phone in hand, but the page should say that, and say what the cheap Android test's result means for building.
