state: done
started: 2026-12-24 21:42 UTC
heartbeat: 2026-12-24 21:46 UTC
by: GMoKWagq
outputs: claude/native-transport-decision a241c0f99, PR 823

## Resume

2026-12-24 21:45 UTC: Pushed a241c0f99 on claude/native-transport-decision (B1 B2 m1-m3 and the coordinator's a-c). Next: merged-tree line-doc size + check_links onto claude/app-options, PR 823 body, ledger done.
2026-12-24 21:43 UTC: Read brief, findings B1 B2 m1-m3, page at 985f1eb9a; sources refetched (webkit tracking-prevention bf1b8606feb2, WWDC22 10078 6fddcaa76327, bug 185697 NEW 2018-05-16). Next: edit docs/app/decision.md in place on claude/native-transport-decision, push, update PR 823.
2026-12-24 21:42 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/decision.md` corrected in place on `claude/native-transport-decision` a241c0f99 (PR 823, draft into `claude/app-options`); docs only, nothing built or run.
B1: §plain words, §4, §6 and the table say that on iOS the page kept is the app-served page, never isolated, so its decoders stay on one thread for good ("either the relay or shared memory, not both", `ios-shell.md`, simulator). The brief's "guard still an owner decision" is out of date: the client starts without isolation since `ad333f40f` (`isolation-need.md`) and opens its decoder with one thread, so nothing changes today; the loss is a future threaded decoder (*theory*). Single-threaded decode time on an iPhone added to owed item 3 and step 4's cheapest thing; no iPhone at hand, iOS undecided.
B2: noticing per platform net of the browser's: Android against the page's dial on `change` (`cfg.networkChange`, untimed on a phone), iOS against nothing (WebKit's quote); that dial on the phone is step 1's cheapest thing for Android (new owed item 4, no build); Android-first rests on documentation, a phone at hand and trials run; `S` ≤ about 0.2 s (network-change §8) credited to mobile held up (*NM* §4 `S_b`).
m1 (2–7 %), m2 (runners' behaviour only), m3 (no probe before the move in quinn 0.11) closed. The coordinator's (a) computers: no browser product, their own question; (b) UDP-blocked networks: one check, not a loss; (c) WebKit and WWDC22 sentences fetched again 2026-12-24 (sha256 `bf1b8606feb2`, `6fddcaa76327`; bug 185697 NEW since 2018-05-16), Safari's own non-opt-in labelled *our reading*.
Checked: merged onto `claude/app-options` clean; line docs within 12 288 bytes (app.md 3 326); links: the base's 3 unresolved. Gate not run (docs only).
For the owner: the page now says that on an iPhone our page inside an app works as today but can never use a faster multi-threaded decoder, and that nothing about the iPhone can be decided until one is in hand. On Android the browser already tells our page when the network changes, so an app's first advantage is smaller there than on the iPhone; the cheapest next step is to time our page's own reaction on the Android phone, which needs no app. Android still goes first because it is documented, testable and at hand, not because it gains most.
