state: done
started: 2026-12-23 13:39 UTC
heartbeat: 2026-12-23 13:42 UTC
by: 9QAXWbFS
outputs: findings docs/queue/APPLE-VERSIONS-FLOOR-REVIEW/findings.md; fix brief corrected 049d0a38b; ready to merge claude/apple-versions-floor feee5a2a9 (PR 743)

## Plan

Decided: whether PR 743 (`claude/apple-versions-floor`, `feee5a2a9`) does APPLE-VERSIONS-FLOOR's brief, blind (this session wrote none of it).
Checks, simplest first: (1) the diff against `claude/release-v0` touches documents only and nothing outside the brief;
(2) the rule stated once, in the document that owns browser support; (3) every sourced claim re-read at its source
(browser-compat-data for `createWritable`, WebKit's notes for WebTransport in 26.4) and quoted verbatim;
(4) the 26.0 to 26.3 claim re-read in the client code (`head.js`, the `ts` client's dial, `firstDial`);
(5) remaining text that still names iOS below 26 as a target searched for (`grep -rn "iOS 1[0-9]\|18\.6"` in docs and client);
(6) the macOS paragraph against `safari-session.md`; (7) the gate's docs steps and the line-doc size step on a scratch merge onto
`claude/release-v0`. Ends "ready to merge: branch, commit" or fix rows (a doc-wording finding alone is a minor, no fix row).

## Resume

2026-12-23 13:41 UTC: 13:58 UTC: B1 found (fix brief's step 1 never holds on the deployment: transport file names ts); fix brief corrected at 049d0a38b. Sources verified (BCD createWritable 26, WebTransport 26.4; WebKit quote in safari-session.md). Next: grep for iOS<26 as target, line-doc size on scratch merge, result.
2026-12-23 13:39 UTC: claimed. Next: the brief.

## Result

Done, blind review of PR 743 (`claude/apple-versions-floor` `feee5a2a9`). Ready to merge: `claude/apple-versions-floor`, `feee5a2a9`. Findings: `docs/queue/APPLE-VERSIONS-FLOOR-REVIEW/findings.md`.
* Checked: documents only; the rule once in `CLIENTS.md`; browser-compat-data re-read (createWritable Safari 26, WebTransport Safari 26.4); the WebKit quote verbatim; the 26.0–26.3 error path read in the code (not run); the macOS claims as `safari-session.md` measured them; no older iOS left as a target.
* Scratch merge onto `claude/release-v0`: no conflict; line docs within budget (client 12 276 of 12 288); the same 3 unresolved links as the base; no personal path. The rest of the gate was not run (docs only).
* B1 is in the appended fix brief, not in the PR. The deployment's transport file always names `ts` (`deploy/server-start.sh`, `CLIENT` defaults to `ts`). So "switch to ws only when no client is named" would not change what a plain link shows. Corrected in APPLE-VERSIONS-FLOOR-FIX's brief at `049d0a38b`, before that row was taken. No new row.
* Minors m1–m3: a branch pointer, the Decided row's "whose" and label, an unlabelled *derived*.
* Fixtures and limits: code and docs read only; no browser, Apple device or simulator.
In plain words: the document is right about which iPhones are targeted and what that settles. The queued fix for the gap was aimed at a case the live site never reaches, because the site always names the client. It now names the case the site does hit: the page switches to the WebSocket when the browser has no WebTransport, unless the link asks for a client by name.
