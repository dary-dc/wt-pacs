state: done
started: 2026-12-24 23:03 UTC
heartbeat: 2026-12-24 23:14 UTC
by: pPbcDyXf
outputs: claude/safari-migration-official, 1c6f971c0, PR 843

## Resume

2026-12-24 23:13 UTC: §6 written and pushed at ea227aefa on claude/safari-migration-official (design.md line moved). Next: draft PR into claude/release-v0, line doc, scratch-merge line-doc size check, gate --quick, done.
2026-12-24 23:10 UTC: Searched so far (nothing pushed yet but status): Apple WWDC21 10094, WWDC22 10078, WWDC25 250, tech talk 111378, NWParameters.MultipathServiceType doc, Safari notes 26.4-27.4 beta, STP 225-260, WebKit main commits since 2024-06 (scratch clone), WebKit bugzilla 132 WebTransport bugs, w3c/webtransport and webtrans issues, blink-dev draining intent. Next: Apple forum threads, Chromium tracker, write §6 of apple-network-change.md.
2026-12-24 23:03 UTC: Branch claude/safari-migration-official at 2b7610d05 (release-v0 tip). Next: search the places in the brief, write a new section of docs/transport/evidence/apple-network-change.md, draft PR into claude/release-v0.
2026-12-24 23:03 UTC: claimed. Next: the brief.

## Result

Done: `docs/transport/evidence/apple-network-change.md` §6 on `claude/safari-migration-official` 1c6f971c0, draft PR 843 into `claude/release-v0`; design.md's one line and the transport line doc moved.
Searched 2026-12-24 (source, verbatim): WWDC21 10094, WWDC22 10078, WWDC25 250, Apple tech talk 111378, the MultipathServiceType page; Safari notes 26.4 to 27.4 beta, STP 225-260; WebKit main commits 2024-06-01 to 2136abd80bb0; 132 WebKit WebTransport bugs; standards-positions; Apple's forum QUIC tag; w3c/webtransport and webtrans issues and minutes; blink-dev, web-transport-dev, chromestatus; the QUIC interop runner.
Verdict: no Apple, WebKit or Chromium sentence says whether Safari's HTTP/3 or WebTransport moves to a new network. Apple speaks of apps only, in two voices: WWDC22 "To opt in, set the multipathServiceType property to .handover"; WWDC25 interface transitions "without you having to do anything at all". The claim stays read from WebKit's source and seen on macOS; it cannot be quoted.
No defect or waste found, so no fix row; the action is the question, written ready to post at §6's end (neutral, no product or person). Nothing was posted.
Limits: a search, not a run; Apple forum threads answered with a verification page or 429 (titles only); Chromium's issue tracker not searchable from here; WebKit commits from 2024-06 only. Gate: the container lacks the WASM build, so the docs steps ran by hand (comment budget, line-doc size, links: the 3 unresolved are release-v0's own, personal paths), log in docs/queue/SAFARI-MIGRATION-OFFICIAL/gate.log; CI's run to be read by the review.
For the owner, in plain words: we looked for Apple, WebKit or Chrome's team saying in writing whether Safari keeps a connection when a phone changes network. Nobody has said it, either way. Apple's talks only cover apps, and they disagree: one says an app has to turn the feature on, a later one says it happens without the app doing anything. So "Safari drops the connection" is still what we read in WebKit's code and saw on two Macs: well supported, but not quotable.
Owner decision: post §6's question to WebKit's bug tracker or Apple's developer forum, or not.
