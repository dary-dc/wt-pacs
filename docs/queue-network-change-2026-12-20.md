# 2026-12-20: what a network change costs, and what connection migration is worth

Opened by the coordinating session at the owner's word. The standing rules of [`queue-2026-11-30.md`](queue-2026-11-30.md), its
amendments and the worker's procedure it cites ([`queue-2026-11-24.md`](queue-2026-11-24.md)) hold here unchanged, the review fix
loop included. Documents only: nothing is built or run, nothing holds the lab host, nothing is merged; the owner reads both studies
and then chooses what is measured.

**Added 2026-12-21 at the owner's word** (the rows from MIGRATION-BY-PLATFORM-FIX on): the studies' corrections, the
mechanisms of migration and where each is implemented, a theory and a tool for each of the two empirical arms (native
reconnect against native migration; the browser client inside an Android app), the tools that split a switch's wait, and the
design of a client that migrates. Three rows build lab tools; none touches the product's code paths with an option on,
none holds the lab host, and nothing here merges: the owner reads first. The owner's words: no provisional recommendation; the
best viable design, then built; ideas that keep the current client are wanted; browser-first may not meet the product's goal
(migration in a browser is HTTP/3 on Android Chromium only) and is for the team to weigh.

Closes 2026-12-27 23:59 UTC. What merges, and by whom: §Merges.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| NETWORK-CHANGE-THEORY | 12-20 00:00 | — | `claude/network-change-theory` from `claude/migration-official`: `docs/transport/evidence/network-change.md`; its status file; draft PR | 12-24 12:00 |
| NETWORK-CHANGE-THEORY-REVIEW | 12-20 00:00 | NETWORK-CHANGE-THEORY done | blind; every derivation redone, every quote re-fetched; findings in its status file; not merged | 12-25 12:00 |
| NETWORK-CHANGE-THEORY-FIX (appended by NETWORK-CHANGE-THEORY-REVIEW, 12-20: blockers B1, B2; n1-n8) | 12-20 20:00 | NETWORK-CHANGE-THEORY-REVIEW done | `claude/network-change-theory`, pulled first; PR 576 updated; its status file; documents only, not merged | 12-24 12:00 |
| NETWORK-CHANGE-THEORY-FIX-REVIEW (appended by NETWORK-CHANGE-THEORY-REVIEW, 12-20) | 12-20 20:00 | NETWORK-CHANGE-THEORY-FIX done | blind; findings in its status file; not merged | 12-26 12:00 |
| APP-SHELL-OPTIONS | 12-20 00:00 | — | `claude/app-shell-options` from `claude/release-v0`: `docs/native/evidence/app-shell-options.md`; its status file; draft PR | 12-24 12:00 |
| APP-SHELL-OPTIONS-REVIEW | 12-20 00:00 | APP-SHELL-OPTIONS done | blind; every quote re-fetched; findings in its status file; not merged | 12-25 12:00 |
| MIGRATION-BY-PLATFORM (added 12-20 19:20 at the owner's word) | 12-20 19:20 | — | `claude/migration-by-platform` from `claude/migration-official`: a dated section of `docs/transport/evidence/connection-migration.md`; its status file; draft PR | 12-24 12:00 |
| MIGRATION-BY-PLATFORM-REVIEW | 12-20 19:20 | MIGRATION-BY-PLATFORM done | blind; every quote re-fetched; findings in its status file; not merged | 12-25 12:00 |
| APP-SHELL-OPTIONS-FIX | 12-20 00:00 | — | `claude/app-shell-options` (PR 575): APP-SHELL-OPTIONS-REVIEW's B1, M1–M3, m1–m3 closed in `docs/native/evidence/app-shell-options.md`; its status file | 12-25 12:00 |
| APP-SHELL-OPTIONS-FIX-REVIEW | 12-20 00:00 | APP-SHELL-OPTIONS-FIX done | blind; each finding's closure checked, every new or changed quote re-fetched; findings in its status file; not merged | 12-26 12:00 |
| MIGRATION-BY-PLATFORM-FIX (added 12-21 at the owner's word: verify before trusting) | 12-21 13:00 | MIGRATION-BY-PLATFORM-REVIEW done | `claude/migration-by-platform` (PR 577), pulled first: the review's M1, m1, m2, n1, n2 closed in `docs/transport/evidence/connection-migration.md` §6, `design.md`, the line doc; its status file | 12-23 12:00 |
| MIGRATION-BY-PLATFORM-FIX-REVIEW | 12-21 13:00 | MIGRATION-BY-PLATFORM-FIX done | blind; each finding's closure checked, every new or changed quote re-fetched; findings in its status file; not merged | 12-24 12:00 |
| MIGRATION-MECHANICS | 12-21 13:00 | — | `claude/migration-mechanics` from `claude/migration-official`: `docs/transport/evidence/migration-mechanics.md`; its status file; draft PR | 12-23 12:00 |
| MIGRATION-MECHANICS-REVIEW | 12-21 13:00 | MIGRATION-MECHANICS done | blind; every quote re-fetched, every source-code claim re-read at its tag; findings in its status file; not merged | 12-24 12:00 |
| NATIVE-MIGRATION-THEORY | 12-21 13:00 | — | `claude/native-migration-theory` from `claude/release-v0`: `docs/native/evidence/native-migration.md` with the pre-registered protocol; its status file; draft PR | 12-23 12:00 |
| NATIVE-MIGRATION-THEORY-REVIEW | 12-21 13:00 | NATIVE-MIGRATION-THEORY done | blind; every derivation redone, every quote re-fetched; findings in its status file; not merged | 12-24 12:00 |
| NATIVE-MIGRATION-THEORY-FIX (appended by NATIVE-MIGRATION-THEORY-REVIEW, 12-21: blockers B1-B4; M1, M2, m1-m4, n1-n4) | 12-21 15:30 | — | `claude/native-migration-theory`, pulled first; PR 582 updated; its status file; documents only, not merged | 12-23 20:00 |
| NATIVE-MIGRATION-THEORY-FIX-REVIEW (appended by NATIVE-MIGRATION-THEORY-REVIEW, 12-21) | 12-21 15:30 | NATIVE-MIGRATION-THEORY-FIX done | blind; each finding's closure checked, every derivation and new quote redone; findings in its status file; not merged | 12-24 20:00 |
| NATIVE-MIGRATION-CLI | 12-21 13:00 | — | `claude/native-migration-cli` from `claude/release-v0`: `lab/switch-client/`; its status file; draft PR | 12-23 20:00 |
| NATIVE-MIGRATION-CLI-REVIEW | 12-21 13:00 | NATIVE-MIGRATION-CLI done | blind; the code read whole, the emulated check re-run, mutants of its own; findings in its status file; not merged | 12-24 20:00 |
| NATIVE-MIGRATION-CLI-FIX (appended by NATIVE-MIGRATION-CLI-REVIEW, 12-21: blocker B1; M1–M3, m1–m4) | 12-21 15:30 | — | `claude/native-migration-cli` (PR 585), pulled first: the findings closed in `lab/switch-client/`, each tested and mutated; its status file; not merged | 12-24 20:00 |
| NATIVE-MIGRATION-CLI-FIX-REVIEW (appended by NATIVE-MIGRATION-CLI-REVIEW, 12-21) | 12-21 15:30 | NATIVE-MIGRATION-CLI-FIX done | blind; each finding's closure checked, the new tests mutated, the emulated check re-run; findings in its status file; not merged | 12-26 20:00 |
| NATIVE-MIGRATION-CLI-FIX-2 (appended by NATIVE-MIGRATION-CLI-FIX-REVIEW, 12-21: blocker B2; m1-m3, n1-n2) | 12-21 17:30 | — | `claude/native-migration-cli` (PR 585), pulled first: the findings closed in `lab/switch-client/`, each tested and mutated; its status file; not merged | 12-24 20:00 |
| NATIVE-MIGRATION-CLI-FIX-2-REVIEW (appended by NATIVE-MIGRATION-CLI-FIX-REVIEW, 12-21) | 12-21 17:30 | NATIVE-MIGRATION-CLI-FIX-2 done | blind; each finding's closure checked, the new tests mutated, the shaped no-switch run and the emulated check re-run; findings in its status file; not merged | 12-26 20:00 |
| APP-SHELL-PROBE-THEORY | 12-21 13:00 | — | `claude/app-shell-probe-theory` from `claude/app-shell-options`: a dated section of `docs/native/evidence/app-shell-options.md`; its status file; draft PR into `claude/app-shell-options` | 12-23 12:00 |
| APP-SHELL-PROBE-THEORY-REVIEW | 12-21 13:00 | APP-SHELL-PROBE-THEORY done | blind; every quote re-fetched, every source-code claim re-read at its tag; findings in its status file; not merged | 12-24 12:00 |
| APP-SHELL-PROBE-THEORY-FIX (appended by APP-SHELL-PROBE-THEORY-REVIEW, 12-21: blocker B1; M1, m1-m4, n1-n2) | 12-21 16:00 | — | `claude/app-shell-probe-theory` (PR 581), pulled first: the findings closed in §9 of `docs/native/evidence/app-shell-options.md`; its status file; PR updated | 12-23 12:00 |
| APP-SHELL-PROBE-THEORY-FIX-REVIEW (appended by APP-SHELL-PROBE-THEORY-REVIEW, 12-21) | 12-21 16:00 | APP-SHELL-PROBE-THEORY-FIX done | blind; each finding's closure checked, every new or changed source line re-read at its tag; findings in its status file; not merged | 12-24 12:00 |
| APP-SHELL-PROBE-THEORY-FIX-2 (appended by APP-SHELL-PROBE-THEORY-FIX-REVIEW, 12-21: blocker B2; n1-n2) | 12-21 17:00 | — | `claude/app-shell-probe-theory` (PR 581), pulled first: the findings closed in §9 of `docs/native/evidence/app-shell-options.md` and the line doc; its status file; PR updated | 12-23 20:00 |
| APP-SHELL-PROBE-THEORY-FIX-2-REVIEW (appended by APP-SHELL-PROBE-THEORY-FIX-REVIEW, 12-21) | 12-21 17:00 | APP-SHELL-PROBE-THEORY-FIX-2 done | blind; each finding's closure checked, every new or changed source line re-read at its tag; findings in its status file; not merged | 12-24 20:00 |
| APP-SHELL-PROBE | 12-21 13:00 | — | `claude/app-shell-probe` from `claude/release-v0`: `lab/devices/app-shell-probe/`, the APK as a release asset or the exact commands that build it; its status file; draft PR | 12-23 20:00 |
| APP-SHELL-PROBE-REVIEW | 12-21 13:00 | APP-SHELL-PROBE done | blind; the app's code read whole, the build redone; findings in its status file; not merged | 12-24 20:00 |
| APP-SHELL-PROBE-FIX (appended by APP-SHELL-PROBE-REVIEW, 12-21: blocker B1; M1–M3, m1–m6) | 12-21 16:00 | — | `claude/app-shell-probe` (PR 584), pulled first: the findings closed in `lab/devices/app-shell-probe/`, each tested and mutated; its status file; not merged | 12-24 20:00 |
| APP-SHELL-PROBE-FIX-REVIEW (appended by APP-SHELL-PROBE-REVIEW, 12-21) | 12-21 16:00 | APP-SHELL-PROBE-FIX done | blind; each finding's closure checked, the new tests mutated, the build and smoke redone; findings in its status file; not merged | 12-26 20:00 |
| APP-SHELL-PROBE-FIX-2 (appended by APP-SHELL-PROBE-FIX-REVIEW, 12-21: blocker B1; m1-m2, n1) | 12-21 17:00 | — | `claude/app-shell-probe` (PR 584), pulled first: the findings closed in `lab/devices/app-shell-probe/`, each tested; its status file; not merged | 12-24 20:00 |
| APP-SHELL-PROBE-FIX-2-REVIEW (appended by APP-SHELL-PROBE-FIX-REVIEW, 12-21) | 12-21 17:00 | APP-SHELL-PROBE-FIX-2 done | blind; each finding's closure checked, the build and smoke redone; findings in its status file; not merged | 12-26 20:00 |
| NETWORK-CHANGE-SPLIT-TOOLS | 12-21 13:00 | — | `claude/network-change-split-tools` from `claude/release-v0`: the lab page's rows, the phone's event log, two lab options; its status file; draft PR | 12-23 20:00 |
| NETWORK-CHANGE-SPLIT-TOOLS-REVIEW | 12-21 13:00 | NETWORK-CHANGE-SPLIT-TOOLS done | blind; code read whole, mutants of its own, the gate; findings in its status file; not merged | 12-24 20:00 |
| NETWORK-CHANGE-SPLIT-TOOLS-FIX (appended by NETWORK-CHANGE-SPLIT-TOOLS-REVIEW, 12-21: blocker B1; M1, m1–m5) | 12-21 15:45 | — | `claude/network-change-split-tools` (PR 583), pulled first: the findings closed, each tested and mutated; its status file; not merged | 12-24 20:00 |
| NETWORK-CHANGE-SPLIT-TOOLS-FIX-REVIEW (appended by NETWORK-CHANGE-SPLIT-TOOLS-REVIEW, 12-21) | 12-21 15:45 | NETWORK-CHANGE-SPLIT-TOOLS-FIX done | blind; each finding's closure checked, the new tests mutated, the viewer untouched; findings in its status file; not merged | 12-26 20:00 |
| MIGRATION-IN-FLIGHT (added 12-21 14:40 at the owner's question) | 12-21 14:40 | MIGRATION-MECHANICS done | `claude/migration-mechanics`, pulled first: a section of `docs/transport/evidence/migration-mechanics.md`; its status file; the same draft PR | 12-24 12:00 |
| MIGRATION-IN-FLIGHT-REVIEW | 12-21 14:40 | MIGRATION-IN-FLIGHT done | blind; every quote re-fetched, every source-code claim re-read at its tag; findings in its status file; not merged | 12-25 12:00 |
| MIGRATION-IN-FLIGHT-FIX (appended by MIGRATION-IN-FLIGHT-REVIEW, 12-21: blocker B1; m1–m3, n1–n3) | 12-21 15:20 | — | `claude/migration-mechanics`, pulled first: §5 of `docs/transport/evidence/migration-mechanics.md` read on `claude/release-v0`'s server; its status file; PR 579 updated; not merged | 12-24 20:00 |
| MIGRATION-IN-FLIGHT-FIX-REVIEW (appended by MIGRATION-IN-FLIGHT-REVIEW, 12-21) | 12-21 15:20 | MIGRATION-IN-FLIGHT-FIX done | blind; each finding's closure checked at its tag, the server claims re-read on `claude/release-v0`; findings in its status file; not merged | 12-25 20:00 |
| H3-PHONE-CELL-BUILD (added 12-21 15:00, asked by the phone session) | 12-21 15:00 | — | `claude/h3-phone-cell` from `claude/migration-official` with `claude/h3-outage` merged in: the fetch arm, S for the phone's cells, the outcome reader; its status file; draft PR | 12-23 12:00 |
| H3-PHONE-CELL-BUILD-REVIEW | 12-21 15:00 | H3-PHONE-CELL-BUILD done | blind; code read whole against the protocol, mutants of its own, the dry run redone; findings in its status file; not merged | 12-24 12:00 |
| H3-PHONE-CELL-BUILD-FIX (appended by H3-PHONE-CELL-BUILD-REVIEW, 12-21: blockers B1, B2; M2, m1-m3, n1-n2) | 12-21 17:30 | — | `claude/h3-phone-cell` (PR 586), pulled first: the findings closed, each tested and mutated; the host check if HOST-LOCK is free; its status file; not merged | 12-24 12:00 |
| H3-PHONE-CELL-BUILD-FIX-REVIEW (appended by H3-PHONE-CELL-BUILD-REVIEW, 12-21) | 12-21 17:30 | H3-PHONE-CELL-BUILD-FIX done | blind; each finding's closure checked, the new tests mutated, the dry run re-run; findings in its status file; not merged | 12-25 12:00 |
| SERVER-PORT-CHANGE-WINDOW (added 12-21 17:00, from MIGRATION-MECHANICS) | 12-21 17:00 | — | `claude/server-port-change-window` from `claude/release-v0`: a test, then a fix or an upstream report; `docs/transport/evidence/migration-mechanics.md` gets the measured line; its status file; draft PR into `claude/release-v0` | 12-23 20:00 |
| SERVER-PORT-CHANGE-WINDOW-REVIEW | 12-21 17:00 | SERVER-PORT-CHANGE-WINDOW done | a merging review into `claude/release-v0` if a fix landed and the gate is green, else not merged; mutants of its own | 12-24 20:00 |
| RECONNECT-0RTT (added 12-21 17:00, from NATIVE-MIGRATION-THEORY) | 12-21 17:00 | — | `claude/reconnect-0rtt` from `claude/release-v0`: `docs/transport/evidence/reconnect-0rtt.md`; its status file; draft PR | 12-23 20:00 |
| RECONNECT-0RTT-REVIEW | 12-21 17:00 | RECONNECT-0RTT done | blind; every quote re-fetched, every source claim re-read at its tag; not merged | 12-24 20:00 |
| MIGRATION-HEAD-TO-HEAD-PROTOCOL (added 12-21 17:00, from MIGRATING-CLIENT-DESIGN; need added by MIGRATING-CLIENT-DESIGN-REVIEW: its B2 changes the arms) | 12-21 17:00 | MIGRATING-CLIENT-DESIGN-REVIEW done, MIGRATING-CLIENT-DESIGN-FIX done | `claude/migrating-client-design` (PR 587), pulled first: a protocol section of `docs/native/evidence/migrating-client.md`; its status file | 12-25 12:00 |
| MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW | 12-21 17:00 | MIGRATION-HEAD-TO-HEAD-PROTOCOL done | blind; checked against CLAUDE.md §Measurement; not merged | 12-26 12:00 |
| SPLIT-RUN-PROTOCOL (added 12-21 17:40, asked by the phone session) | 12-21 17:40 | — | `claude/network-change-theory`, pulled first: a §7 of `docs/transport/evidence/network-change.md`, the run of measurements 1 to 4 fixed before any; its status file | 12-23 12:00 |
| SPLIT-RUN-PROTOCOL-REVIEW | 12-21 17:40 | SPLIT-RUN-PROTOCOL done | blind; against CLAUDE.md §Measurement and §6's predictions; not merged | 12-24 12:00 |
| PHONE-SPLIT-DRIVER (added 12-21 17:40, asked by the phone session) | 12-21 17:40 | — | `claude/phone-split-driver` from `claude/network-change-split-tools` (PR 583) with `lab/session-survival/handover.py` from `claude/migration-official`: the phone driver for the split page; its status file; draft PR | 12-23 20:00 |
| PHONE-SPLIT-DRIVER-REVIEW | 12-21 17:40 | PHONE-SPLIT-DRIVER done | blind; code read whole, the dry run redone, mutants of its own; not merged | 12-24 20:00 |
| PHONE-VIEWER-DRIVER (added 12-21 18:30, from the phone session) | 12-21 18:30 | — | `claude/phone-viewer-driver` from `claude/release-v0`: a phone driver that times the deployed viewer on its host's own origin; its status file; draft PR | 12-23 20:00 |
| PHONE-VIEWER-DRIVER-REVIEW | 12-21 18:30 | PHONE-VIEWER-DRIVER done | blind; code read whole, the dry run redone, mutants of its own; not merged | 12-24 20:00 |
| PHONE-VIEWER-DRIVER-FIX (appended by PHONE-VIEWER-DRIVER-REVIEW, 12-21: blocker B1; M1, M2, m1-m4, n1-n3) | 12-21 20:30 | — | `claude/phone-viewer-driver` (PR 591), pulled first: the findings closed in `lab/phone/`, each tested and mutated; the dry run re-run; its status file; not merged | 12-24 20:00 |
| PHONE-VIEWER-DRIVER-FIX-REVIEW (appended by PHONE-VIEWER-DRIVER-REVIEW, 12-21) | 12-21 20:30 | PHONE-VIEWER-DRIVER-FIX done | blind; each finding's closure checked, the new tests mutated, the dry run re-run with reports offered; findings in its status file; not merged | 12-26 20:00 |
| MIGRATION-DOCS-INTO-RELEASE (added 12-21 19:00, the owner: no study on an old base) | 12-21 19:00 | — | `claude/migration-docs` from `claude/release-v0`: the reviewed evidence branches of this queue merged in; its status file; draft PR into `claude/release-v0` | 12-23 12:00 |
| MIGRATION-DOCS-PORT (added 12-21 22:45; unblocks MIGRATION-DOCS-INTO-RELEASE by its option (a)) | 12-21 22:40 | — | `claude/migration-docs` (PR 592), pulled first: the client's address per path row on the release's sampler, then the four waiting branches merged in; its status file; not merged | 12-23 12:00 |
| MIGRATION-DOCS-INTO-RELEASE-REVIEW | 12-21 19:00 | MIGRATION-DOCS-PORT done | a review of `claude/migration-docs` for `claude/release-v0`: every merge read, both sides kept in each docs conflict, the port read line by line, CI green; done means ready, the merge waits for the owner's word (§Merges) | 12-24 12:00 |
| IN-FLIGHT-ON-RELEASE (added 12-21 19:00) | 12-21 19:00 | MIGRATION-DOCS-INTO-RELEASE-REVIEW done | `claude/in-flight-on-release` from `claude/release-v0`, or from `claude/migration-docs` while that is reviewed and not yet merged: `migration-mechanics.md` §5 redone against the release's code; its status file; draft PR | 12-24 12:00 |
| IN-FLIGHT-ON-RELEASE-REVIEW | 12-21 19:00 | IN-FLIGHT-ON-RELEASE done | a review for `claude/release-v0` (§Merges); every code claim re-read at the release's commit | 12-25 12:00 |
| OLD-BASE-AUDIT (added 12-21 19:00) | 12-21 19:00 | MIGRATION-DOCS-INTO-RELEASE-REVIEW done | `claude/old-base-audit` from `claude/release-v0`, or from `claude/migration-docs` while that is reviewed and not yet merged: every claim of this queue's studies read from code at an old base, checked against the release, corrected in place; the stale stream-shape lines corrected; its status file; draft PR | 12-24 20:00 |
| OLD-BASE-AUDIT-REVIEW | 12-21 19:00 | OLD-BASE-AUDIT done | a review for `claude/release-v0` (§Merges); each correction re-read against the release's code | 12-25 20:00 |
| OLD-BASE-AUDIT-FIX (appended by OLD-BASE-AUDIT-REVIEW, 12-22: blocker B1; m1, n1) | 12-22 01:00 | OLD-BASE-AUDIT-REVIEW done | `claude/old-base-audit`, pulled first; PR 600 updated; its status file; documents only, not merged | 12-24 20:00 |
| OLD-BASE-AUDIT-FIX-REVIEW (appended by OLD-BASE-AUDIT-REVIEW, 12-22) | 12-22 01:00 | OLD-BASE-AUDIT-FIX done | a review for `claude/release-v0` (§Merges); each closure re-read against the release's code; nothing else changed | 12-25 20:00 |
| LOCAL-LINK-COST (added 12-21 19:30, the owner) | 12-21 19:30 | — | `claude/local-link-cost` from `claude/release-v0`: `docs/native/evidence/local-link-cost.md`; its status file; draft PR | 12-23 20:00 |
| LOCAL-LINK-COST-REVIEW | 12-21 19:30 | LOCAL-LINK-COST done | blind; every derivation redone, every quote re-fetched; not merged | 12-24 20:00 |
| LOCAL-LINK-COST-FIX (appended by LOCAL-LINK-COST-REVIEW, 12-21: blocker B1; m1-m4, n1-n3) | 12-21 21:00 | LOCAL-LINK-COST-REVIEW done | `claude/local-link-cost` (PR 593), pulled first: the findings closed in `docs/native/evidence/local-link-cost.md` and `local_link_cost.py`; its status file; documents only, not merged | 12-24 20:00 |
| LOCAL-LINK-COST-FIX-REVIEW (appended by LOCAL-LINK-COST-REVIEW, 12-21) | 12-21 21:00 | LOCAL-LINK-COST-FIX done | blind; each finding's closure checked, every new or changed source line re-read at its tag, the bands recomputed; findings in its status file; not merged | 12-25 20:00 |
| CANDIDATE-DISCOVERY (added 12-21 19:30, the owner) | 12-21 19:30 | — | `claude/candidate-discovery` from `claude/release-v0`: `docs/native/evidence/candidate-discovery.md`; its status file; draft PR | 12-23 20:00 |
| CANDIDATE-DISCOVERY-REVIEW | 12-21 19:30 | CANDIDATE-DISCOVERY done | blind, by a session that wrote none of the design; every quote re-fetched; not merged | 12-24 20:00 |
| CANDIDATE-DISCOVERY-FIX (appended by CANDIDATE-DISCOVERY-REVIEW, 12-21: blocker B1; M1-M3, m1-m2, n1) | 12-21 21:00 | — | `claude/candidate-discovery` (PR 596), pulled first: the findings closed in `docs/native/evidence/candidate-discovery.md`; its status file; documents only, not merged | 12-24 20:00 |
| CANDIDATE-DISCOVERY-FIX-REVIEW (appended by CANDIDATE-DISCOVERY-REVIEW, 12-21) | 12-21 21:00 | CANDIDATE-DISCOVERY-FIX done | blind; each finding's closure checked, every new quote re-fetched; any family still missed; not merged | 12-25 20:00 |
| NETWORK-CHANGE-RANKING (added 12-21 19:30, the owner) | 12-21 19:30 | — | `claude/network-change-ranking` from `claude/release-v0`: `docs/transport/evidence/network-change-ranking.md`; its status file; draft PR | 12-23 20:00 |
| NETWORK-CHANGE-RANKING-REVIEW | 12-21 19:30 | NETWORK-CHANGE-RANKING done | blind; every quote re-fetched, every number traced to its source; not merged | 12-24 20:00 |
| NETWORK-CHANGE-RANKING-FIX (appended by NETWORK-CHANGE-RANKING-REVIEW, 12-21: blockers B1, B2; M1, M2, m1–m3, n1–n3) | 12-21 20:55 | — | `claude/network-change-ranking`, pulled first: `docs/transport/evidence/network-change-ranking.md` corrected; its status file; PR 594 updated; not merged | 12-24 20:00 |
| NETWORK-CHANGE-RANKING-FIX-REVIEW (appended by NETWORK-CHANGE-RANKING-REVIEW, 12-21) | 12-21 20:55 | NETWORK-CHANGE-RANKING-FIX done | blind; each finding's closure checked, new sources re-fetched and quoted verbatim; findings in its status file; not merged | 12-25 20:00 |
| PATHS-INVENTORY (added 12-21 19:30, the owner) | 12-21 19:30 | — | `claude/paths-inventory` from `claude/release-v0`: `docs/paths-inventory.md`; its status file; draft PR | 12-23 20:00 |
| PATHS-INVENTORY-REVIEW | 12-21 19:30 | PATHS-INVENTORY done | blind; every path found re-read in the code at the release's tip; whether any was missed; not merged | 12-24 20:00 |
| LOCAL-LINK-PROBE (added 12-21 19:50, the owner: practice after theory) | 12-21 19:50 | LOCAL-LINK-COST-REVIEW done, APP-SHELL-PROBE-FIX-2-REVIEW done | `claude/app-shell-probe` (the probe app), pulled first: its checks extended to what LOCAL-LINK-COST predicts; its status file; the same draft PR | 12-25 20:00 |
| LOCAL-LINK-PROBE-REVIEW | 12-21 19:50 | LOCAL-LINK-PROBE done | blind; code read whole, the build redone, each check against LOCAL-LINK-COST's prediction and refutation; not merged | 12-26 20:00 |
| LOCAL-LINK-PROBE-FIX (appended by LOCAL-LINK-PROBE-REVIEW, 12-21: blocker B1; m1-m4, n1-n3) | 12-21 22:00 | LOCAL-LINK-PROBE-REVIEW done | `claude/app-shell-probe` (PR 584), pulled first: the findings closed; the protocol restated, dated, before any run; its status file; not merged | 12-26 20:00 |
| LOCAL-LINK-PROBE-FIX-REVIEW (appended by LOCAL-LINK-PROBE-REVIEW, 12-21) | 12-21 22:00 | LOCAL-LINK-PROBE-FIX done | blind; each finding's closure checked, the new fill bands recomputed by the study's script, mutants of its own; findings in its status file; not merged | 12-27 20:00 |
| STUDIES-INTO-RELEASE (added 12-21 22:45, the owner: a study's document goes into the release once its review passes) | 12-21 22:40 | — | `claude/release-studies` from `claude/release-v0`: the four reviewed studies merged in, their last reviews' minors closed, the branch rule in `CLAUDE.md`; its status file; draft PR into `claude/release-v0` | 12-23 12:00 |
| STUDIES-INTO-RELEASE-REVIEW | 12-21 22:40 | STUDIES-INTO-RELEASE done | blind; every merge read, each minor's closure checked, CI green; done means ready, the merge waits for the owner's word | 12-24 12:00 |
| PATHS-PROPOSALS (added 12-21 22:45, the owner: a proposal for each place) | 12-21 22:40 | — | `claude/paths-inventory` (PR 595), pulled first: the review's findings closed and a proposal for every place in `docs/paths-inventory.md`; its status file; the same draft PR | 12-23 20:00 |
| PATHS-PROPOSALS-REVIEW | 12-21 22:40 | PATHS-PROPOSALS done | blind; each proposal argued against as well as for; not merged: the owner reads it first | 12-24 20:00 |
| PATHS-PROPOSALS-FIX (appended by PATHS-PROPOSALS-REVIEW, 12-21: blocker B1; M1-M3, m1-m6, n1-n3) | 12-21 23:10 | — | `claude/paths-inventory` (PR 595), pulled first: the findings closed in `docs/paths-inventory.md` and `docs/lines/release.md`; its status file; documents only, not merged | 12-23 20:00 |
| PATHS-PROPOSALS-FIX-REVIEW (appended by PATHS-PROPOSALS-REVIEW, 12-21) | 12-21 23:10 | PATHS-PROPOSALS-FIX done | blind; each finding's closure checked in the code at the release's tip; the gate's line-doc step run; findings in its status file; not merged: the owner reads it first | 12-24 20:00 |
| PRODUCT-LAB-BOUNDARY (added 12-21 22:45, the owner: product code found in the lab) | 12-21 22:40 | — | `claude/product-lab-boundary` from `claude/release-v0` with `claude/paths-inventory` merged in: a section *Product and lab* of `docs/paths-inventory.md`, a proposal for each place; its status file; draft PR | 12-23 20:00 |
| PRODUCT-LAB-BOUNDARY-REVIEW | 12-21 22:40 | PRODUCT-LAB-BOUNDARY done | blind; its own sweep first, then each row re-read in the code; not merged: the owner reads it first | 12-24 20:00 |
| SPLIT-RUN-PROTOCOL-FIX-2 (added 12-21 22:45, from SPLIT-RUN-PROTOCOL-FIX-REVIEW's M1, asked by the phone session) | 12-21 22:40 | — | `claude/network-change-theory` (PR 576), pulled first: measurement 3's missing anchors written in §7 of `docs/transport/evidence/network-change.md`; its status file; documents only, not merged | 12-22 20:00 |
| SPLIT-RUN-PROTOCOL-FIX-2-REVIEW | 12-21 22:40 | SPLIT-RUN-PROTOCOL-FIX-2 done | blind; each closure checked, against CLAUDE.md §Measurement; not merged | 12-23 20:00 |
| PHONE-SPLIT-DRIVER-FIX (added 12-21 22:45, from PHONE-SPLIT-DRIVER-REVIEW's M1-M3) | 12-21 22:40 | — | `claude/phone-split-driver` (PR 590), pulled first: the findings closed, each test mutated; its status file; not merged | 12-23 20:00 |
| PHONE-SPLIT-DRIVER-FIX-REVIEW | 12-21 22:40 | PHONE-SPLIT-DRIVER-FIX done | blind; each closure checked, the new tests mutated, the dry run redone; not merged | 12-24 20:00 |
| NETWORK-CHANGE-SPLIT-TOOLS-FIX-2 (added 12-21 22:45, from NETWORK-CHANGE-SPLIT-TOOLS-FIX-REVIEW's M1) | 12-21 22:40 | — | `claude/network-change-split-tools` (PR 583), pulled first: a successful idle dial gives the redial budget back; its status file; not merged | 12-23 20:00 |
| NETWORK-CHANGE-SPLIT-TOOLS-FIX-2-REVIEW | 12-21 22:40 | NETWORK-CHANGE-SPLIT-TOOLS-FIX-2 done | blind; the review's own probe re-run, the new tests mutated, the viewer unchanged with neither key; not merged | 12-24 20:00 |
| MIGRATING-CLIENT-DESIGN | 12-21 13:00 | MIGRATION-MECHANICS-REVIEW done, MIGRATION-IN-FLIGHT-FIX-REVIEW done, NATIVE-MIGRATION-THEORY-FIX-REVIEW done, APP-SHELL-PROBE-THEORY-FIX-2-REVIEW done, MIGRATION-BY-PLATFORM-FIX-REVIEW done | `claude/migrating-client-design` from `claude/release-v0`: `docs/native/design.md` (Open and Decided as CLAUDE.md gives them) and `docs/native/evidence/migrating-client.md`; its status file; draft PR | 12-26 12:00 |
| MIGRATING-CLIENT-DESIGN-REVIEW | 12-21 13:00 | MIGRATING-CLIENT-DESIGN done | blind, an advocate for each candidate the design weighs; findings in its status file; not merged | 12-27 12:00 |
| MIGRATING-CLIENT-DESIGN-FIX (appended by MIGRATING-CLIENT-DESIGN-REVIEW, 12-21: blockers B1, B2; M1, m1, m2, n1, n2) | 12-21 17:30 | MIGRATING-CLIENT-DESIGN-REVIEW done | `claude/migrating-client-design` (PR 587), pulled first: the findings closed in `docs/native/evidence/migrating-client.md` and `docs/native/design.md`; its status file; documents only, not merged | 12-25 12:00 |
| MIGRATING-CLIENT-DESIGN-FIX-REVIEW (appended by MIGRATING-CLIENT-DESIGN-REVIEW, 12-21) | 12-21 17:30 | MIGRATING-CLIENT-DESIGN-FIX done | blind, an advocate for each candidate; each finding's closure checked; findings in its status file; not merged | 12-26 12:00 |
| RECONNECT-0RTT-FIX (appended by RECONNECT-0RTT-REVIEW, 12-21: blocker B1; m1-m5, n1-n4) | 12-21 18:00 | RECONNECT-0RTT-REVIEW done | `claude/reconnect-0rtt` (PR 588), pulled first: the findings closed in `docs/transport/evidence/reconnect-0rtt.md` and `docs/transport/design.md`; its status file; documents only, not merged | 12-24 20:00 |
| RECONNECT-0RTT-FIX-REVIEW (appended by RECONNECT-0RTT-REVIEW, 12-21) | 12-21 18:00 | RECONNECT-0RTT-FIX done | blind; each finding's closure checked, every new quote re-fetched and source line re-read; findings in its status file; not merged | 12-25 20:00 |
| MIGRATION-HEAD-TO-HEAD-PROTOCOL-FIX (appended by MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW, 12-21: blockers B1, B2; M1, m1-m4, n1-n2) | 12-21 18:10 | MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW done | `claude/migrating-client-design` (PR 587), pulled first: the findings closed in `docs/native/evidence/migrating-client.md` §5 (and `docs/native/design.md` §Open 1 if its line moves); its status file; documents only, not merged | 12-25 18:00 |
| MIGRATION-HEAD-TO-HEAD-PROTOCOL-FIX-REVIEW (appended by MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW, 12-21) | 12-21 18:10 | MIGRATION-HEAD-TO-HEAD-PROTOCOL-FIX done | blind; each finding's closure checked; whether each arm can lose only on its merits; findings in its status file; not merged | 12-26 18:00 |
| SPLIT-RUN-PROTOCOL-FIX (appended by SPLIT-RUN-PROTOCOL-REVIEW, 12-21: blockers B1-B3; M1-M2, m1-m6, n1-n2) | 12-21 18:25 | SPLIT-RUN-PROTOCOL-REVIEW done | `claude/network-change-theory` (PR 576), pulled first: the findings closed in §7 of `docs/transport/evidence/network-change.md`; its status file; documents only, not merged | 12-23 18:00 |
| SPLIT-RUN-PROTOCOL-FIX-REVIEW (appended by SPLIT-RUN-PROTOCOL-REVIEW, 12-21) | 12-21 18:25 | SPLIT-RUN-PROTOCOL-FIX done | blind; each finding's closure checked; against CLAUDE.md §Measurement and §6; not merged | 12-24 12:00 |
| MIGRATION-DOCS-INTO-RELEASE-FIX-REVIEW (appended by MIGRATION-DOCS-INTO-RELEASE-REVIEW, 12-21: B1, M1, m1 fixed by the review itself) | 12-21 23:50 | MIGRATION-DOCS-INTO-RELEASE-REVIEW done | blind; `claude/migration-docs-review`'s three commits over `53baca07f` read whole, each finding's closure checked, CI's gate read on `claude/release-migration-docs-review`; done means ready, the merge waits for the owner's word (§Merges) | 12-24 12:00 |

## Merges (2026-12-21 22:45; it replaces "merging review" in every row and brief of this file)

No row of this file pushes to `claude/release-v0`. A cloud session's push of a reviewed merge was refused on 12-21
(`docs/queue/SERVER-PORT-CHANGE-WINDOW-REVIEW.md`), its container could not run the whole gate, and CI runs no gate on a PR into the
release. So a review that finds no blocker ends `done` with "ready to merge: branch, commit", and the coordinator merges at the owner's
word. A row that needs the result starts from the reviewed branch and does not wait for the merge. CI's gate runs on a push to a
branch named `claude/release-*` (`.github/workflows/gate.yml`): the work is pushed there too, and the review reads that run on that commit.

## Briefs

### NETWORK-CHANGE-THEORY

*Question.* When a reader's network changes, what does a reconnect cost against a migrated connection: in waiting, in bytes sent
again, and in what else is lost? *Two questions kept apart:* (1) does anything in the client or the server need the same connection to
survive; (2) what the reader waits. (1) is answered by reading the code, not by a time.
*Read first:* `claude/migration-official:docs/transport/evidence/connection-migration.md`; the phone's rows,
`claude/work-ledger:docs/phone-rows/raw/2026-12-10/sitting-cellular/e-migration/`; `claude/h3-outage:docs/transport/evidence/h3-fetch.md`
§Outages and network changes; `docs/native/quic-compared.md` §4.5, §8.5. Extend them, repeat nothing.
*Deliver:* (a) every difference between the two, each with its source: a half-received frame, owed asks, the congestion restart, the
server place the old session keeps, several server processes, a new network without UDP, a login per session; look for more.
(b) The switches, sorted by whether the address changes and whether the old path is alive meanwhile, in both directions: Wi-Fi lost,
mobile to Wi-Fi, Wi-Fi fading, a carrier's address change, access point to access point, cell to cell, IPv4 to IPv6, VPN on or off.
Each is marked measure, derive or discard, with the reason. (c) For each switch kept, crossed with nothing asked, reading pace, one
large frame half received and a download running: the predicted wait, as a formula and a band, for WebTransport as it is, WebTransport
dialling at once on the change, HTTP/3 fetch, native QUIC reconnecting and native QUIC migrating. (d) The phone's 2026-12-10 waits split
into what its rows can show: the phone's own switch, detection, the dial, the first frame; say what they cannot. (e) The fewest
measurements that would change a decision, each with the result that would refute the theory.
*Rules out:* a measured claim without rows; a recommendation to change transport. *Checked by:* every number labelled measured, derived,
source or theory; quotes verbatim with dates.

### NETWORK-CHANGE-THEORY-FIX (appended by NETWORK-CHANGE-THEORY-REVIEW, 12-20: blockers B1, B2; n1-n8)

*Plan.* Decided: `docs/queue/NETWORK-CHANGE-THEORY-REVIEW.md` §Findings holds each finding with its source and the fix it asks;
documents only, on `claude/network-change-theory` (pulled first), nothing run. In order: B1 (one §2 row on who notices and which
network a move may use; `S`, `D` labelled an assumption; the HTTP/3 and native bands marked upper bounds; §Answer (2),
`docs/transport/design.md`'s handover line and the plain prose reworded), then B2 (per kept switch of §3 and per reader state, a
formula or "as Wi-Fi lost with term X changed", and a band or "no band: term X has no source or row"), then n1-n8 as written.
Checked by: every new number labelled, every new quote verbatim with its date, `scripts/check_links.py` clean; nothing else
changes. A session that wrote neither the study (7CvumxRP) nor its review (BepuuBZ8).

### NETWORK-CHANGE-THEORY-FIX-REVIEW (appended by NETWORK-CHANGE-THEORY-REVIEW, 12-20)

A session that wrote none of the study, its review or the fix: each finding closed or argued, every new quote re-fetched, every
new number and band recomputed, nothing else changed. Blockers left: the second round, then `blocked` for the owner.

### APP-SHELL-OPTIONS

*Question.* Could the browser client run inside an installed app, opened from a link, with a native QUIC connection under it, keeping
the page's code so that a return to the browser is cheap? Time-boxed: answer these and stop, "not found" being an answer.
(1) The shells: Electron, Tauri, Capacitor, Android WebView and WKWebView used directly; which platforms each covers. (2) In each, the
features the client needs: workers, WebAssembly, cross-origin isolation and SharedArrayBuffer (`client/transport/consumer.js` refuses a
page without isolation; Android WebView's state after the 2026-10 changes, from an official page), WebCodecs, OPFS, OffscreenCanvas,
WebGL2. Whether what needs SharedArrayBuffer could do without it. (3) How native code hands frames to the page: a WebSocket or HTTP server
on the device, an intercepted scheme, a message port; the copies each makes, any published throughput, the security of a local port.
Whether the client's WebSocket path (`docs/WIRE.md` §The WebSocket mapping) fits unchanged. (4) The QUIC libraries for the native part
on Android and iOS, from `docs/native/quic.md`, extended only on migration and how each learns of a network change. (5) A link that opens
the app: App Links and Universal Links, what happens when it is not installed. (6) Distribution and updates. (7) The rough work for each
option against a full native client, in parts, not days. (8) The smallest trial that would prove or refute the best option.
*Deliver:* one table of options, what rules each out, a recommendation and what decides it. *Rules out:* an option dropped on anything
but a sourced hard constraint. *Checked by:* official sources, verbatim, each with its date.

### APP-SHELL-OPTIONS-FIX

*Plan.* Decided: the findings in `docs/queue/APP-SHELL-OPTIONS-REVIEW.md` §Findings, on `claude/app-shell-options` (PR 575),
documents only. (1) B1: name `docs/transport/evidence/network-change.md` beside its branch's commit so
`scripts/check_links.py` is back to `claude/release-v0`'s count; run it and `scripts/check_personal_paths.sh`. (2) M1: R grows by
the app origin answering the page's root-relative metadata and transport-file fetches (a transport file naming the loopback
`ws_url` and the `ws` client), those fetches unmigrated, and the server's `--raw-quic`; say whether the client's code still
does not change. (3) M2: App Review 2.5.2 and 4.7 beside 4.2 in §6, quoted verbatim with the fetch date. (4) M3: Capacitor's
desktop and web written "not found" unless an official page says otherwise; the recommendation's wording follows. (5) m1–m3: S18's
update reported and the WebSocket gating's current state found or written "not found"; the allowlist's `@RequiresFeature` and
the probe's `isFeatureSupported`; quinn's `rebind` and its iOS status. (6) The line doc `docs/lines/native.md`. Options: none; a
finding the worker thinks wrong is answered in the status file with its source, not silently left. *Checked by:* the two scripts'
output in the status file; each change named against its finding.

### APP-SHELL-OPTIONS-FIX-REVIEW

*Plan.* Blind (a session that wrote neither the evidence nor the fix): each of B1, M1–M3, m1–m3 closed or answered with a source;
nothing else changed (`git diff af59be27a..` read whole); every new or changed quote re-fetched; `scripts/check_links.py` count
equal to `claude/release-v0`'s. Findings in its status file; not merged.

### MIGRATION-BY-PLATFORM

*Question.* Which platforms can keep a connection across a network change, and on what conditions? The working claim to verify or
refute: in a browser, HTTP/3 migrates only in Chrome on Android, and only with a request in flight; WebTransport migrates nowhere.
*Read first:* `docs/transport/evidence/connection-migration.md` (2026-12-06) and `claude/h3-outage:docs/transport/evidence/h3-fetch.md`
§A network change; re-check their claims at today's versions, repeat nothing that still holds.
*Deliver:* one table, a row per platform and engine: Chrome, Edge and Samsung Internet on Android; Chrome and Edge on Windows, macOS
and Linux; Firefox on desktop and Android; Safari on macOS and iOS, and every browser on iOS (they use WebKit); Android WebView and
WKWebView in an app. Columns: HTTP/3 fetch, WebTransport, and the platform's own native networking (URLSession and Network.framework on
Apple, HttpEngine or Cronet on Android, none on desktop), each with: migrates or not, on what condition (a request in flight, an idle
connection, the OS's signal, a setting), what the server must do, and the source with its date and version. Then the claim restated
as it stands, with its scope. *Sources:* vendor documentation, release notes, standards and source code at a named tag; a blog or
forum only beside a primary source. *Rules out:* a cell filled from inference without a label; "not found" is an answer.
*Checked by:* quotes verbatim with dates; source code by tag and file.


### MIGRATION-BY-PLATFORM-FIX (added 2026-12-21)

*Plan.* Decided: `docs/queue/MIGRATION-BY-PLATFORM-REVIEW.md` §Findings, on `claude/migration-by-platform` (PR 577), pulled first;
documents only. M1: §6.2's sentence on Cronet's default corrected in place to what `components/cronet/url_request_context_config.cc`
says at the tag (migration on network change set off before the app's options apply), quoted verbatim with the tag; HttpEngine's
default labelled *theory*, as the review words it, unless an official page or source file settles it. m1: the scope relabelled
"Chromium 159 (the bulk of stable) and 160 (a rollout)", with the version-history API's fractions and its fetch date. m2: the
handover line in `docs/transport/design.md` keeps WebKit's *derived*. n1: where Safari offers WebTransport at all. n2: the line doc's
date. Also, stated in plain words in §6's restated claim: Chromium's HTTP/3 migrates a connection that has any request in flight (an
on-demand ask counts, not only a download) and closes an idle one; say what then happens to the next request (a new connection,
0-RTT or not, from the same source). *Rules out:* any other change. *Checked by:* `scripts/check_links.py` clean; each change named
against its finding in the status file. A session that wrote neither the study (uD1Y7FS7) nor its review (X65Nz72N).

### MIGRATION-BY-PLATFORM-FIX-REVIEW (added 2026-12-21)

Blind, by a session that wrote none of the study, its review or the fix: each finding closed or argued with a source; `git diff
45fa9321e..` read whole, nothing else changed; every new or changed quote re-fetched. Blockers left: the second round, then `blocked`
for the owner.

### MIGRATION-MECHANICS (added 2026-12-21)

*Question.* What does a migrated connection keep that a new one loses, by what mechanism, and which implementations do each part?
The owner's list to explain and extend: a half-received frame kept; requests in flight kept (no re-send, no new place in the server's
queue, the server's fill position and admission place kept); full speed kept when only the port changes; a move to Wi-Fi before the
old network drops; the OS's signal used at once. *Read first, extend, repeat nothing:* `docs/transport/evidence/connection-migration.md`
(with §6 on `claude/migration-by-platform`), `claude/network-change-theory:docs/transport/evidence/network-change.md` §2, `docs/native/quic.md`
and `quic-compared.md`.
*Deliver:* (a) each benefit, how it works at the level a reader of the code needs, from RFC 9000 (connection IDs, path validation,
the amplification limit on a new path, NAT rebinding, preferred address, §9.4's congestion reset and its port-only exception), RFC 9002,
RFC 9308 and RFC 9312, and the multipath QUIC draft at its current revision: what each mechanism needs from the client, the server, and
anything between (a load balancer routing by connection ID: the QUIC-LB draft; several server processes: nginx's `quic_bpf`). (b) One
table: a row per implementation (clients: Chromium's QUICHE, Cronet and HttpEngine, Apple's Network.framework and URLSession, quinn,
quiche, msquic, ngtcp2, neqo, quic-go, s2n-quic; servers: quinn as this server uses it, nginx, and any server the deploy notes name),
a column per mechanism of (a) plus "learns of a network change from the OS" and "WebTransport over the same connection": supported,
off by default, not supported or not found, each with its source at a named tag or a dated page. (c) Which of the owner's benefits
each platform's browser or native stack delivers today, read from (b) and PR 577's table. *Rules out:* a cell from inference without a
label; a recommendation on transport. *Checked by:* quotes verbatim with dates, source code by tag and file; `quic-compared.md` gets a
one-line pointer, not a copy.

### MIGRATION-MECHANICS-REVIEW (added 2026-12-21)

Blind: every quote re-fetched, every source-code cell re-read at its tag, every *derived* label re-derived; coverage against the
brief's rows and columns. Findings graded B, M, m in its status file; not merged.

### NATIVE-MIGRATION-THEORY (added 2026-12-21)

*Question.* What should a native client's reconnect and its migration each cost on a phone, and how is the comparison measured so
that only migration differs? Runs beside NATIVE-MIGRATION-CLI, which builds the tool; this row fixes the protocol the tool is run by.
*Read first:* `claude/network-change-theory:docs/transport/evidence/network-change.md` §3 to §6 (its formulas and terms `S`, `D`, `R`,
`X`); `docs/native/quic.md`, `quic-compared.md` §4.5, §8.5; `docs/WIRE.md` §The raw QUIC mapping.
*Deliver:* (a) how a native client learns of a change, from official pages: Android's `ConnectivityManager.NetworkCallback`
(`onAvailable`, `onLost`, `onCapabilitiesChanged`), `Network.bindSocket`, and the "mobile data always active" setting; Apple's
`NWPathMonitor` and Network.framework's QUIC with its multipath and handover service types. (b) How quinn moves a client
(`Endpoint::rebind` at the version the lab's `Cargo.lock` pins: what it sends, how the server validates, what the congestion
controller does) and what it does not do (probing before the move, several paths). (c) What a command-line program over `adb shell`
can and cannot reproduce of an app: which signals it gets (rtnetlink route and address changes), whether it can send on mobile data
while Wi-Fi is the default, and what the app would do better; each answer sourced or labelled. (d) For arms D (native reconnect, with
and without 0-RTT) and E (native migrate, on the OS's signal and on a write error), per switch kept by network-change.md §3: the
predicted wait as a formula in its terms and a band. (e) The pre-registered protocol for the CLI: the emulated run (network namespaces,
the switch scripted, loss and delay set) and the phone run (switches, rounds, interleaving of D and E, the decision rule fixed before
any run, what refutes (d)), and the differences theory makes firm for the setup, checked first by an intervention (CLAUDE.md
§Measurement; the coordinator's rule of 2026-12-10). *Rules out:* a measured claim; a choice of transport. *Checked by:* every number
labelled measured, derived, source or theory; quotes verbatim with dates.

### NATIVE-MIGRATION-THEORY-REVIEW (added 2026-12-21)

Blind: every derivation redone, every quote re-fetched, the protocol checked against CLAUDE.md §Measurement (interleaving, where the
host saturates, the intervention checks). Findings in its status file; not merged.

### NATIVE-MIGRATION-THEORY-FIX (added 2026-12-21)

*Plan.* Decided: `docs/queue/NATIVE-MIGRATION-THEORY-REVIEW.md` §Findings, on `claude/native-migration-theory` (PR 582), pulled
first; documents only, `docs/native/evidence/native-migration.md` and the line doc. B1: arm E's lower end redone with the
server's amplification limit (one datagram before validation): `[2R, 3R] + X(f)` for a frame over one datagram, E − D1 in
`[−ΔX, +R − ΔX]`, and every band, refutation interval, the answer in short, the remark on quic-compared §8.5 and the plain
prose changed with it. B2: the decision rule made able to reach each outcome: a phone state where `ΔX` is large, with its
prediction and rule, or the reading-pace rule restated as "ties or loses" against "§4 refuted" and the fill state named owed.
B3: each arm's socket binding before the switch fixed, what a bound socket's send returns once its network is gone predicted,
and an intervention for it. B4: the always-on setting interleaved across rounds in a seeded order, a settle time fixed. M1: the
netd comment quoted whole, the background-network permission chain sourced as the review gives it, still *theory* until I6.
M2: the dual-stack bind's mapped addresses stated, a check of a port-only change on it. m1-m4, n1-n4 as written. *Rules out:*
any other change; a measured claim. *Checked by:* `scripts/check_links.py` clean; each change named against its finding in the
status file. A session that wrote neither the study (gr929XY7) nor its review (vQkAoKVA).

### NATIVE-MIGRATION-THEORY-FIX-REVIEW (added 2026-12-21)

Blind, by a session that wrote none of the study, its review or the fix: each finding closed or argued with a source; `git diff
4b5994f84..` read whole, nothing else changed; every changed derivation redone, every new or changed quote re-fetched. Blockers
left: the second round, then `blocked` for the owner.

### NATIVE-MIGRATION-CLI (added 2026-12-21)

*Plan.* Decided: one command-line program, quinn as the server uses it, speaking the server's raw QUIC mapping (`docs/WIRE.md`; the
server's `--raw-quic`), so the server does not change. Two modes in one binary so that only migration differs: `reconnect` (a new
connection after the change, 0-RTT on or off) and `migrate` (`Endpoint::rebind` on a new socket). Two triggers: the OS's change (an
rtnetlink watch of routes and addresses) and a write error or silence. It asks frames as the viewer does (one at a time at a set
pace, or a fill) and writes one row per event with a monotonic time: the change seen, the move or dial started, the first packet
answered on the new path, the first and the last byte of each frame, bytes received twice. Built for Linux x86_64 and Android
aarch64 (the NDK; the exact commands in the README if the cloud cannot fetch it). *Checked by:* an emulated switch in network
namespaces (two veth links, the default route moved by a script), run here: both modes move or reconnect and their rows show it;
where namespaces are refused in the cloud, the refusal's exact error and the commands for a local run. Tests mutated (CLAUDE.md
§Measurement). The protocol it is run by is NATIVE-MIGRATION-THEORY's; expose the knobs that row will need (pace, frame, trigger,
0-RTT) and nothing else. *Rules out:* changes to the server or the client; a timed claim from the emulated run beyond "it works".
`lab/` holds it; `docs/lines/native.md` updated.

### NATIVE-MIGRATION-CLI-REVIEW (added 2026-12-21)

Blind: the code read whole, the emulated check re-run, mutants of its own, the comment budget; whether one binary's two modes really
differ only in the move. Findings in its status file; not merged.

### NATIVE-MIGRATION-CLI-FIX (appended by NATIVE-MIGRATION-CLI-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/NATIVE-MIGRATION-CLI-REVIEW/findings.md` on `claude/native-migration-cli`, pulled first; the
server and the client stay unchanged. Simplest first: B1, the silence counted from the later of the last media byte and the
write of the oldest owed ask; M1, an `ask` row stamped at its write; m1, a refusal ends the frame (no re-ask, the run can end
`done`, a fill's refusal covers its range); m2, a failed redial under `--trigger os` retried on the next rtnetlink message (keep
the old source until a dial succeeds); m3, `udp_rx` counted once per connection. M2: add the protocol's C0 (`--mode none`: an
unbound socket, nothing done on a change; rows as for the others) and E-err's send error (the wrapped socket's `try_send`
error recorded as a row and, under `--trigger stall`, a change), as `docs/native/evidence/native-migration.md` §4 and I4 on
`claude/native-migration-theory` name them, and nothing more. M3: loopback tests that fail on the review's surviving mutants
R1–R4, R7 (0-RTT: at least that `--zero-rtt` reaches the redial), R8, and on B1 (pace > silence, no change, no `change` row);
each new test mutated. m4: `emulate.sh` waits for an ask owed before it moves the route in pace cells; re-run the 7 cells plus C0
and E-err, rows in `rows/<date>/`. *Rules out:* changes to the server or the client; a timed claim; knobs the protocol does
not name. *Checked by:* the tests, the mutants, the emulated re-run; the README and the line doc updated; PR 585 updated.

### NATIVE-MIGRATION-CLI-FIX-REVIEW (appended by NATIVE-MIGRATION-CLI-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the findings file, the new tests mutated with mutants of its own, the emulated
check re-run, the comment budget; whether the modes still differ only in the move. Findings in its status file; not merged.

### NATIVE-MIGRATION-CLI-FIX-2 (appended by NATIVE-MIGRATION-CLI-FIX-REVIEW, 2026-12-21: blocker B2; m1-m3, n1-n2)

*Plan.* Decided: close `docs/queue/NATIVE-MIGRATION-CLI-FIX-REVIEW/findings.md` on `claude/native-migration-cli`, pulled
first; the server and the client stay unchanged. Simplest first: B2, the silence moved by every media read, not only a
frame's first and last byte (a `Net` event per read, or a shared last-read instant the silence check reads; pick the
simpler that a test can tell apart), with a loopback test whose relay slows one frame past `--silence-ms` and expects no
`change` row; m1, a loopback test at pace < silence with the relay dark (a `change silence` expected; fails on the review's
X1); m2, a test that an old socket's send error is no change (fails on X4); m3, the emulated cells' expected rows asserted
by `emulate.sh` (or loopback tests where one can be made) so X3, X5, X7 and X9 each turn something red; n1 and n2 in the
README or `main.rs`, whichever is less. Each new test mutated with the review's mutant and one of its own. *Rules out:*
changes to the server or the client; a timed claim; new knobs. *Checked by:* the tests, the mutants (`mut.py`,
`emumut.py` in the review's folder), the shaped no-switch run (`noswitch.sh` there: no `change` row), the 11 emulated
cells; README and line doc updated; PR 585 updated. A session that wrote none of the tool (VjU9CfcW), its first review
(YAMoFxEx), its first fix (Sk77yqqs) or this review (hWCnawLr).

### NATIVE-MIGRATION-CLI-FIX-2-REVIEW (appended by NATIVE-MIGRATION-CLI-FIX-REVIEW, 2026-12-21)

Blind, by a session that wrote none of the tool, its reviews or its fixes: each finding's closure checked, the new tests
mutated with mutants of its own, the shaped no-switch run and the emulated check re-run, the comment budget; whether the
modes still differ only in the move. Findings in its status file; not merged.

### APP-SHELL-PROBE-THEORY (added 2026-12-21)

*Question.* Can the browser client run unchanged in an app's web view on Android and on iOS, with frames from a native part on the
device? The two unknowns PR 575 left, settled from official pages and engine source at named tags, before the probe is run.
*Read first:* `claude/app-shell-options:docs/native/evidence/app-shell-options.md` and its review `docs/queue/APP-SHELL-OPTIONS-REVIEW.md`.
*Deliver:* (1) Cross-origin isolation and SharedArrayBuffer: Android WebView's opt-in of 2026 (the API, the WebView version, the page
headers it still needs, from an official page or the androidx.webkit source); WKWebView's (the iOS version, the conditions). Whether
the client could do without SharedArrayBuffer, from `client/transport/consumer.js`, and at what cost. (2) A page reaching a native part
on the device: a WebSocket to a loopback port from an https page (mixed content, Chromium's Local Network Access and its state in
WebView, iOS's local-network permission and App Transport Security); a custom scheme answered by the app
(`shouldInterceptRequest` or `WebViewAssetLoader`, `WKURLSchemeHandler`), whether it streams; a message channel
(androidx.webkit `WebMessageCompat` with ArrayBuffer, `WKScriptMessageHandlerWithReply`), whether it carries binary. For each: the
copies, any published throughput, and whether the client's WebSocket path fits unchanged. (3) What can be settled without an iPhone
(official pages, the simulator's limits) and what cannot. (4) The probe's pre-registered checks: each check, its expected result from
(1) to (3), and the result that refutes it. *Rules out:* dropping an option on anything but a sourced hard constraint. *Checked by:*
quotes verbatim with dates; source by tag and file.

### APP-SHELL-PROBE-THEORY-REVIEW (added 2026-12-21)

Blind: every quote re-fetched, every source-code claim re-read at its tag, the probe's checks against the theory. Findings in its status
file; not merged.

### APP-SHELL-PROBE-THEORY-FIX (appended by APP-SHELL-PROBE-THEORY-REVIEW, 12-21: blocker B1; M1, m1-m4, n1-n2)

*Plan.* Decided: `docs/queue/APP-SHELL-PROBE-THEORY-REVIEW.md` §Findings holds each finding with its source line and the fix it
asks; documents only, on `claude/app-shell-probe-theory` (pulled first), nothing built or run. In order: B1 (§9.1's WKWebView
paragraph, §9.3's settled list, check i1 with `typeof SharedArrayBuffer` and a worker's `Atomics.wait`, a new i1b over https, the
owner's paragraph; re-read the WebKit lines the finding cites at `WebKit-7625.2.8.18.3` first, and if a path the review missed gives
a scheme page the isolated process, cite it and argue the finding instead), then M1, m1-m4, n1-n2 as written. *Rules out:* any
change outside §9, its Sources and the line doc. *Checked by:* every new source line by tag and file, every label (derived,
theory) kept, `scripts/check_links.py` clean. A session that wrote neither §9 (HWdysZPS) nor its review (hkyxuNJF).

### APP-SHELL-PROBE-THEORY-FIX-REVIEW (appended by APP-SHELL-PROBE-THEORY-REVIEW, 12-21)

A session that wrote none of §9, its review or the fix: each finding closed or argued, every new or changed source line re-read at
its tag, the checks I0-I4, i1, i1b against the theory. Findings in its status file; not merged.

### APP-SHELL-PROBE-THEORY-FIX-2 (appended by APP-SHELL-PROBE-THEORY-FIX-REVIEW, 12-21: blocker B2; n1-n2)

*Plan.* Decided: `docs/queue/APP-SHELL-PROBE-THEORY-FIX-REVIEW.md` §Findings holds B2 with its source lines and the fix it
asks; documents only, on `claude/app-shell-probe-theory` (pulled first), nothing built or run. In order: B2 (re-read
`SerializedScriptValue.cpp:1327, 1413, 358-365`, `WebAssemblyMemoryConstructor.cpp:125-126`, `Worker.cpp:164` at
`WebKit-7625.2.8.18.3` first; if a path the review missed refuses a shared memory to a worker on such a page, cite it and
argue the finding instead), then §9.1, §9.3, i1's E and R, a new i1c, §9.4's closing paragraph, the owner's paragraph and
the line doc's sentence; then n1, n2. Whether emscripten's `-pthread` glue needs the `SharedArrayBuffer` global by name:
read it at the emscripten version the client's build pins, or label it theory. *Rules out:* any change outside §9, its
Sources and the line doc. *Checked by:* every new source line by tag and file, every label kept, `scripts/check_links.py`
clean. A session that wrote none of §9 (HWdysZPS), its review (hkyxuNJF), the first fix (8LgypzmW) or this review (b7UCZCPv).

### APP-SHELL-PROBE-THEORY-FIX-2-REVIEW (appended by APP-SHELL-PROBE-THEORY-FIX-REVIEW, 12-21)

A session that wrote none of §9, its reviews or its fixes: each finding closed or argued, every new or changed source line
re-read at its tag, the checks i1, i1b, i1c against the theory. Findings in its status file; not merged.

### APP-SHELL-PROBE (added 2026-12-21)

*Plan.* Decided: the smallest Android app that answers the two unknowns on a real phone: Kotlin, a plain `WebView` (every shell PR 575
weighs uses the system web view on Android, so a plain one answers for them all), no framework. It loads a test page two ways: from
the app (`WebViewAssetLoader`, the client's isolation headers set) and from a URL typed at start. The page reports, in a row it shows
and can export: `crossOriginIsolated`, `SharedArrayBuffer`, WebAssembly threads, WebCodecs, OPFS, OffscreenCanvas, WebGL2, workers;
then a WebSocket to a tiny echo server the app runs on a loopback port (binary frames of 64 KiB to 4 MiB, the round trip and the rate
for each), and the same bytes through a `WebMessagePort` with ArrayBuffer if the WebView offers it. The opt-in for isolation is on
where the API exists; the row records its WebView version. Built in the cloud with the Android SDK's command-line tools; if they
cannot be fetched there, the exact error and the commands for a local build. *Rules out:* the client's own code in the app (the test
page only); any server change. *Checked by:* the build reproduced from the README; the page's checks run in desktop Chromium as a
smoke test. The run on the owner's phone is a later local session; APP-SHELL-PROBE-THEORY's pre-registered checks decide it.
`docs/lines/native.md` updated.

### APP-SHELL-PROBE-REVIEW (added 2026-12-21)

Blind: the app's code read whole, the build redone from the README, the page's checks matched against APP-SHELL-PROBE-THEORY's list.
Findings in its status file; not merged.

### APP-SHELL-PROBE-FIX (appended by APP-SHELL-PROBE-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/APP-SHELL-PROBE-REVIEW.md` §Findings on `claude/app-shell-probe`, pulled first; still one
plain `WebView`, no framework, no product or server code. Simplest first: M3, `serve` catches `IOException` and returns (a JVM
test of a peer gone without a close frame, no uncaught exception); M2, `port.postMessage(bytes)` without `slice`; m1, the port
offered only with `WEB_MESSAGE_ARRAY_BUFFER`, else the row says "not supported"; m2, tests for the close and ping replies.
B1: a fourth load, `/dip/` with the allowlist set empty (I3; the profile's report recorded); the cleartext choice made at
launch or by a second build without `usesCleartextTraffic` (W2), recorded in the row; a `/stream/` path whose `InputStream`
is written in 64 KiB chunks with a pause, the page timing each chunk of a `fetch` reader against the response's end (S1).
M1: a `WebMessageListener` echo through `JavaScriptReplyProxy.postMessage(byte[])`, sizes 64 KiB–4 MiB, beside the port.
m3: the smoke test also runs the port carrier against a page-side `MessageChannel` echo and fails on a wrong byte; m4, m6:
README §Limits names M2 as not probed and the port wait's start. *Rules out:* M2's shared buffer (an alpha library);
iOS; a timed claim. *Checked by:* the build from the README, the tests and their mutants, the smoke test; README, the line
doc and PR 584 updated.

### APP-SHELL-PROBE-FIX-REVIEW (appended by APP-SHELL-PROBE-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the review's status file, the new tests mutated with mutants of its own, the
build and the smoke test redone from the README, each §9.4 Android check but M2 runnable. Findings in its status file; not merged.


### APP-SHELL-PROBE-FIX-2 (appended by APP-SHELL-PROBE-FIX-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/APP-SHELL-PROBE-FIX-REVIEW.md` §Findings on `claude/app-shell-probe`, pulled first; still one
plain `WebView`, no framework, no product or server code. B1 first and simplest: `compileSdk` and `targetSdk` 37
(`platforms;android-37.0`, which the review built with AGP 8.13.2), the README's `sdkmanager` line and build note, and the
row records `applicationInfo.targetSdkVersion` beside `SDK_INT`; only if 37 fails to build here, keep 36, record it, and say in
the status file that the theory's W2 setup must name 36. m1: README §The row says `WEB_MESSAGE_SHARED_ARRAY_BUFFER` is not
recorded and why. m2: the smoke's stand-ins drop anything but an `ArrayBuffer`; mutate (the port posting the `Uint8Array`
must fail load 1). n1: README §Run names the §9.4 check each load answers. *Rules out:* M2's shared buffer; iOS; a timed
claim; any other change. *Checked by:* both builds from the README, the merged manifests' `targetSdkVersion`, the unit tests,
the smoke and its mutant; README, the line doc and PR 584 updated. A session that wrote none of the app (zvV26uEx), its
fix (HtYawXxE), or either review (E64Q73W3, Ydtqdtaw).

### APP-SHELL-PROBE-FIX-2-REVIEW (appended by APP-SHELL-PROBE-FIX-REVIEW, 2026-12-21)

Blind, by a session that wrote none of the app, its fixes or its reviews: each finding's closure checked against
`docs/queue/APP-SHELL-PROBE-FIX-REVIEW.md`, the build and the smoke redone from the README, the merged manifests' target read,
W2 against §9.4 as written. The review fix loop's second round: a blocker left open ends it `blocked` for the owner.
Findings in its status file; not merged.
### NETWORK-CHANGE-SPLIT-TOOLS (added 2026-12-21)

*Plan.* Decided: the tools that measurement 1 of `claude/network-change-theory:docs/transport/evidence/network-change.md` §6 needs,
and the options measurements 2 and 3 need. (1) The lab page's rows gain, each with a monotonic time: `change` and `online` events,
`transport.closed` and its reason, each dial's start, end and failure, the transport file's fetch. (2) A phone-side log of the OS's
network events beside them (`adb logcat` lines of the default network's change, and `adb shell ip monitor` if allowed), on one time
base with the page's rows; the device kit's collector gains it (`lab/devices/`). (3) Two options in the lab, off by default: dial at
once on `change`; dial with the pair already in hand and read the transport file only on a refusal; and a make-before-break dial when a
new network appears while the old works. Each option is a query parameter of the lab page only; the viewer is unchanged. *Checked by:*
the gate; each new row seen in a headless run (an emulated close for the dial rows); tests mutated; the comment budget. *Rules out:* a
timed claim; a product default changed. `docs/lines/transport.md` on the branch updated.

### NETWORK-CHANGE-SPLIT-TOOLS-REVIEW (added 2026-12-21)

Blind: code read whole, mutants of its own, the gate; that each option is off unless asked and the viewer untouched; that the rows'
times share one clock with the phone's log or the offset is measured. Findings in its status file; not merged.

### NETWORK-CHANGE-SPLIT-TOOLS-FIX (appended by NETWORK-CHANGE-SPLIT-TOOLS-REVIEW, 2026-12-21)

*Plan.* Decided: close the findings in `docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-REVIEW.md` §Findings on
`claude/network-change-split-tools`, pulled first; the viewer's paths stay unchanged with neither key. Simplest first: B1, under
`networkChange: "redial"` a change dials even when nothing is owed and the new session is adopted idle (the probe
`docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-REVIEW/idle-redial-probe.mjs` then shows two dials), and a test of the idle case; M1, a test
that `online` runs the options and `offline` does not; m1, `phone_net_test.py` checks the commands' arguments (`-v epoch`, `-T`,
`-timestamp`); m2, a row at the downloader's own `close()` in `observe.js`; m3, `page.js` refuses an unknown `change=` or `follow=`
by name; m4, a missing or hung `adb` leaves a row and stops nothing; m5, the two pointers name the branch the document is on, or
go once it merges. *Rules out:* a product default changed; a timed claim. *Checked by:* each new test fails on its mutant; the
review's surviving mutants (`NETWORK-CHANGE-SPLIT-TOOLS-REVIEW/mutants.txt`) killed; one headless round per option re-run; the
comment budget; README and `docs/lines/transport.md` updated; PR 583 updated.

### NETWORK-CHANGE-SPLIT-TOOLS-FIX-REVIEW (appended by NETWORK-CHANGE-SPLIT-TOOLS-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the review's status file, the new tests mutated with mutants of its own, the
viewer untouched with neither key, the gate. Findings in its status file; not merged.

### MIGRATION-IN-FLIGHT (added 2026-12-21, the owner's question)

*Question.* What happens to the data in flight on the old path when a connection moves, and to the order in which the reader's
frames complete? *Deliver:* from RFC 9000 (§9, §13.3 on what is retransmitted) and RFC 9002 (loss detection, the probe timeout, §9.4's
reset), and quinn's code at the version `Cargo.lock` pins: (a) how unacknowledged packets sent on the old path are declared lost and
their stream data sent again on the new path, and after how long (a formula in RTT and the probe timeout, with a band from the phone's
rows of 2026-12-10); (b) whether data can be delivered twice or out of order to the application within one stream (it should not:
say why) and across streams (a frame begun on the old path finishing after one sent later on the new path); (c) what our client and
server assume about the order frames complete, read from `client/transport/downloader.js`, `consumer.js` and the server's sending
code, and whether (b) can break anything or only delay a frame; (d) the same three for a reconnect, where the old connection's data
is simply lost and asked again. *Rules out:* a measured claim. *Checked by:* quotes verbatim with dates; code by tag and file.

### MIGRATION-IN-FLIGHT-FIX (appended by MIGRATION-IN-FLIGHT-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/MIGRATION-IN-FLIGHT-REVIEW/findings.md` in §5 of
`docs/transport/evidence/migration-mechanics.md` on `claude/migration-mechanics`, pulled first; theory only, nothing run.
B1 first: read the server at `claude/release-v0`'s tip (one uni stream a frame, every ask ranked above every fill,
`link.rs`, `docs/adr/stream-shape.md` §Asks first and §Adopted), and redo (b)'s last sentence, (c), §Fixtures' §5 line and
the plain-words paragraph on it; keep `ea5173268`'s `shared` only as said apart, or drop it. Then m1 (the PTO backoff
carried over, `pto_count`), m2 (holes below the client's highest-received packet declared lost at `t₀ + R/2`), m3 (the
controller named: `Bbr` on the release), n1–n3, one sentence each. *Rules out:* a measured claim; changes to code. *Checked
by:* each closure pointing at the finding; code by branch, commit and line; the line doc and PR 579's body updated.

### MIGRATION-IN-FLIGHT-FIX-REVIEW (appended by MIGRATION-IN-FLIGHT-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the findings file, the server and client claims re-read at
`claude/release-v0`'s commit named, the derivations redone, labels kept. Findings in its status file; not merged.

### H3-PHONE-CELL-BUILD (added 2026-12-21, asked by the phone session)

*Plan.* Decided: build exactly what `claude/h3-outage:docs/transport/evidence/h3-fetch.md` §The rule for the phone's cells with S
requires before the owner's sitting, and nothing else; the rule is fixed and is not edited here (a gap is reported in the status
file). On `claude/h3-phone-cell` from `claude/migration-official` (the migration cell's W instrument, `265ba3a7b`) with
`claude/h3-outage` merged in (lab files only; a docs conflict keeps both sides). (1) The fetch arm of
`lab/session-survival/index.html`, `?arm=fetch`: one GET a frame at the pace, or the fill as one ranged GET, with the page's retry;
each GET's `nextHopProtocol` logged; a first GET over TCP for `Alt-Svc`, three warm GETs, a round counted only if every GET before
its first switch reports `h3`; rows in the same schema as W's so one reader takes both. (2) S on the lab host for the phone's cells:
nginx as §What ran but `worker_processes 1` and `error_log` at `info` (so "quic migrated to path" is logged), on UDP and TCP 4434,
swapped with W's migration server between blocks (W S S W), each start logged; the `worker_processes 2` control block as a switch
of the same script. (3) The outcome reader: per switch `moved`, `died`, `kept` or `fell back`, from nginx's log and the GETs'
addresses, as the rule defines them; addresses replaced by labels before any file is written. *Checked by:* unit tests of the reader
on crafted logs for each outcome, mutated; a dry run of the page against a local nginx container with HTTP/3 (Chromium headless,
the round-counting rule exercised); the gate. The lab host only through its lock (`host.py`), after the phone session releases it,
for one short check that S starts, logs a migration line on a port change, and stops; never while another row holds it.
*Rules out:* changes to the product's code or the protocol; any timed claim. `docs/lines/transport.md` on the branch updated.

### H3-PHONE-CELL-BUILD-REVIEW (added 2026-12-21)

Blind: the code read whole against the rule's text, line by line; the reader's mutants of its own; the dry run redone; the host
check's log read. Findings in its status file; not merged.

### SERVER-PORT-CHANGE-WINDOW (added 2026-12-21)

*Question.* Does this server reset a connection's congestion window when only the client's port changes (a carrier's NAT
rebinding), and if so, why and how is it fixed? MIGRATION-MECHANICS derived (not captured) that quinn 0.11.x keeps the window only
for an IPv4 peer whose IP is unchanged, and that on the server's dual-stack socket IPv4 peers arrive as IPv4-mapped IPv6, so every
port-only change resets it. *Plan.* (1) A test that shows it: a quinn client on 127.0.0.1 rebinds to a new port mid-transfer against
the server as built (`server/src/transport/server.rs` `build_endpoint`); read the congestion window and the RTT estimate from quinn's
stats before and after; the same with the server bound IPv4-only as the control (the intervention that switches the cause off).
(2) If confirmed: the smallest fix in this server (for example, comparing addresses after mapping IPv4-mapped IPv6 back to IPv4, if
quinn exposes the choice; otherwise a separate IPv4 socket), tested by the same test turning from reset to kept, mutated; if the fix
belongs in quinn, a draft upstream issue text in the status file, nothing filed. (3) The measured line in
`migration-mechanics.md` §3, labelled measured with its fixture (loopback, one machine). *Rules out:* a change to the client;
anything timed beyond the window and RTT readings. *Checked by:* the gate; the test mutated.

### SERVER-PORT-CHANGE-WINDOW-REVIEW (added 2026-12-21)

Blind: the test re-run, the control re-run, the fix read line by line, mutants of its own. With a fix and the gate green on the
merged tree it merges into `claude/release-v0` (`--no-ff`, one at a time); otherwise findings only.

### RECONNECT-0RTT (added 2026-12-21)

*Question.* How much of a reconnect could 0-RTT or session resumption remove, for which clients, and what would this server have to
do? NATIVE-MIGRATION-THEORY found the server accepts no 0-RTT and sends no NEW_TOKEN. *Deliver:* (a) from RFC 9000, RFC 9001 (§4.6),
RFC 8446 and the WebTransport-over-HTTP/3 draft at its current revision: what 0-RTT and resumption save on a new connection, in round
trips, and what a NEW_TOKEN saves; (b) whether Chromium's WebTransport client (at the tag PR 577 read) resumes a TLS session or sends
0-RTT for the session request, from its source; the same for quinn's client; (c) replay: which of our requests (`docs/WIRE.md`) are safe
to accept in 0-RTT, and what the server must refuse; (d) what this server would change (quinn's server config options by name and
version), as a design, nothing built; (e) the predicted saving per arm of `network-change.md` §4, as a formula in R and a band from
the 2026-12-10 rows. *Rules out:* a measured claim; a code change. *Checked by:* quotes verbatim with dates, code by tag and file.

### RECONNECT-0RTT-REVIEW (added 2026-12-21)

Blind: every quote re-fetched, every source claim re-read at its tag, each band recomputed. Findings in its status file; not merged.

### MIGRATION-HEAD-TO-HEAD-PROTOCOL (added 2026-12-21)

*Plan.* Decided: pre-register the head-to-head that `docs/native/design.md` §Open names as the last step (A the page in an app over a
quinn part, B an app over the OS's stack, C native, D the browser re-dialling faster), on one phone, before any of it is built further,
by a session that wrote none of the design or its evidence. From the design as reviewed: the switches and reader states kept, the arms
each run can field today and those it cannot (say which build each waits for), interleaving, rounds, the measures (the reader's
longest wait, bytes received twice, the first frame on the new network), the differences theory makes firm and their intervention
checks first, where the phone and the host saturate, and the decision rule with what refutes each prediction. *Rules out:* changing
the design; any run. *Checked by:* CLAUDE.md §Measurement, point by point, in the status file.

### MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW (added 2026-12-21)

Blind: the protocol against CLAUDE.md §Measurement and the design's Open section; whether each arm can lose only on its merits.
Findings in its status file; not merged.

### H3-PHONE-CELL-BUILD-FIX (appended by H3-PHONE-CELL-BUILD-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/H3-PHONE-CELL-BUILD-REVIEW/findings.md` on `claude/h3-phone-cell`, pulled first; the rule is
not edited (M1 is the owner's). Simplest first: B1, the fill's GET bounded (`bytes=<have>-<length-1>`, its `Content-Range`
checked) so a fill shorter than the series completes; B2, a fetch round with an answered GET missing from the access log reads
`void` ("not in these logs"); m1, tests that fail on the review's surviving mutants (the `died`-before-`moved` precedence also
named in `h3-fetch.md`'s "read as written" list); m2, the README says broken Alt-Svc can void the rounds after a death; n1,
`fetch_dry.sh`'s usage names the nginx build's directories; n2, `h3-fetch.md` cites quiche's comment (`sources.txt`). M2: the
host check (`h3.sh phone 60 1 usb_cine` at the tip, through `host.py hold`/`run`/`free`) only when HOST-LOCK is free and no
other row holds it, else say so; m3 is a note. *Rules out:* product code, the rule's text, a timed claim. *Checked by:* the
tests, each new one mutated, `fetch_dry.sh` re-run, the comment budget; README, `docs/lines/transport.md` and PR 586 updated.

### H3-PHONE-CELL-BUILD-FIX-REVIEW (appended by H3-PHONE-CELL-BUILD-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the findings file, the new tests mutated with mutants of its own, the dry run
re-run, the host check's log read if there is one. Findings in its status file; not merged.

### SPLIT-RUN-PROTOCOL (added 2026-12-21, asked by the phone session)

*Plan.* Decided: `network-change.md` §6 fixes what measurements 1 to 4 record and predict, not how they run. Written by a session that
builds nothing, before any of them runs: for each, the arms (1: off, `change=redial`, `follow=failure`, as PR 583 names its options; 2:
the viewer against the lab page; 3: make-before-break on Wi-Fi back; 4: a fill across Wi-Fi lost), the rounds per arm, their
interleaved order (CLAUDE.md §Measurement), the switch times and pace, the reader state, what voids a round, and the verdict rule
with each refutation as §6 states it. Arm A's run of 2026-12-21 (`docs/queue/PHONE-NETWORK-2026-12-21.md`) is the model for rounds and
voids. The checks that theory makes firm for the setup come first, each by an intervention. *Rules out:* changing §6's predictions;
any run. *Checked by:* the status file walks CLAUDE.md §Measurement point by point.

### SPLIT-RUN-PROTOCOL-REVIEW (added 2026-12-21)

Blind: the protocol against CLAUDE.md §Measurement and §6; whether each arm can lose only on its merits. Findings; not merged.

### PHONE-SPLIT-DRIVER (added 2026-12-21, asked by the phone session)

*Plan.* Decided: port `handover.py`'s switch loop (from `claude/migration-official`: the tab opened by `am start`, Wi-Fi off and on
through adb at set times, the pace) onto PR 583's split page, with `phone_net.py` logging the OS's network events beside it on one
time base. Every arm, round count, order and switch time is a parameter, so SPLIT-RUN-PROTOCOL's values are set at the run, not in
code. The page gains `pace=` if it lacks it. From the phone session's run of arm A: the driver opens and closes its own tab and never
picks one by URL (a frozen background tab was taken); retries the first evaluate on "Cannot find default execution context" (Chrome
159); never lets the dev server's certificate step rewrite `client/dev-transport.json` (pass the transport file from outside
`client/`). The same driver must also serve measurements 2 to 4 (the viewer's page; a fill) by parameters. *Checked by:* a dry run
against desktop Chromium with the switch simulated (the page's `change` and a forced close), each arm's rows seen; tests mutated; the
gate. *Rules out:* running on the phone (the phone session does); changing the page's measurement logic.

### PHONE-SPLIT-DRIVER-REVIEW (added 2026-12-21)

Blind: code read whole, the dry run redone, mutants of its own; the three harness faults above checked closed. Findings; not merged.

### PHONE-VIEWER-DRIVER (added 2026-12-21, from the phone session)

*Plan.* Decided: the 2026-12-10 cellular sitting's cells T, D and J (`claude/work-ledger:docs/phone-rows/run-card-2026-12.md` §The
cellular sitting) serve their page from the laptop and dial the host, so a host must list the laptop's origin (`--allow-origin`,
`docs/WIRE.md` §Which pages may dial): a server change on any deployed host. Build instead a driver that opens the deployed viewer on
the host's own origin in the phone's Chrome (adb, `am start`, its own tab, never one picked by URL; the first evaluate retried on
"Cannot find default execution context") and reads each cell's measures from the page itself (its telemetry steps and timings, as
`client/viewer` already records them), so the same driver runs unchanged against the lab host and the second host and compares
them on one phone, carrier and hour. The cells' definitions stay T, D and J's; where the viewer does not expose a measure the cell
needs, say which and add only a read-only hook behind a query parameter. No report is sent (telemetry not ticked). *Checked by:* a
dry run against a local `deploy` image in desktop Chromium; each cell's rows seen and compared with the 2026-12-10 rows' fields;
tests mutated; the gate. *Rules out:* any server or deploy change; running on the phone (the phone session does).

### PHONE-VIEWER-DRIVER-REVIEW (added 2026-12-21)

Blind: code read whole, the dry run redone, mutants of its own; that the driver needs no server change and sends no report.
Findings; not merged.

### PHONE-VIEWER-DRIVER-FIX (appended by PHONE-VIEWER-DRIVER-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/PHONE-VIEWER-DRIVER-REVIEW/findings.md` on `claude/phone-viewer-driver`, pulled first; no
change to `server/`, `deploy/` or `client/`, no hook. Simplest first: B1, the page's own report read when the fill is seen
(its `view.bytes` and `view.at` kept in the row beside the end's), and the README's list of what the rows hold says how an
open's goodput is derived from them; M1, `--series` required (or the start refused when `/` answers the list), and an open's
failure names the page that loaded; M2, the dry run's dev server offers reports (`--visit-reports`) and the dry run fails when
any arrives; m1, tests that fail on the review's surviving mutants (`mutants.txt`), each mutated; m2, the budget's undercount
said in the README or counted; m3, a rotation per pair so every arm leads once per block, as the round orders; m4 and n1-n3
as the findings say, or the README says why not. *Rules out:* a server or deploy change; running on the phone; changing the
cells' definitions. *Checked by:* the tests and mutants, the dry run re-run (both the single-series and the `--series-dir`
shapes), the comment budget; the README and the line doc updated; PR 591 updated.

### PHONE-VIEWER-DRIVER-FIX-REVIEW (appended by PHONE-VIEWER-DRIVER-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the findings file, the new tests mutated with mutants of its own, the dry run
re-run with reports offered, that the driver still needs no server change and sends no report. Findings in its status file;
not merged.

### MIGRATION-DOCS-INTO-RELEASE (added 2026-12-21, the owner's word)

*Plan.* Decided: the studies of this queue were written on branches from `claude/migration-official`, 846 commits behind
`claude/release-v0`, so they read old code. Every study's document goes into the release, where all work starts (the owner,
2026-12-11: everything discussed lands in `claude/release-v0`). On `claude/migration-docs` from the release's tip, merge, `--no-ff`, one at a time, each only if
its last review is done with no blocker: `claude/migration-official`, `claude/migration-by-platform` (PR 577),
`claude/network-change-theory` (PR 576), `claude/migration-mechanics` (PR 579), `claude/app-shell-options` (PR 575),
`claude/app-shell-probe-theory` (PR 581), `claude/native-migration-theory` (PR 582); `claude/migrating-client-design` (PR 587) only once
MIGRATING-CLIENT-DESIGN-REVIEW is done. A conflict in a document keeps both sides and is resolved by the newer text where they say
the same thing; a conflict in code is a blocker (these branches should carry documents and lab files only: list any code file one
touches). Then a draft PR into `claude/release-v0`; the review merges it; nothing into `main`; no branch deleted here (the coordinator
removes merged branches). *Checked by:* the gate on the
merged tree, green in CI; `scripts/check_links.py` no worse than before. *Rules out:* editing any study's content.

### MIGRATION-DOCS-INTO-RELEASE-REVIEW (added 2026-12-21)

Blind: each merge commit read whole; no code file changed; both sides kept in each conflict; then merged into `claude/release-v0`
`--no-ff`, and CI read green on the release's tip.

### IN-FLIGHT-ON-RELEASE (added 2026-12-21)

*Plan.* Decided: MIGRATION-IN-FLIGHT read client and server code at `ea5173268` and found "Default `shared`: one stream". The release
ships one stream per frame, asks ranked above the fill, and no shared stream (`docs/adr/stream-shape.md`, superseded 2026-12-02,
adopted 2026-12-11). Redo §5 of `docs/transport/evidence/migration-mechanics.md` against `claude/release-v0`'s code and quinn version:
(a) and (b) re-checked; (c) rewritten for ranked per-frame streams: which frames can complete out of order after a move, how the
client's keying by index and its `landed` set handle it, whether the ranking (asks first) changes what the reader sees first after a
move; (d) the reconnect case on the release's code. The old text is corrected in place with a dated note (CLAUDE.md §Docs: a retracted
claim is corrected, not dropped). *Checked by:* every code claim by file and line at the release's commit. *Rules out:* a measured claim.

### IN-FLIGHT-ON-RELEASE-REVIEW (added 2026-12-21)

A merging review: every code claim re-read at the release's commit; merges into `claude/release-v0` with no blocker.

### OLD-BASE-AUDIT (added 2026-12-21)

*Plan.* Decided: list every claim in this queue's studies (`connection-migration.md`, `network-change.md`, `migration-mechanics.md`,
`app-shell-options.md`, `native-migration.md`, `migrating-client.md`) that rests on this repository's code or its pinned dependencies,
with the commit it was read at; re-read each at the release's tip; correct in place, dated, each one that differs, and say in the
status file which conclusions move. Also correct the stale stream-shape lines: `docs/transport/design.md`'s Decided row ("One shared
media stream (`shared`); `per-frame` a flag") and `docs/transport/transport-conclusions.md`'s summary row, to what
`docs/adr/stream-shape.md` records, and search `docs/` for any other present-tense claim of a shared stream. *Checked by:* each claim
listed with old commit, new reading and verdict; `scripts/check_links.py`. *Rules out:* new findings beyond the corrections.

### OLD-BASE-AUDIT-REVIEW (added 2026-12-21)

A merging review: each correction re-read against the release's code; nothing else changed; merges into `claude/release-v0`.

### OLD-BASE-AUDIT-FIX (appended by OLD-BASE-AUDIT-REVIEW, 2026-12-22)

*Plan.* Decided: the findings are `docs/queue/OLD-BASE-AUDIT-REVIEW/findings.md` on `claude/work-ledger`. B1: correct in place,
dated, each present-tense claim of a shared stream or of stream modes it lists (`docs/decode/README.md:619,632-633`,
`docs/native/quic-compared.md:80,84`, `docs/av1/adr-unit.md:185`, `docs/native/README.md:504,595,601`, `docs/WIRE.md:459`), saying
where a conclusion moves (decode/README.md's bound of one stream's window), then grep `docs/` again for `shared`, `stream mode`,
`per-frame` and list each remaining hit as dated history or corrected. m1: CLIENTS.md's two 12-02 dates to the release's
2026-12-11. n1: the `--allow-origin` note on the server command. *Checked by:* the grep's list in the status file;
`scripts/check_links.py`; CI's gate on `claude/release-old-base-audit`. *Rules out:* anything past the findings.

### OLD-BASE-AUDIT-FIX-REVIEW (appended by OLD-BASE-AUDIT-REVIEW, 2026-12-22)

A review for `claude/release-v0` (§Merges): each finding's closure re-read against the release's code, the grep redone;
nothing else changed; no blocker ends `done` with "ready to merge: branch, commit".

### LOCAL-LINK-COST (added 2026-12-21, the owner)

*Question.* In candidates A and B of `claude/migrating-client-design:docs/native/design.md` the page in an app gets its frames from
a native part on the device over a local link. What does each local link cost, in theory, before any test: (1) a loopback WebSocket,
(2) a scheme the app answers (`WebViewAssetLoader`/`shouldInterceptRequest`, `WKURLSchemeHandler`), (3) a message channel
(androidx.webkit `WebMessageCompat` with ArrayBuffer or the newer SharedArrayBuffer message; `WKScriptMessageHandlerWithReply`). For
each, on Android and iOS: the copies a frame makes from the native socket to the decoder's input, the thread hops, what bounds its
rate (from official docs and engine source at named tags: chunk sizes such as Android's 4 KiB reads, message size limits), the
predicted time to move a 262 144-byte frame and a 34 MB fill on a phone-class CPU (a formula, a band, every term sourced or labelled
theory), against the network's own time on the 2026-12-10 rows, so it says whether the link could ever be the bottleneck. And its
complexity: the parts each adds on both sides, its failure modes (the app backgrounded, the port taken, the page reloaded), and the
work to build it, in parts. Read first: `claude/app-shell-probe-theory:docs/native/evidence/app-shell-options.md` §9. *Deliver:* one
table per platform, a verdict per link with its scope, and the measurement that would refute it (the probe app's W checks, extended
if needed). *Rules out:* a measured claim.

### LOCAL-LINK-COST-REVIEW (added 2026-12-21)

Blind: every derivation redone, every quote re-fetched, each band recomputed. Findings; not merged.

### LOCAL-LINK-COST-FIX (appended by LOCAL-LINK-COST-REVIEW, 12-21: blocker B1; m1-m4, n1-n3)

*Plan.* Decided: `docs/queue/LOCAL-LINK-COST-REVIEW.md` §Findings holds each finding with its source line and the fix it asks;
documents only, on `claude/local-link-cost` (pulled first), nothing built or run. In order: B1 (re-read
`net/websockets/websocket_basic_stream.cc:137-164, 293-312` at `153.0.8010.0` first and run
`docs/queue/LOCAL-LINK-COST-REVIEW/readsize.py`; if a path the review missed keeps reads at 1000 B through a frame, cite it and argue
the finding instead; else correct §2.1's grain, §3's row and `local_link_cost.py`, the "27%", the Result's line and W1r), then
m1-m4, n1-n3 as written. *Rules out:* any change outside the evidence file, its script and the line doc. *Checked by:* the script's
new output pasted into §3, every label (derived, theory) kept, every new source line by tag and file. A session that wrote
neither the study (ctJ2UBsn) nor its review (3yVStK6t).

### LOCAL-LINK-COST-FIX-REVIEW (appended by LOCAL-LINK-COST-REVIEW, 12-21)

Blind: each finding's closure checked, every new or changed source line re-read at its tag, the bands recomputed. Findings in its
status file; not merged.

### CANDIDATE-DISCOVERY (added 2026-12-21, the owner)

*Question.* Are A-D of `claude/migrating-client-design:docs/native/design.md` the most promising ways to keep a reader's pictures
coming across a network change, and is "connection migration" the right goal at all? A session that wrote none of the design. Survey,
with sources, every family of approach, and question the premise: the page in an app with a native transport (every shell, not only
the one named: a plain Android WebView or WKWebView host, Tauri, Capacitor and others, each with the native transport it would use);
multipath QUIC (RFC 10069) and multipath TCP; a reconnect that resumes at once (0-RTT, session tickets, a connection held ready on the
other network); a relay or edge near the reader; the OS's own handover services; anything else found. For each: what it needs on
the phone and the server, the platforms it reaches (Android, iOS, desktop), what it costs, and what it keeps of the current client.
Eliminate only on a sourced hard constraint (CLAUDE.md §Measurement). *Deliver:* the candidate list the design should weigh, each new
survivor with why, and whether the requirement should be "the reader does not notice a network change" rather than "the connection
migrates", with the evidence either way. *Rules out:* a recommendation of one; a measured claim.

### CANDIDATE-DISCOVERY-REVIEW (added 2026-12-21)

Blind, by a session that wrote none of the design or the survey: every quote re-fetched; any family missed; any elimination without
a hard constraint.

### CANDIDATE-DISCOVERY-FIX (appended by CANDIDATE-DISCOVERY-REVIEW, 2026-12-21)

*Plan.* Decided: close the findings in `docs/queue/CANDIDATE-DISCOVERY-REVIEW.md` §Findings on `claude/candidate-discovery`
(PR 596), pulled first; documents only. Simplest first: m2 (name `android17-6.18`), n1 (RFC 9110 §14 beside F), m1 (scope
the browser elimination to WebTransport, cross-refer H), M3 (G's Apple limits, entitlement, the server's `IPPROTO_MPTCP`
socket), M1 (§1's IPv4 <-> IPv6 row: RFC 9000 §9.6.3's preferred address of the other family, 464XLAT as theory), M2
(name the silence a held window covers, label 3.30 s an upper bound from per-band maxima, `k` per round from
`handover.jsonl` where it allows, the plain prose's number with it); B1, a family I: a device tunnel that roams
(WireGuard's roaming, RFC 9484), in §2, §3, §4 and the plain prose, each cost sourced (Android `VpnService`'s one-VPN
rule and consent), whether a browser keeps its session under a VPN whose underlying network changes *not read*.
*Rules out:* a recommendation of one; a measured claim. *Checked by:* every new quote verbatim with its URL and date;
`docs/lines/native.md` and PR 596 updated.

### CANDIDATE-DISCOVERY-FIX-REVIEW (appended by CANDIDATE-DISCOVERY-REVIEW, 2026-12-21)

Blind, by a session that wrote none of the design, the survey or the fix: each finding's closure checked, every new quote
re-fetched, any family still missed. Findings in its status file; not merged.

### NETWORK-CHANGE-RANKING (added 2026-12-21, the owner)

*Question.* Which network changes do phone readers meet most, and which cost them most? `claude/network-change-theory:
docs/transport/evidence/network-change.md` §3 sorted the switches by mechanism (does the address change; is the old path alive), not by
importance. Rank them, from published measurements and official sources (measurement studies of how often phones change network and
of which kinds, operators' and OS vendors' documents; a blog only beside a primary source): Wi-Fi lost to mobile, mobile to Wi-Fi,
Wi-Fi to Wi-Fi with a new address, access point to access point, cell to cell, a carrier's address or port change, a suspended network
(Android's `NET_CAPABILITY_NOT_SUSPENDED`: "a temporary loss of signal, such as when driving through a tunnel"), IPv4 and IPv6, VPN,
others found (Ethernet, satellite, tethering). For each: how often, how long the interruption, whether the address changes, and the
wait it costs our reader (from network-change.md §4 where it has one). *Deliver:* a ranked table with sources and labels; the top
cases this project should measure and theorise deeply; the questions only the team can answer (where readers use the viewer, on which
devices). *Rules out:* a frequency without a source.

### NETWORK-CHANGE-RANKING-REVIEW (added 2026-12-21)

Blind: every quote re-fetched, every number traced to its source, the ranking re-derived. Findings; not merged.

### PATHS-INVENTORY (added 2026-12-21, the owner)

*Question.* Where does the product keep more than one path for the same job, and which can be settled to simplify it? The owner,
2026-12-21: settle what is kept, for every place with several paths, lab paths or candidates. At `claude/release-v0`'s tip, list every
such place in `client/`, `server/`, `deploy/` and `common/`: query and build flags, lab options inside product code (for example
`pixels: "shared"` in `client/decode/frame-buffer.js`; the cine clock's sources in `client/view/clock.js`; the dav1d variants and
which one ships), alternate transports and decoders, settings with one value used. For each: what the paths are, which is the default,
who uses each (product, lab, tests), the evidence on file for the choice (link it), what removing the others would delete, and what
would decide it. Mark the owner's standing decisions to keep a path as decided, not as candidates (from `docs/lines/coordination.md`
§How the coordinator works and the queue amendments: among them the WASM client kept in prod, 2026-12-11; both window modes
switchable, 2026-12-09). Also: whether the page still needs cross-origin isolation, and for what (`client/transport/consumer.js`'s
guard and its stated reason against what the code does now). *Deliver:* `docs/paths-inventory.md`, one row per place, and the short
list proposed for settling first with the evidence that decides each. *Rules out:* removing anything; a decision for the owner.

### PATHS-INVENTORY-REVIEW (added 2026-12-21)

Blind: every place listed re-read in the code at the release's tip; a search for places missed; each "decided" traced to its source.
Findings; not merged.

### LOCAL-LINK-PROBE (added 2026-12-21, the owner: practice after theory)

*Plan.* Decided: LOCAL-LINK-COST predicts each local link's copies, rate and time per frame and names the measurement that would
refute it. Extend the probe app's checks (`lab/devices/app-shell-probe/`, its W checks) so one run on the phone measures exactly those
predictions for every link Android offers: a loopback WebSocket, the app's own scheme, the message channel (ArrayBuffer and, where the
WebView has it, the SharedArrayBuffer message), at 262 144 B frames and a 34 MB fill, with the CPU time on both sides where readable;
interleaved, rounds and the verdict rule fixed in the status file before any run (CLAUDE.md §Measurement). The run is the phone
session's. *Checked by:* the build reproduced; the checks dry-run in desktop Chromium where they can be; tests mutated. *Rules out:*
iOS (no device); a timed claim from the dry run.

### LOCAL-LINK-PROBE-REVIEW (added 2026-12-21)

Blind: the app's code read whole, the build redone, each check against LOCAL-LINK-COST's prediction and refutation. Findings; not
merged.

### LOCAL-LINK-PROBE-FIX (appended by LOCAL-LINK-PROBE-REVIEW, 12-21: blocker B1; m1-m4, n1-n3)

*Plan.* Decided: `docs/queue/LOCAL-LINK-PROBE-REVIEW.md` §Findings holds each finding with its line and the fix it asks; on
`claude/app-shell-probe` (PR 584, pulled first). In order: B1 first, simplest option: restate the protocol's fill thresholds
(fast and slow ends) from `local_link_cost.py`'s `links(130*262144, 130, end)` at `dab24ea08` (WebSocket 224.1, scheme 360.8,
reply proxy 113.7 ms slow), as a dated section of LOCAL-LINK-PROBE's status file before any run; the other option (16 frames
of 2 125 000 B) only if a reason is written. Then m1 (a stand-in `probeApp` in the smoke whose mapping a sign flip fails),
m2, m3 (the rule with half the bracket), m4, n1-n3 as written. *Rules out:* a phone run; a change to the study. *Checked by:*
the build and unit tests redone, the smoke green, m1's mutant caught, every new test mutated. A session that wrote neither
the probe (ArAUUJEu) nor its review (Z8KXTYzk).

### LOCAL-LINK-PROBE-FIX-REVIEW (appended by LOCAL-LINK-PROBE-REVIEW, 12-21)

Blind: each finding's closure checked, the fill bands recomputed by the study's script, mutants of its own. Findings in its
status file; not merged.

### MIGRATING-CLIENT-DESIGN (added 2026-12-21)

*Question.* What is the best viable client that keeps its connection across a network change on Android and iOS (and desktop, said
apart), keeping as much of the current browser client as the evidence allows? Not a provisional recommendation: a design to build.
*Read first:* every evidence file of this queue, as fixed and reviewed; `docs/native/quic.md`; `docs/client/design.md`.
*Deliver, by CLAUDE.md §Measurement's rule for choosing between candidates:* the survivors, each eliminated only on a sourced hard
constraint (at least: the page in an app over a native QUIC part, a shell over the OS's own stack, a full native client, the browser
with a fast reconnect as the comparator); a best-effort design per survivor (components, who owns what, what of the client is kept,
per platform); what theory predicts for each on the switches kept, and what is still unknown; the decision each owed run settles,
linked to the protocols of NATIVE-MIGRATION-THEORY and APP-SHELL-PROBE-THEORY. `docs/native/design.md` in the shape CLAUDE.md §Docs
gives (Open holds the choice until the runs). *Rules out:* building anything; a candidate weakened to lose. *Checked by:* each claim
pointing at its evidence; labels kept.

### MIGRATING-CLIENT-DESIGN-REVIEW (added 2026-12-21)

Blind, as an advocate for each candidate in turn: is any written below its best, dropped without a sourced hard constraint, or
predicted from a number without a label. Findings in its status file; not merged.

### MIGRATING-CLIENT-DESIGN-FIX (appended by MIGRATING-CLIENT-DESIGN-REVIEW, 2026-12-21)

*Plan.* Decided: close the findings in `docs/queue/MIGRATING-CLIENT-DESIGN-REVIEW.md` §Findings on `claude/migrating-client-design`,
pulled first; documents only, nothing built or run; the choice stays Open. Simplest first: m2, the bound's wording; n1, the
drawing owed in `docs/lines/native.md`; n2, the elimination's constraint said; M1, C's UI cost per shape of
`docs/native/README.md` §4; m1, a page-level liveness check among D's options, labelled theory, with its cost; B1, B on Android
written with a held request (Chromium's `HasActiveRequestStreams()` check, *CM* §6.2/§6.4), its §3 row, its cost, and what of
Chromium is still unread (non-migratable streams for a page's `fetch`); B2, B on Android put in the head-to-head's arms (§4 and
design.md §Open 1), or the run that settles it named with its tool (*H3*'s door, the fetch arm on `claude/h3-phone-cell`).
*Rules out:* a candidate weakened; a new number without a label; product code. *Checked by:* each finding's line changed and
pointing at its evidence; PR 587's body and `docs/lines/native.md` updated.

### MIGRATING-CLIENT-DESIGN-FIX-REVIEW (appended by MIGRATING-CLIENT-DESIGN-REVIEW, 2026-12-21)

Blind, as an advocate for each candidate in turn: each finding of MIGRATING-CLIENT-DESIGN-REVIEW closed or answered with a
reason; nothing newly written below its best or without a label. Findings in its status file; not merged.

### RECONNECT-0RTT-FIX (appended by RECONNECT-0RTT-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/RECONNECT-0RTT-REVIEW/findings.md` on `claude/reconnect-0rtt` (PR 588), pulled first;
documents only. Simplest first: B1, the server does retry an unvalidated dial once half of either admission bound is taken
(`server/src/transport/server.rs:129–131`, `admission.rs:54–58`, `docs/WIRE.md` §How many sessions a server admits): the
false sentence corrected, the crowded case added to (a)'s table, (c)'s session-slot row, (e)'s formula and table, (d) 3
and the owner's section, each labelled theory or source; m1, the percentage recomputed and worded as a lower bound; m2,
the row name replaced by the evidence file's; m3, `design.md`'s line names every case; m4, m5 and n1-n4 as the findings
say. *Rules out:* a measured claim; a code change. *Checked by:* every new quote verbatim with its date, every new line
cited by version and file; `docs/lines/transport.md` and PR 588 updated.

### RECONNECT-0RTT-FIX-REVIEW (appended by RECONNECT-0RTT-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the findings file, every new quote re-fetched and every new source line
re-read at its version, each changed band recomputed. Findings in its status file; not merged.

### MIGRATION-HEAD-TO-HEAD-PROTOCOL-FIX (appended by MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW.md` §Findings in §5 of
`docs/native/evidence/migrating-client.md` on `claude/migrating-client-design`, pulled first, by a session that wrote neither
§5 nor the review. Simplest first: B1, B's held request kept apart from the frames (frames one GET per ask as for the other
arms; a held response carrying no frame, on the frames' connection), H1 rewritten to check it and that no frame lands before
its ask; B2, an intervention timing Q's notice against the OS's default-network event, Q ranked with that lag added (or on
*NM* I5's polled fallback); M1, the cross-setting pairing named within a block and the same-setting contrasts reported beside
it; m1-m4 and n1-n2 as the findings say. *Rules out:* changing the design (§1–§4), the arms' set, any run or build. *Checked
by:* each finding answered by line in the status file; §5's plain-words paragraph and `docs/lines/native.md` kept true.

### MIGRATION-HEAD-TO-HEAD-PROTOCOL-FIX-REVIEW (appended by MIGRATION-HEAD-TO-HEAD-PROTOCOL-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the review's status file, §5 re-read against `CLAUDE.md` §Measurement and
whether each arm can lose, or win, only on its merits. Findings in its status file; not merged.

### SPLIT-RUN-PROTOCOL-FIX (appended by SPLIT-RUN-PROTOCOL-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/SPLIT-RUN-PROTOCOL-REVIEW/findings.md` in §7 of `docs/transport/evidence/network-change.md`
on `claude/network-change-theory` (PR 576), pulled first, by a session that builds and runs nothing; §6 unchanged. Simplest
first: B1, measurement 2's transport file (or page) from an origin across the radio, named in Fixtures, else 2 does not run,
and the viewer arm decided now; B2, each round's switch offset drawn uniform in `[0, P)`, the list written into §7, the same
for every arm of a round; B3, `t_change` as the first type-changing `change`, dials on other `change` rows counted, 3 scored
on the type-changing `change`'s session, the re-check reading for an option that fired early; M1, a noise rule written per
measurement ("not decided at this n"); M2, Williams order and a settle of at least 30 s; m1-m6, n1-n2 as the findings say.
*Rules out:* changing §6's predictions; any run. *Checked by:* the status file walks each finding and CLAUDE.md §Measurement.

### SPLIT-RUN-PROTOCOL-FIX-REVIEW (appended by SPLIT-RUN-PROTOCOL-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the findings file; the protocol again against CLAUDE.md §Measurement and §6;
whether each arm can lose only on its merits. Findings; not merged.

### NETWORK-CHANGE-RANKING-FIX (appended by NETWORK-CHANGE-RANKING-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/NETWORK-CHANGE-RANKING-REVIEW/findings.md` in `docs/transport/evidence/network-change-ranking.md`
on `claude/network-change-ranking`, pulled first; sources only, nothing run. B1 first: S2's skew ("70.8% cellular failures last
for less than 30 seconds", the 25.5 h maximum, "remote regions"; S2 readable at the last author's page) into rank 3's
interruption, the cost table, §4 item 3, the answer in short and the plain words. B2: look for a second readable source of
Wi-Fi/cellular switch rates (measurement studies first, then OS vendors' or operators' published figures); none found: rank 1 and
2 by mechanism and wait, the 1.3 an hour out of the tables and the plain words, an owner question to fetch S3. Then M1 (S1 Table 2:
2G under 0.001%, 3G's 95th 1087 ms, ≈4.2 a smartphone a day), M2 (`docs/adr/transport-idle-sessions.md`: Chromium's 15 s ping),
m1–m3, n1–n3, one sentence each. *Rules out:* a frequency without a readable source; a measured claim. *Checked by:* each closure
pointing at its finding; every new quote verbatim with its fetch date; the line doc and PR 594's body updated.

### NETWORK-CHANGE-RANKING-FIX-REVIEW (appended by NETWORK-CHANGE-RANKING-REVIEW, 2026-12-21)

Blind: each finding's closure checked against the findings file, every new source re-fetched and its quotes compared verbatim,
the arithmetic redone, labels kept. Findings in its status file; not merged.

### MIGRATION-DOCS-PORT (added 2026-12-21 22:45)

*Plan.* Decided: option (a) of `docs/queue/MIGRATION-DOCS-INTO-RELEASE.md`. The clash is in `lab/server-telemetry/src/path.rs`, the lab's
path sampler, compiled into the server only with the feature `telemetry` (off in the product build): the release rewrote it
(`sample(&ConnectionStats, closed)`), and `claude/migration-official` added the client's address to the old shape. On
`claude/migration-docs`: (1) merge `claude/release-v0`'s tip if it moved; (2) merge `claude/migration-official` `--no-ff`, resolving
`path.rs` as the release's sampler plus one field, `remote`, read at each sample from the connection, and `29ed6b663`'s test carried to
the new signature; keep `closed`, `sent_bytes` and the release's own test as they are; documents keep both sides; (3) merge
`claude/migration-by-platform`, `claude/migration-mechanics` and, last, `claude/network-change-theory` (with SPLIT-RUN-PROTOCOL-FIX-2 if its
review is done by then; else name it owed), `--no-ff`, one at a time; put the line owed to `migration-mechanics.md` §3
(`docs/queue/SERVER-PORT-CHANGE-WINDOW.md`) there; (4) check that what reads the rows still does (`lab/session-survival/handover.py`,
`lab/host/path-stats.sh`). *Checked by:* `cargo test` with and without `telemetry`; the address test mutated (a constant address, an
address read once at the start); a build without the feature carries nothing of it; the tip pushed also as
`claude/release-migration-docs` and CI's gate read green there; `scripts/check_links.py` against the release's count (two links wait for
PR 585). *Rules out:* any other change to the sampler, the server or a study's content; a raw row with a real address committed
(`remote` becomes `remote-N` by order of first sight, as the 12-21 phone rows do).

### STUDIES-INTO-RELEASE (added 2026-12-21 22:45)

*Plan.* Decided: on `claude/release-studies` from the release's tip (the name makes CI run the gate), merge `--no-ff`, one at a time:
`claude/local-link-cost` (PR 593), `claude/candidate-discovery` (PR 596), `claude/network-change-ranking` (PR 594), `claude/reconnect-0rtt`
(PR 588). Each has a last review with no blocker. Then close the findings those last reviews left (the four status files
`<ROW>-FIX-REVIEW.md` and what they point at), one commit a study, each quote re-fetched when it changes; a finding thought wrong is
answered in the status file with its source. A conflict in a line doc keeps both sides, under its 12 288 bytes. Last, in `CLAUDE.md`
§Agents, the branch rule in the words `CLAUDE.md` on `claude/work-ledger` has. *Checked by:* CI's gate green on the tip;
`scripts/check_links.py` no worse than the release. *Rules out:* a new finding or a changed conclusion; any code.

### PATHS-PROPOSALS (added 2026-12-21 22:45, the owner)

*Question.* For each place where the product keeps more than one path, what should be done, and why? *Plan.* (1) Close
`docs/queue/PATHS-INVENTORY-REVIEW/findings.md` M1, m1-m5, n1-n2 in `docs/paths-inventory.md`, the missed places added as rows. (2) Give every row
one proposal: **keep**, **remove**, **merge into one**, **move to `lab/`**, or **measure first**; with the reason, the strongest argument against
it, what is lost, what it deletes (files, lines), how cheap it is to undo, and what would change the proposal. *Measure first* names the
measurement, its rule and the machine it needs. A row the owner decided says *decided, keep* and nothing more, unless the fact the
decision rested on has changed: then say which fact. (3) Order the proposals into groups that can be built and reviewed alone, the
simplest and surest first, with what each group needs from the owner. (4) Correct the four stale document lines the inventory names.
*Rules out:* removing or changing code; "remove" for want of a user alone, without saying what the path was for and whether that need
is gone. *Checked by:* each proposal's claim re-read in the code at the release's tip.

### PRODUCT-LAB-BOUNDARY (added 2026-12-21 22:45, the owner)

*Question.* Where does code sit on the wrong side of the line between the product and `lab/`, or where does a change on one side break the
other? The case that raised it: `lab/server-telemetry` is a lab crate the server compiles under an optional feature, so a lab branch and a
rewrite in the release clashed in one file. *Plan.* At the release's tip, list every crossing, in both directions: product crates that
depend on `lab/` crates, by feature (`server/Cargo.toml`; the workspace's members); product files that import, load or run something under `lab/`
(`client/viewer/head.js`'s `levers.js`, the checks under `client/paint` and `client/viewer`, `client/decode/wasm/dav1d`'s scripts, the
gate); lab-only fields and branches compiled into the default build; `lab/` files that import product internals and break when those
change; product candidates living in `lab/` against the owner's rule of 2026-12-10 (`docs/lines/coordination.md` §How the coordinator
works, *Where candidates live*). For each: what crosses, whether it reaches the shipped image (read the build, and say how it was
checked), what breaks when either side changes, evidence that it has (git history), and one proposal: leave, move (from where to
where), or cut the link by a named interface; with the cost and the argument against. Then the rule the proposals imply, in at most three
sentences, and whether a check in the gate could hold it. *Rules out:* changing code; a move proposed for tidiness with no
failure or confusion it prevents. *Checked by:* every crossing re-found by a second search with other words.

### SPLIT-RUN-PROTOCOL-FIX-2 (added 2026-12-21 22:45)

*Plan.* Decided: M1 of `docs/queue/SPLIT-RUN-PROTOCOL-FIX-REVIEW/findings.md`, "fix before any round": measurement 3's anchors for the return to
Wi-Fi are not written, so its run waits. Write them in §7 as the finding asks, before any round and dated, then that review's minors.
*Checked by:* each anchor names the row field the driver writes (`claude/phone-split-driver:lab/session-survival/switches.py`), so a run
can compute it. *Rules out:* a change to measurements 1, 2 and 4, which are ready to run as written.

### PHONE-SPLIT-DRIVER-FIX (added 2026-12-21 22:45)

*Plan.* Decided: `docs/queue/PHONE-SPLIT-DRIVER-REVIEW.md` §Findings. M1: a fake adb that records its arguments, and a test each for
`Phone.switch`, `Phone.restore` and `Phone.open`. M2: a test of `run()` with a fake device and listing that fails when a refusal or the
transport check is removed. M3: a test that a switch is taken at its time. Then the minors and nits, the simplest way that closes
each. Each new test fails on the review's own mutant (`mutants.py`). *Rules out:* a change to an arm, an order or a time the protocol
fixes: a phone session may be using this driver, so any change of behaviour is named first in the status file. *Checked by:* the
tests, the mutants, the dry run.

### NETWORK-CHANGE-SPLIT-TOOLS-FIX-2 (added 2026-12-21 22:45)

*Plan.* Decided: `docs/queue/NETWORK-CHANGE-SPLIT-TOOLS-FIX-REVIEW.md` §Findings M1: under `change=redial` an idle redial spends the
redial budget, which only a frame gives back, so after five changes with no frame between, a change closes the session and dials
nothing. The faster reconnect becomes the default if it measures as predicted, so this is closed first: the budget is given back by a
successful idle dial, and a failing one still spends it (a dead network must not be dialled for ever). m1: `online` tested under
`change=recycle` too. *Checked by:* the review's probe (`idle-redial-probe.mjs`: a dial at every change); a test that a run of failed dials
still ends; both mutated; the viewer unchanged with neither key. *Rules out:* anything else in the downloader.

### The seven reviews of these rows (added 2026-12-21 22:45)

Each blind, by a session that wrote neither the row's work nor the work it corrects; the checks named in the row's line and in the
brief's *Checked by*, redone and not read off; findings in its status file; a blocker starts the fix loop.

### PATHS-PROPOSALS-FIX (appended by PATHS-PROPOSALS-REVIEW, 2026-12-21)

*Plan.* Decided: close `docs/queue/PATHS-PROPOSALS-REVIEW/findings.md` on `claude/paths-inventory`, one commit for B1, one for the rest.
(1) B1: `docs/lines/release.md` under 12 288 bytes (finished entries out, `docs/lines/README.md`), the gate's line-doc step run.
(2) M1: C14 re-read (`frame-session.ts:79-106`): a value of one path, or what a change truly deletes. (3) M2: D10 labelled open with
`deploy/README.md:868`'s words; its proposal re-argued. (4) M3: C9's and S2's rules, one sentence each, still to be pre-registered.
(5) m1-m6 and n1-n3, the simplest way that closes each; a finding thought wrong is answered in the status file with its source.
*Checked by:* each changed claim re-read at the release's tip; `scripts/check_links.py` no worse than the release; the line-doc step.
*Rules out:* code; a proposal changed beyond what a finding asks.

### MIGRATION-DOCS-INTO-RELEASE-FIX-REVIEW (appended by MIGRATION-DOCS-INTO-RELEASE-REVIEW, 2026-12-21)

*Plan.* Decided: the review of PR 592 fixed its own findings on `claude/migration-docs-review` (from `claude/migration-docs`
`53baca07f`): `77a08017e` merges `claude/network-change-theory` `059adb62b` and restores four owed items in `docs/lines/transport.md`
T8 (M1, m1), `69c3fa164` makes three study pointers resolve (B1), `45954012a` updates `docs/lines/release.md`. Read both commits whole against
`docs/queue/MIGRATION-DOCS-INTO-RELEASE-REVIEW/findings.md`: the merge's one conflict (`docs/lines/codecs.md`), no study's words
changed beyond the pointers, the quoted `stream-shape.md` sentence still verbatim. *Checked by:* `scripts/check_links.py` and CI's
gate on `claude/release-migration-docs-review`. *Rules out:* re-reviewing `53baca07f`'s own merges; any merge into `claude/release-v0`.

