state: done
started: 2026-12-23 13:11 UTC
heartbeat: 2026-12-23 13:15 UTC
by: V46LNhYG
outputs: docs/queue/APP-TRIALS-COMPARED-REVIEW/review.md; fix rows APP-TRIALS-COMPARED-FIX(-REVIEW)

## Plan

Decided: a blind review of `claude/app-options` 8e7b4e6b5..fa81835a6 (PR 707), the row's own commits, against APP-TRIALS-COMPARED's brief and §Reviews; not merged.
1. Brief checklist on §5 and the front page: every way of §4 present, one frame each (the brief's thirteen items), Android and iOS apart, iOS stacks at a switch from Apple's and WebKit's pages, trials as "shown possible on" only, loopback against `local-link-cost.md` §6, drawing thread labelled theory, 4.1 f owed, no unsourced ranking, owner's choices last.
2. Numbers and quotes: each figure cited from `local-link-cost.md` §6 and the trial pages recomputed from its source; the new sources O65–O80 spot-checked against the pages they quote.
3. Advocates: one subagent per way (grouped where small), none of which wrote the page, each arguing its way's best case against its frame; a finding stands only when it cites a source or the page's own text.
4. Line-doc size and links on a scratch merge onto `claude/app-frameworks`.
Ends "ready to merge: claude/app-options, <commit>" or a fix row and its review appended to the queue file; minors gathered as §Rules says.

## Resume

2026-12-23 13:14 UTC: Advocates a–d (9 minors) and RN/Flutter/Compose/MAUI/Rust (3 blockers confirmed: Flutter emulator time, Flutter paint-thread con from the build, MAUI iOS interop 'not found' vs Xamarin.iOS __Internal) in. Waiting on e,f+5.12 advocate. Next: review.md + fix rows.
2026-12-23 13:12 UTC: Own checks done (rows complete, line docs within size on scratch merge /tmp/wt-merge). 3 advocate subagents running. Next: fold findings into docs/queue/APP-TRIALS-COMPARED-REVIEW/review.md.
2026-12-23 13:12 UTC: Own checks: every way 5.1–5.11 has the brief's rows; line docs within 12 288 on scratch merge onto claude/app-frameworks (/tmp/wt-merge). 3 advocate subagents running (a–d+5.13; e,f+5.12; RN/Flutter/Compose/MAUI/Rust). Next: fold findings into docs/queue/APP-TRIALS-COMPARED-REVIEW/review.md.
2026-12-23 13:11 UTC: Plan pushed. Review tree /tmp/wt-review at fa81835a6. Next: advocates (subagents) per way on §5, own checks of the brief, numbers, sources; review.md under docs/queue/APP-TRIALS-COMPARED-REVIEW/.
2026-12-23 13:11 UTC: claimed. Next: the brief.

## Result

Blind review of `claude/app-options` 8e7b4e6b5..fa81835a6 (PR 707): `docs/queue/APP-TRIALS-COMPARED-REVIEW/review.md`. Three advocates (sessions that wrote none of it) for the page-kept a–d and §5.13, e, f and §5.12, and the five no-web-view ways; every blocker re-read at its line.
Not ready to merge: five blockers. B1 Network.framework's QUIC has an Apple-documented move (WWDC22 10078: "Enable connection migration on NWParameters for QUIC", `.handover`), where §5.12, §5.1 iOS and the README say none is found; the page's own `apple-network-change.md` l.365 agrees with Apple. B2 §5.5 iOS versions and not-known cells empty. B3 Flutter's painter start quoted as an emulator time. B4 Flutter's "paint on the screen's thread" is the trial's build, not the way's con (its own cell says off-main "not tried"). B5 .NET MAUI's C#-to-Rust on iOS "not found", though Microsoft's Xamarin.iOS page documents `__Internal` for static libraries (scope: the predecessor).
Sixteen minors, m1–m8 facts (among them "the slowest link timed" is false against `local-link-cost.md` §6; copies on mixed bases; MAUI floors are .NET 11's).
Holding: the brief's rows in every frame, the trials as "shown possible on" with working links, most quotes (O65–O80 checked), 4.1 f owed, line docs within 12 288 bytes on a scratch merge onto `claude/app-frameworks`. Nothing rerun; documents only, no gate run.
Fix row APP-TRIALS-COMPARED-FIX and APP-TRIALS-COMPARED-FIX-REVIEW appended.
In plain words: the comparison is mostly right, but on iPhone Apple documents a way for an app's own QUIC connection to move that the page says doesn't exist, Flutter is charged with a trial's choice, and MAUI with a gap Microsoft's pages fill. A fix corrects these without rerunning anything.
