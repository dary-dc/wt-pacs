state: done
started: 2026-12-26 18:44 UTC
heartbeat: 2026-12-26 18:49 UTC
by: L23vZpc8
outputs: docs/queue/HOW-THE-APP-IS-STACKED-REVIEW/findings.md; not ready: fix rows appended; PR 1016 not merged

## Plan

Decided: a blind read of `docs/app/how-the-app-is-stacked.md` at `5b6a61451` (claude/how-the-app-is-stacked), as its brief and §Reviews ask; nothing run.
(1) Reader's eye: each term in order of first use; a term used before it is explained, or a sentence that needs mobile knowledge the page does not give, is a finding.
(2) Each drawing against its prose, [pow] at `0daf67277`, [wt] at `ef3b0ed79` with its fix at `37119c864`, [srn] at `0a71b65ed`, and each source quote re-opened where the fetcher allows.
(3) The brief's own list (each class one drawing, each route one frame and one finger, ten questions) and the 18:17 rule: no claim a review refuted.
(4) glossary, README pointer and line-doc diff; links and comment budget on a scratch merge onto claude/app-docs-gather.
Ends "ready to merge: branch, commit" or fix rows; findings in docs/queue/HOW-THE-APP-IS-STACKED-REVIEW/findings.md.

## Resume

2026-12-26 18:48 UTC: Findings pushed (B1, B2, M1, M2, m1-m7); fix row and review appended; next: ledger done
2026-12-26 18:46 UTC: Sources A1-A4, G1-G6, F1, D1, R1, M1, M2, U1 re-opened: all quotes hold (G1's 'at any time' is from the receiver example); next: README §A, link-share-or-pass, glossary diff, scratch-merge checks, findings
2026-12-26 18:44 UTC: Plan pushed; next: read the page against [pow], [wt]+fix, [srn] and their findings, then the sources
2026-12-26 18:44 UTC: claimed. Next: the brief.

## Result

Done 12-26: blind review of `docs/app/how-the-app-is-stacked.md` on `claude/how-the-app-is-stacked` at `5b6a61451` (PR 1016, into `claude/app-docs-gather`). **Not ready to merge.** Read, not run. Findings: `docs/queue/HOW-THE-APP-IS-STACKED-REVIEW/findings.md`. Fix row HOW-THE-APP-IS-STACKED-FIX and its review appended.
Held: every quote of A1–A4, G1–G3, G5, G6, F1, D1, R1, M1, M2, U1 re-opened 12-26 (*source*: HTML stripped to text by a script; Apple's pages by their documentation JSON). Routes A–D against [pow] at `0daf67277` and §6 against README §A agree. The brief's list is complete, and no claim a review refuted is repeated.
B1: names collide (`CLAUDE.md` §Names). The glossary's new *renderer* is already the WebGL painter's renderer (status line; `view-worker.js` l. 67). *Relay* points to a glossary row that has no such word (the glossary says *QUIC part*). *Shell* is defined again beside *app shell*.
B2: class (a)'s drawing puts the engine and our page in the app's process. [wt] at its fix `37119c864` reads Cefrium's renderers as Android services. No source says the page shares the app's memory.
M1: [wt] and [srn] are cited before their reviewed fixes (`37119c864`, `4882f9218`), so Cefrium's version is called "not read" and what Hermes runs is listed short. The seven work-ledger finding citations collide with the source label M1.
M2: terms that need mobile knowledge the page does not give: scene, cached process, Impeller, XAML, BrowserEngineKit, the named engines and packers, wgpu, native surface, Metal, Vulkan, handover, and why every iPhone link waits on the page's main thread.
Minors m1–m7: the *measured* label missing from the legend, a G1 quote taken out of its passage, the iOS "UI thread", route 0's decoders, A's survival and network-news places, D's finger, a typo.
Checks on a scratch merge onto `863b412e6`: clean; links 4 (the base's 4); comment budget ok; `app.md` 12 283 bytes. The personal-path step was already red on the base, not from this change. The full gate and CI did not run (documents only). No line doc changed (not this review's branch).
APP-ROUTES-JOINED needs this review done but not HOW-THE-APP-IS-STACKED-FIX-REVIEW: whoever joins should wait for it.
For the owner: the page explains phone apps well, and its quotes and route drawings check out. Before it merges, three fixes: (1) one of its new words, "renderer", already means something else in our viewer; (2) one drawing wrongly shows a bundled browser engine sharing the app's memory; (3) it cites two pages from before their corrections. About twenty phone terms also need a short clause where they first appear. A fix row is queued.
