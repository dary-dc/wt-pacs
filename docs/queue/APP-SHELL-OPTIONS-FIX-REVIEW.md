state: done
started: 2026-12-20 19:30 UTC
heartbeat: 2026-12-20 19:32 UTC
by: aGeWcS8e
outputs: findings in docs/queue/APP-SHELL-OPTIONS-FIX-REVIEW.md (claude/work-ledger 3a79226c6); PR 575 reviewed at 5e7b8c6dd, not merged

## Findings

Read at `5e7b8c6dd` (PR 575, draft, into `claude/release-v0`), 2026-12-20, by a session that wrote neither the evidence
nor the fix; `git diff af59be27a..5e7b8c6dd` read whole: two files, `docs/native/evidence/app-shell-options.md` and
`docs/lines/native.md`, every hunk tied to a finding; nothing else changed.
**Quotes:** every new or changed quote (S11's `@RequiresFeature` and date, S18's 2025-09-29 update, S21's 2.5.2, 4.7,
4.7.2 and date, S23's two methods and version, S24, S25 and its date, S26's text, status, milestones and update date)
re-fetched 2026-12-20 with curl (S26 through its JSON API) and found verbatim after whitespace, tag and quote-mark
normalisation. No misquote.

* **B1 closed:** `check_links.py` "3 unresolved" on `5e7b8c6dd` and on `claude/release-v0` (both run here);
  `b09888154` exists, holds `docs/transport/evidence/network-change.md`, and is on `claude/network-change-theory`;
  `check_personal_paths.sh` "no personal path".
* **M1 closed, and answered with a source:** R now counts the metadata and transport-file fetches (`client/viewer/head.js:9-10,
  15, 30`), the re-read before a re-dial (`followTransportFile`, `client/transport/downloader.js:800, 812`), the
  `"client"` the transport file names (`head.js:39`), isolation headers, those fetches unmigrated, and `--raw-quic`.
  The review's "README.md, top" for the flag was wrong: README.md does not name it; WIRE.md §The raw QUIC mapping does
  (line 438), as the fix cites. "The client's code still does not change" is labelled derived.
* **M2 closed:** 2.5.2, 4.7 and 4.7.2 quoted beside 4.2; called review judgements, not hard constraints; "the relay is
  such a technology" labelled derived, bundled code "the safe reading" labelled theory.
* **M3 closed:** desktop written **not found** (S8 names none); the web sourced (S24); ruled-out cell "nothing";
  recommendation and plain words say "the only shell found whose official pages name both".
* **m1 closed:** S18's update quoted; S26 read (Proposed, desktop and Android 147, WebView none, updated 2026-03-24);
  shipped or not, and WebView's gating, written not found.
* **m2 closed:** S11's annotation and S25's `isFeatureSupported` quoted; the probe (§8) reports it and the WebView version.
* **m3 closed:** §4 says quinn watches nothing, the relay supplies the signal, and no iOS CI (quic.md §2).
* **n1 (minor, new):** §4's body puts S23's sentence "Allows the endpoint’s address to be updated live, ..." on
  `Endpoint::rebind`; docs.rs gives it to `rebind_abstract`, and `rebind` reads "Switch to a new UDP socket See
  Endpoint::rebind_abstract() for details." S23 itself attributes both right. The meaning holds (`rebind` defers to
  it); the attribution in the body is one word off. Not a blocker.
* **n2 (the ledger, not the work):** APP-SHELL-OPTIONS-FIX's Resume line carries a second, later time than its stamp
  ("19:27 UTC: 19:40 UTC"), as the review's n1 found for the first row.

Verdict: every finding of APP-SHELL-OPTIONS-REVIEW closed or answered with a source; no blocker; no fix row appended.
Not merged (the row says so).

## Resume

2026-12-20 19:30 UTC: claimed; findings and FIX result read; diff af59be27a..5e7b8c6dd (2 files) to read whole. Next: read diff, re-fetch new quotes (S11 RequiresFeature, S18 update, S21 2.5.2/4.7/4.7.2, S23 quinn rebind, S24 Capacitor web, S25 isFeatureSupported, S26 chromestatus), check_links count vs claude/release-v0.
2026-12-20 19:30 UTC: claimed. Next: the brief.

## Result

Done 2026-12-20: blind review of APP-SHELL-OPTIONS-FIX at `5e7b8c6dd` (PR 575, draft into `claude/release-v0`); not merged, as the row says. Findings in §Findings above.
Diff `af59be27a..5e7b8c6dd` read whole: two files, every hunk tied to a finding, nothing else changed.
Quotes: every new or changed quote (S11, S18, S21, S23–S26) re-fetched 2026-12-20 and found verbatim; page dates match.
B1 closed: `check_links.py` 3 unresolved on the branch and on `claude/release-v0`; personal-path check clean.
M1, M2, M3, m1, m2, m3 closed, each with its source; M1's `--raw-quic` rightly cited to WIRE.md, the review's README.md pointer having been wrong.
n1 (minor, not a blocker): §4's body gives quinn's "Allows the endpoint's address to be updated live" to `rebind`; docs.rs gives it to `rebind_abstract` (S23 itself is right).
No blocker: no fix row appended.
Fixtures and limits: documents only, nothing built or run; quotes checked by string match after whitespace, tag and quote-mark normalisation; repo read at `5e7b8c6dd`; the gate not run (no code changed).
In plain words: the corrections asked for are all in and correctly sourced; the study now counts the app's whole job, Apple's update rules and Chrome's coming prompt for local WebSockets, and its recommendation (Tauri with a local relay, provisional on a two-phone probe) stands. One quoted sentence is pinned on the wrong one of two neighbouring functions, harmless to the meaning.
Owner: nothing new; the study's own two decisions stand.
