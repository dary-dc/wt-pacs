# 2026-12-22: measured ground under the theory, and what complexity earns

Opened by the coordinating session at the owner's word. The standing rules of [`queue-2026-11-30.md`](queue-2026-11-30.md), its
amendments, the worker's procedure ([`queue-2026-11-24.md`](queue-2026-11-24.md)) and §Merges of
[`queue-network-change-2026-12-20.md`](queue-network-change-2026-12-20.md) hold here unchanged: no row pushes to `claude/release-v0`;
a review ends "ready to merge: branch, commit"; a review's blockers append their fix row and its review.

Closes 2026-12-29 23:59 UTC.

Starter woken: 2026-12-24 22:35 UTC (a push that changes this line starts the ready rows; GitHub's own timer fires hours late).

## Rules of this file

* **Mobile first (the owner, 2026-12-24).** Phones are the product's first platform, computers second; the iPhone may well be the most common one (*not confirmed*: READERS-DEVICES). A design is judged on a phone first. The direction
  under study: the network part native, our page kept for everything else (its decoders and its paint); no product for a reader who has only a browser. The decision is open to change until the owner closes it.
* **App routes with no link inside the app come first (the owner, 2026-12-25).** The link between the page and the native part stays a valid way; communication inside the app is avoided where it can be (complexity, efficiency, resources). APP-ROUTES-WITHOUT-LINK compares them. No question is posted to Apple or WebKit.
* **No branch is copied to start the gate (the owner, 2026-12-25).** Open the draft PR; until GATE-ON-RELEASE-PRS lands, run `scripts/gate.sh` and say CI did not run.
* **Bytes are quoted as sent for each byte needed (1.06× and the like), the owner, 2026-12-23**; a saving in MB may follow it, never stand alone. A frame should be sent once.
* **A fix leaves the code better by its design, not with one more flag (the owner, 2026-12-23).** A fix row names the simplest form that gives the behaviour and what it removes.
* **A problem found gets its action the same day (the owner, 2026-12-22).** A row that measures or reads a defect or a waste the reader, the server or the network pays for appends its fix row and that row's review before it ends,
  or says in its Result why nothing is to be done. "Open" and "noted" are not actions.
* **The real thing (the owner, 2026-12-22).** A claim about what a reader sees is measured on the product's viewer; one about the product's transport, on its client and server. A stand-in is for isolating a cause: its page says
  what it lacks, and its number is never given as the reader's wait.
* **A measurement earns its row by a decision.** Its page opens with the decision, each possible outcome and what each leads to, the
  predictions and what refutes them, and that page is **pushed before the first counted run** (the commit is cited in the result).
  Arms interleaved in a seeded order; misses reported; fixtures and limits named. An existing protocol is run as written, not rewritten.
* **Behaviour or time.** Emulators, simulators and CI runners show what happens and in what order. No time from one is quoted as a
  phone's. A cloud container's or a runner's times are quoted only between arms interleaved on the same machine.
* **CI machines.** GitHub's standard runners: Linux with Android emulator acceleration, macOS. The job is a new workflow file on the row's own branch, triggered by a
  push to that branch only, `permissions: contents: read`, no secret, no change to an existing workflow, actions pinned by commit as
  `gate.yml` does. Raw rows leave as a workflow artifact and are committed by the session. If the push of a workflow file is
  refused, the row ends `blocked` with the refusal quoted: no other way round it.
* Nothing here runs on a phone or on the lab host. Client data and addresses never enter the repository.
* **A line doc over its size is not a round of its own (2026-12-23).** Before a row ends, its branch is merged in a scratch tree onto the branch it targets and the gate's line-doc size step is run there; over it, the row trims the line doc. A review that finds
  only that, or only a doc's wording, says it as a minor; one row gathers such minors at the end. No fix row for them alone.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| SAFARI-DRAWS-RELEASE (the coordinating session, 12-24) | 12-24 00:14 | — | `claude/safari-draws-release`, rows and a verdict; no product change | 12-24 12:00 |
| SAFARI-DRAWS-RELEASE-REVIEW | 12-24 00:14 | SAFARI-DRAWS-RELEASE done | blind, §Reviews; not merged | 12-24 16:00 |
| PAINTER-START-LOST (appended by SAFARI-DRAWS-RELEASE, 12-24) | 12-24 02:16 | — | `claude/painter-start-lost`, a draft PR into `claude/release-v0` | 12-25 12:00 |
| PAINTER-START-LOST-REVIEW | 12-24 02:16 | PAINTER-START-LOST done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-25 18:00 |
| PAINTER-RESTORED-LIMITS (appended by PAINTER-START-LOST-REVIEW, 12-24) | 12-24 03:10 | — | `claude/painter-restored-limits` from `claude/painter-start-lost` 7145610c8, a draft PR into `claude/release-v0` | 12-26 12:00 |
| PAINTER-RESTORED-LIMITS-REVIEW | 12-24 03:10 | PAINTER-RESTORED-LIMITS done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-26 20:00 |
| REPORTS-IN-SERVER-DESIGN (the coordinating session, 12-24) | 12-24 00:14 | — | `claude/reports-in-server`, the ADR proposed, a draft PR | 12-24 12:00 |
| REPORTS-IN-SERVER-DESIGN-REVIEW | 12-24 00:14 | REPORTS-IN-SERVER-DESIGN done | blind, §Reviews; not merged | 12-24 16:00 |
| MAIN-BY-PR-BUILD (the coordinating session, 12-24) | 12-24 00:14 | — | `claude/main-by-pr`, a draft PR into `claude/release-v0` | 12-25 12:00 |
| MAIN-BY-PR-BUILD-REVIEW | 12-24 00:14 | MAIN-BY-PR-BUILD done | blind, §Reviews; not merged | 12-26 12:00 |
| MAIN-BY-PR-CHECKS-FIX (appended by MAIN-BY-PR-BUILD-REVIEW) | 12-24 01:30 | — | `claude/main-by-pr-checks` from `claude/main-by-pr`, a draft PR into it | 12-26 12:00 |
| MAIN-BY-PR-CHECKS-FIX-REVIEW | 12-24 01:30 | MAIN-BY-PR-CHECKS-FIX done | blind, §Reviews; not merged | 12-26 20:00 |
| MESSAGES-LIST-OR-RANGES (the coordinating session, 12-24: the owner asks for the list of indexes and the list of ranges to be judged apart) | 12-24 21:15 | MESSAGES-BY-METRICS-FIX-REVIEW done | `claude/messages-by-metrics`, a section of `docs/design/protocol-metrics.md`, PR 826 updated | 12-27 12:00 |
| MESSAGES-LIST-OR-RANGES-REVIEW | 12-24 21:15 | MESSAGES-LIST-OR-RANGES done | blind, §Reviews; not merged | 12-28 12:00 |
| APP-RESOURCES-THEORY (the coordinating session, 12-24: the owner asks for the resources of each app route, in theory) | 12-24 21:15 | — | `claude/app-resources-theory` from `claude/release-v0` with `claude/app-options` and `claude/app-client-cost` merged in; `docs/app/evidence/resources-by-route.md`, a draft PR into `claude/app-options` | 12-27 12:00 |
| APP-RESOURCES-THEORY-REVIEW | 12-24 21:15 | APP-RESOURCES-THEORY done | blind, §Reviews; not merged | 12-28 12:00 |
| APP-COST-PARITY-FIX (appended by APP-RESOURCES-THEORY, 12-24: D1 ticks lose a launch caught by the first sample; D2 K's QUIC is on the runner; D3 the trial's store is unbounded) | 12-24 22:30 | — | `claude/app-cost-parity-fix` from `claude/app-client-cost`, a draft PR into it | 12-29 12:00 |
| APP-COST-PARITY-FIX-REVIEW | 12-24 22:30 | APP-COST-PARITY-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| APP-RESOURCES-THEORY-FIX (appended by APP-RESOURCES-THEORY-REVIEW, 12-24: B1 R1's rule-out bound, M1 the coded size, M2, M3) | 12-24 22:10 | — | `claude/app-resources-theory`, a commit on PR 832 | 12-28 12:00 |
| APP-RESOURCES-THEORY-FIX-REVIEW | 12-24 22:10 | APP-RESOURCES-THEORY-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-ON-COMPUTERS (the coordinating session, 12-24: with no product for a browser alone, how a reader on a computer is served) | 12-24 21:15 | — | `claude/app-on-computers` from `claude/release-v0` with `claude/app-options` merged in; `docs/app/evidence/app-on-computers.md`, a draft PR into `claude/app-options` | 12-27 12:00 |
| APP-ON-COMPUTERS-REVIEW | 12-24 21:15 | APP-ON-COMPUTERS done | blind, §Reviews; not merged | 12-28 12:00 |
| SIMPLIFY-AT-NATIVE (the coordinating session, 12-24: what can be removed once the network part is native) | 12-24 21:15 | NATIVE-TRANSPORT-DECISION-FIX-REVIEW done | `claude/native-transport-decision`, a section of `docs/app/decision.md`, PR 823 updated | 12-27 12:00 |
| SIMPLIFY-AT-NATIVE-REVIEW | 12-24 21:15 | SIMPLIFY-AT-NATIVE done | blind, §Reviews; not merged | 12-28 12:00 |
| SIMPLIFY-AT-NATIVE-FIX (appended by SIMPLIFY-AT-NATIVE-REVIEW, 12-24: B1, M1–M3, m1) | 12-24 22:35 | SIMPLIFY-AT-NATIVE-REVIEW done | `claude/native-transport-decision`, §7 corrected in place, PR 823 updated; SIMPLIFY-NOW's brief in step | 12-27 12:00 |
| SIMPLIFY-AT-NATIVE-FIX-REVIEW | 12-24 22:35 | SIMPLIFY-AT-NATIVE-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| SIMPLIFY-NOW (**held**: the owner's yes to the removals; appended by SIMPLIFY-AT-NATIVE, 12-24, step 4 by LEFTOVERS-CENSUS, 12-25: what no client uses, removed before native) | 12-24 22:30 | SIMPLIFY-AT-NATIVE-FIX-REVIEW done | a new branch from `claude/release-v0`, a draft PR into it | 12-31 12:00 |
| SIMPLIFY-NOW-REVIEW (**held** with it) | 12-24 22:30 | SIMPLIFY-NOW done | blind, §Reviews; not merged | 12-31 20:00 |
| APP-FEATURES-BY-ROUTE (the coordinating session, 12-24: the owner: everything our web app needs, against every app route; it decides the route) | 12-24 22:30 | — | `claude/app-features-by-route` from `claude/release-v0` with `claude/app-options` merged in; `docs/app/evidence/features-by-route.md`, a draft PR into `claude/app-options` | 12-26 20:00 |
| APP-FEATURES-BY-ROUTE-REVIEW | 12-24 22:30 | APP-FEATURES-BY-ROUTE done | blind, §Reviews; not merged | 12-27 12:00 |
| APP-FEATURES-BY-ROUTE-FIX (appended by APP-FEATURES-BY-ROUTE-REVIEW, 12-24: B1 the oldest WebView is 119, not 109; B2 the paint on WebKit, a measured fault not weighed) | 12-24 23:00 | APP-FEATURES-BY-ROUTE-REVIEW done | `claude/app-features-by-route`, the page corrected in place, PR 838 updated | 12-26 20:00 |
| APP-FEATURES-BY-ROUTE-FIX-REVIEW (appended by APP-FEATURES-BY-ROUTE-REVIEW, 12-24) | 12-24 23:00 | APP-FEATURES-BY-ROUTE-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| APP-FEATURES-BY-ROUTE-FLOOR-FIX (appended by APP-FEATURES-BY-ROUTE-FIX-REVIEW, 12-24: B1 `URL.canParse` sets the WebView floor at 120; m1 to m6) | 12-24 23:20 | — | `claude/app-features-by-route`, the page corrected in place, PR 838 updated | 12-27 12:00 |
| APP-FEATURES-BY-ROUTE-FLOOR-FIX-REVIEW | 12-24 23:20 | APP-FEATURES-BY-ROUTE-FLOOR-FIX done | blind, §Reviews; not merged | 12-27 20:00 |
| APP-FEATURES-BY-ROUTE-CSS-FIX (appended by APP-FEATURES-BY-ROUTE-FLOOR-FIX-REVIEW, 12-24: B1 the slice slider's vertical form needs WebView 124; M1 `viewport-fit`) | 12-24 23:36 | — | `claude/app-features-by-route`, the page corrected in place, PR 838 updated | 12-28 12:00 |
| APP-FEATURES-BY-ROUTE-CSS-FIX-REVIEW | 12-24 23:36 | APP-FEATURES-BY-ROUTE-CSS-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| APP-FEATURES-PROBE (the coordinating session, 12-24: the same list, run and not only read) | 12-24 22:30 | APP-FEATURES-BY-ROUTE-REVIEW done | `claude/app-features-by-route`, the probe under `lab/devices/`, its rows and a section of the page | 12-28 12:00 |
| APP-FEATURES-PROBE-REVIEW | 12-24 22:30 | APP-FEATURES-PROBE done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-FEATURES-PROBE-2 (appended by APP-FEATURES-PROBE, 12-25: WebTransport in WKWebView refused by the stand-in server; §6 items 11 to 13 added after the protocol) | 12-25 00:50 | APP-FEATURES-PROBE done | `claude/app-features-by-route`, `lab/devices/features-probe/`, a dated section of `features-by-route/probe.md` | 12-29 12:00 |
| APP-FEATURES-PROBE-2-REVIEW | 12-25 00:50 | APP-FEATURES-PROBE-2 done | blind, §Reviews; not merged | 12-29 20:00 |
| APP-FEATURES-PROBE-FIX (appended by APP-FEATURES-PROBE-REVIEW, 12-25: the stand-in's log cannot tell a refused certificate from a later refusal) | 12-25 02:10 | APP-FEATURES-PROBE-2 done | `claude/app-features-by-route`, `lab/devices/features-probe/wt_server.py`, `features-by-route/probe.md` and §7 corrected in place | 12-29 12:00 |
| APP-FEATURES-PROBE-FIX-REVIEW | 12-25 02:10 | APP-FEATURES-PROBE-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| APP-ORIGIN-LISTED (appended by APP-FEATURES-PROBE-2, 12-25: the product refuses a page an app serves on its own scheme, `probe://app`, by its origin rule) | 12-25 02:20 | — | `claude/app-features-by-route`, `docs/WIRE.md` §Which pages may dial and the deployment's start line | 12-29 12:00 |
| APP-ORIGIN-LISTED-REVIEW | 12-25 02:20 | APP-ORIGIN-LISTED done | blind, §Reviews; not merged | 12-29 20:00 |
| APP-ORIGIN-LISTED-FIX (appended by APP-ORIGIN-LISTED-REVIEW, 12-25: the app row's "403" is false for `capacitor://localhost` dialling `localhost`) | 12-25 02:55 | APP-ORIGIN-LISTED-REVIEW done | `claude/app-features-by-route`, `docs/WIRE.md` §Which pages may dial | 12-29 20:00 |
| APP-ORIGIN-LISTED-FIX-REVIEW | 12-25 02:55 | APP-ORIGIN-LISTED-FIX done | blind, §Reviews; not merged | 12-29 23:00 |
| WKWEBVIEW-PAINT-STEPS (appended by APP-FEATURES-PROBE-2, 12-25: §6 item 11 needs its own harness) | 12-25 02:20 | APP-FEATURES-PROBE-2 done | `claude/app-features-by-route`, `lab/devices/features-probe/`, a dated section of `features-by-route/probe.md` | 12-29 12:00 |
| WKWEBVIEW-PAINT-STEPS-REVIEW | 12-25 02:20 | WKWEBVIEW-PAINT-STEPS done | blind, §Reviews; not merged | 12-29 20:00 |
| WKWEBVIEW-PAINT-STEPS-FIX (appended by WKWEBVIEW-PAINT-STEPS-REVIEW, 12-25: B1, the reader's controls wait on the dial) | 12-25 03:55 | — | `claude/app-features-by-route` (the correction); a new branch from `claude/release-v0` (the viewer) | 12-29 12:00 |
| WKWEBVIEW-PAINT-STEPS-FIX-REVIEW | 12-25 03:55 | WKWEBVIEW-PAINT-STEPS-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| WKWEBVIEW-PAINT-STEPS-FIX-2 (appended by WKWEBVIEW-PAINT-STEPS-FIX-REVIEW, 12-25: B1, an early step undone in the on-demand preset) | 12-25 04:44 | — | `claude/viewer-controls-early` (pulled first); `claude/app-features-by-route` (the wording) | 12-29 12:00 |
| WKWEBVIEW-PAINT-STEPS-FIX-2-REVIEW | 12-25 04:44 | WKWEBVIEW-PAINT-STEPS-FIX-2 done | blind, §Reviews; not merged | 12-29 20:00 |
| OLD-WEBVIEW-SLIDER (appended by APP-FEATURES-PROBE-2, 12-25: §6 item 13, no x86_64 WebView 120 to 123 in Chromium's snapshots) | 12-25 02:20 | APP-FEATURES-PROBE-2 done | `claude/app-features-by-route`, `lab/devices/features-probe/`, a dated section of `features-by-route/probe.md` | 12-29 12:00 |
| OLD-WEBVIEW-SLIDER-REVIEW | 12-25 02:20 | OLD-WEBVIEW-SLIDER done | blind, §Reviews; not merged | 12-29 20:00 |
| OLD-WEBVIEW-SLIDER-FIX (appended by OLD-WEBVIEW-SLIDER-REVIEW, 12-25: B1, the Android 15 preview images ship WebView 120 and 122) | 12-25 03:50 | — | `claude/app-features-by-route`, commits on PR 838 | 12-29 12:00 |
| OLD-WEBVIEW-SLIDER-FIX-REVIEW | 12-25 03:50 | OLD-WEBVIEW-SLIDER-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| WKWEBVIEW-HASHES-UNTRUSTED (appended by APP-FEATURES-PROBE-FIX, 12-25: every iOS WebTransport arm ran with the run's CA trusted, so whether WKWebView takes `serverCertificateHashes` is not answered) | 12-25 03:05 | — | `claude/app-features-by-route`, `lab/devices/features-probe/`, a dated section of `features-by-route/probe.md` | 12-29 12:00 |
| WKWEBVIEW-HASHES-UNTRUSTED-REVIEW | 12-25 03:05 | WKWEBVIEW-HASHES-UNTRUSTED done | blind, §Reviews; not merged | 12-29 20:00 |
| IOS-PAGE-THREADS (the coordinating session, 12-24: why a page inside an iPhone app cannot share memory between threads, and whether it can) | 12-24 22:30 | — | `claude/ios-page-threads` from `claude/release-v0`; a section of `docs/native/evidence/ios-shell.md`, a draft PR into it | 12-26 20:00 |
| IOS-PAGE-THREADS-REVIEW | 12-24 22:30 | IOS-PAGE-THREADS done | blind, §Reviews; not merged | 12-27 12:00 |
| MIGRATION-WHOLE-ACCOUNT (the coordinating session, 12-24: the owner: a reconnect loses the state on the server and on the wire, and the decision page undersells it) | 12-24 22:30 | — | `claude/native-transport-decision`, `docs/app/decision.md` §1 corrected in place, PR 823 updated | 12-26 12:00 |
| MIGRATION-WHOLE-ACCOUNT-REVIEW | 12-24 22:30 | MIGRATION-WHOLE-ACCOUNT done | blind, §Reviews; not merged | 12-27 12:00 |
| MIGRATION-WHOLE-ACCOUNT-FIX (appended by MIGRATION-WHOLE-ACCOUNT-REVIEW, 12-24: B1 read-ahead kept in the page cache, B2 no changed series is refused today, B3 the move's wait under *NM* §4, m1–m4) | 12-24 23:18 | — | `claude/native-transport-decision`, a commit on PR 823 | 12-28 12:00 |
| MIGRATION-WHOLE-ACCOUNT-FIX-REVIEW | 12-24 23:18 | MIGRATION-WHOLE-ACCOUNT-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| SAFARI-MIGRATION-OFFICIAL (the coordinating session, 12-24: the owner wants official words, not our reading of the code) | 12-24 22:30 | — | `claude/safari-migration-official` from `claude/release-v0`; a section of `docs/transport/evidence/apple-network-change.md`, a draft PR into it | 12-26 20:00 |
| SAFARI-MIGRATION-OFFICIAL-REVIEW | 12-24 22:30 | SAFARI-MIGRATION-OFFICIAL done | blind, §Reviews; not merged | 12-27 12:00 |
| SAFARI-MIGRATION-OFFICIAL-FIX (appended by SAFARI-MIGRATION-OFFICIAL-REVIEW, 12-24: B1 three forum threads on WKWebView and multipath unread, the verdict worded wider than its search; m1–m4) | 12-24 23:55 | SAFARI-MIGRATION-OFFICIAL-REVIEW done | `claude/safari-migration-official`, §6 corrected in place, PR 843 updated | 12-27 12:00 |
| SAFARI-MIGRATION-OFFICIAL-FIX-REVIEW (appended by SAFARI-MIGRATION-OFFICIAL-REVIEW, 12-24) | 12-24 23:55 | SAFARI-MIGRATION-OFFICIAL-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| NATIVE-TRANSPORT-DECISION (the coordinating session, 12-24: the owner wants the native decision written down with its pros and cons at every step) | 12-24 20:00 | — | `claude/native-transport-decision` from `claude/release-v0` with `claude/app-options` merged in; `docs/app/decision.md`, a draft PR into `claude/app-options` | 12-26 12:00 |
| NATIVE-TRANSPORT-DECISION-REVIEW | 12-24 20:00 | NATIVE-TRANSPORT-DECISION done | blind, §Reviews; not merged | 12-27 12:00 |
| MESSAGES-BY-METRICS (the coordinating session, 12-24: the owner's ordered list, and our own metrics for the wire protocol) | 12-24 20:00 | — | `claude/messages-by-metrics` from `claude/release-v0` with `claude/ideal-protocol` and `claude/want-message-trial` merged in; a page and a draft PR into `claude/ideal-protocol` | 12-26 12:00 |
| MESSAGES-BY-METRICS-REVIEW | 12-24 20:00 | MESSAGES-BY-METRICS done | blind, §Reviews; not merged | 12-27 12:00 |
| READERS-DEVICES (the coordinating session, 12-24: asked before by the owner and never queued) | 12-24 20:00 | — | `claude/readers-devices` from `claude/release-v0`, `docs/app/evidence/readers-devices.md`, a draft PR into it | 12-26 12:00 |
| READERS-DEVICES-REVIEW | 12-24 20:00 | READERS-DEVICES done | blind, §Reviews; not merged | 12-27 12:00 |
| REPORT-APPLE-DEVICES (READERS-DEVICES, 12-24: found) | 12-24 21:00 | — | `claude/report-apple-devices` from `claude/release-v0`, a draft PR into it | 12-27 12:00 |
| REPORT-APPLE-DEVICES-REVIEW | 12-24 21:00 | REPORT-APPLE-DEVICES done | blind, §Reviews; not merged | 12-28 12:00 |
| PHONE-PLAN-NATIVE (the coordinating session, 12-24: long sittings are possible now, and the direction changed) | 12-24 20:00 | — | `docs/queue/PHONE-PLAN-NATIVE/page.md` on the ledger | 12-25 12:00 |
| PHONE-PLAN-NATIVE-REVIEW | 12-24 20:00 | PHONE-PLAN-NATIVE done | blind, §Reviews | 12-25 20:00 |
| PHONE-PLAN-NATIVE-FIX (appended by PHONE-PLAN-NATIVE-REVIEW, 12-24: B1 the repaired cell repeats cell S's fault; B2 A3 has no bound) | 12-24 20:55 | PHONE-PLAN-NATIVE-REVIEW done | `docs/queue/PHONE-PLAN-NATIVE/page.md` corrected in place on the ledger | 12-26 12:00 |
| PHONE-PLAN-NATIVE-FIX-REVIEW (appended by PHONE-PLAN-NATIVE-REVIEW, 12-24) | 12-24 20:55 | PHONE-PLAN-NATIVE-FIX done | blind, §Reviews | 12-26 20:00 |
| PHONE-PLAN-NATIVE-FIX-2 (appended by PHONE-PLAN-NATIVE-FIX-REVIEW, 12-24: B1 the void rule reads frames decoded, not arrived) | 12-24 21:11 | PHONE-PLAN-NATIVE-FIX-REVIEW done | `docs/queue/PHONE-PLAN-NATIVE/page.md` corrected in place on the ledger | 12-26 20:00 |
| PHONE-PLAN-NATIVE-FIX-2-REVIEW (appended by PHONE-PLAN-NATIVE-FIX-REVIEW, 12-24) | 12-24 21:11 | PHONE-PLAN-NATIVE-FIX-2 done | blind, §Reviews | 12-27 12:00 |
| DOCS-MOBILE-FIRST (the coordinating session, 12-24: the pages an agent reads still say computers first) | 12-24 20:00 | — | `claude/docs-mobile-first` from `claude/release-v0`, a draft PR into it | 12-26 12:00 |
| DOCS-MOBILE-FIRST-REVIEW | 12-24 20:00 | DOCS-MOBILE-FIRST done | blind, §Reviews; not merged | 12-27 12:00 |
| APP-SHELL-PHONE-FIRST (appended by DOCS-MOBILE-FIRST, 12-24) | 12-24 20:40 | — | `docs/queue/APP-SHELL-PHONE-FIRST/page.md` on the ledger; nothing edited | 12-27 12:00 |
| APP-SHELL-PHONE-FIRST-REVIEW | 12-24 20:40 | APP-SHELL-PHONE-FIRST done | blind, §Reviews | 12-28 12:00 |
| APP-SHELL-PHONE-FIRST-FIX (appended by APP-SHELL-PHONE-FIRST-REVIEW, 12-24) | 12-24 21:15 | APP-SHELL-PHONE-FIRST-REVIEW done | `docs/queue/APP-SHELL-PHONE-FIRST/page.md` on the ledger, corrected in place | 12-27 12:00 |
| APP-SHELL-PHONE-FIRST-FIX-REVIEW | 12-24 21:15 | APP-SHELL-PHONE-FIRST-FIX done | blind, §Reviews | 12-28 12:00 |
| APP-SHELL-TAURI-ARM (appended by APP-SHELL-PHONE-FIRST, 12-24) | 12-24 21:10 | APP-SHELL-PHONE-FIRST-REVIEW done, APP-SHELL-PHONE-FIRST-FIX done | `claude/app-shell-tauri-arm`, a protocol, rows and a verdict; no product change | 12-29 12:00 |
| APP-SHELL-TAURI-ARM-REVIEW | 12-24 21:10 | APP-SHELL-TAURI-ARM done | blind, §Reviews; not merged | 12-29 20:00 |
| APP-SHELL-TAURI-LOCALHOST-STALL (appended by APP-SHELL-TAURI-ARM, 12-25) | 12-25 01:04 | APP-SHELL-TAURI-ARM done | `claude/app-shell-tauri-arm`, rows and a verdict; no product change | 12-29 12:00 |
| APP-SHELL-TAURI-LOCALHOST-STALL-REVIEW | 12-25 01:04 | APP-SHELL-TAURI-LOCALHOST-STALL done | blind, §Reviews; not merged | 12-29 20:00 |
| VIEWER-START-STALL (appended by APP-SHELL-TAURI-LOCALHOST-STALL, 12-25) | 12-25 03:20 | — | `claude/app-shell-tauri-arm`, where the page's start stops and its fix | 12-29 12:00 |
| VIEWER-START-STALL-REVIEW | 12-25 03:20 | VIEWER-START-STALL done | blind, §Reviews; not merged | 12-29 20:00 |
| PHONE-SWITCH-FRAMES-OWED (appended by PHONE-PLAN-NATIVE, 12-24: cell S's *nearby* 10 of 10 is not valid for a fill in flight) | 12-24 20:35 | — | `claude/phone-switch-frames-owed` from `claude/release-v0`: the cell, its pre-registered page, an emulator behaviour run; draft PR into it | 12-27 12:00 |
| PHONE-SWITCH-FRAMES-OWED-REVIEW (appended by PHONE-PLAN-NATIVE, 12-24) | 12-24 20:35 | PHONE-SWITCH-FRAMES-OWED done | blind, §Reviews; not merged | 12-27 20:00 |
| PHONE-SWITCH-FRAMES-OWED-FIX (appended by PHONE-SWITCH-FRAMES-OWED-REVIEW, 12-24) | 12-24 22:10 | — | `claude/phone-switch-frames-owed`: cell O by the 20:55 and 21:30 amendments; draft PR 827 updated | 12-27 12:00 |
| PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW | 12-24 22:10 | PHONE-SWITCH-FRAMES-OWED-FIX done | blind, §Reviews; not merged | 12-27 20:00 |
| PHONE-SWITCH-FRAMES-OWED-FIX-2 (appended by PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW, 12-24: B1 rule 5 voids by the outcome) | 12-24 23:50 | — | `claude/phone-switch-frames-owed`: cell O's void rule as a count bound; draft PR 827 updated | 12-27 20:00 |
| PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW (appended by PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW, 12-24) | 12-24 23:50 | PHONE-SWITCH-FRAMES-OWED-FIX-2 done | blind, §Reviews; not merged | 12-28 12:00 |
| PHONE-SWITCH-FRAMES-OWED-FIX-3 (appended by PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW, 12-25: B1 a failed open leaves the verdict) | 12-25 00:30 | — | `claude/phone-switch-frames-owed`: failed opens counted, a stale view voided; draft PR 827 updated | 12-28 20:00 |
| PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW (appended by PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW, 12-25) | 12-25 00:30 | PHONE-SWITCH-FRAMES-OWED-FIX-3 done | blind, §Reviews; not merged | 12-29 12:00 |
| PHONE-SWITCH-FRAMES-OWED-FIX-4 (appended by PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW, 12-25: B1 the worst outcome reads no verdict) | 12-25 01:25 | — | `claude/phone-switch-frames-owed`: the verdict on the first 10 counted, decided early at 2 not riding out; draft PR 827 updated | 12-28 20:00 |
| PHONE-SWITCH-FRAMES-OWED-FIX-4-REVIEW (appended by PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW, 12-25) | 12-25 01:25 | PHONE-SWITCH-FRAMES-OWED-FIX-4 done | blind, §Reviews; not merged | 12-29 20:00 |
| APP-NETWORK-CALLBACK-TIMES (appended by PHONE-PLAN-NATIVE, 12-24: `D_os` has no row and sets the native nearby depth) | 12-24 20:35 | — | `claude/app-network-callback-times` from `claude/release-v0`: an Android logger, its page, an emulator behaviour run; draft PR into it | 12-27 12:00 |
| APP-NETWORK-CALLBACK-TIMES-REVIEW (appended by PHONE-PLAN-NATIVE, 12-24) | 12-24 20:35 | APP-NETWORK-CALLBACK-TIMES done | blind, §Reviews; not merged | 12-27 20:00 |
| APP-NETWORK-CALLBACK-TIMES-FIX (appended by APP-NETWORK-CALLBACK-TIMES-REVIEW, 12-24: B1 a move to no network counted unheard; M1 the clock join unchecked) | 12-24 22:15 | APP-NETWORK-CALLBACK-TIMES-REVIEW done | `claude/app-network-callback-times-fix` from `claude/app-network-callback-times` 33bb68470, a draft PR into it | 12-27 20:00 |
| APP-NETWORK-CALLBACK-TIMES-FIX-REVIEW (appended by APP-NETWORK-CALLBACK-TIMES-REVIEW, 12-24) | 12-24 22:15 | APP-NETWORK-CALLBACK-TIMES-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 12:00 |
| APP-SHELL-PHONE-CELL (appended by PHONE-PLAN-NATIVE, 12-24: the viewer shell and the app's cost have run on an emulator only) | 12-24 20:35 | — | `claude/app-shell-phone-cell` from `claude/app-client-cost` with `claude/release-v0` merged: the phone's commands, the APKs from CI; draft PR into `claude/release-v0` | 12-28 12:00 |
| APP-SHELL-PHONE-CELL-REVIEW (appended by PHONE-PLAN-NATIVE, 12-24) | 12-24 20:35 | APP-SHELL-PHONE-CELL done | blind, §Reviews; not merged | 12-28 20:00 |
| APP-SHELL-PHONE-CELL-FIX (appended by APP-SHELL-PHONE-CELL-REVIEW, 12-24: B1 §A5 not built, B2 other apps' web view processes in the page kept's cost and kills) | 12-24 23:55 | — | `claude/app-shell-phone-cell`, PR 844 updated | 12-28 12:00 |
| APP-SHELL-PHONE-CELL-FIX-REVIEW (appended by APP-SHELL-PHONE-CELL-REVIEW, 12-24) | 12-24 23:55 | APP-SHELL-PHONE-CELL-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-SHELL-WEBSOCKET-FALLBACK (appended by APP-SHELL-PHONE-CELL-FIX, 12-25: the shell's page has no WebSocket to the server, so A5 cannot test §5's claim) | 12-25 01:30 | APP-SHELL-PHONE-CELL-FIX done | `claude/app-shell-phone-cell`, PR 844 updated | 12-28 12:00 |
| APP-SHELL-WEBSOCKET-FALLBACK-REVIEW (appended by APP-SHELL-PHONE-CELL-FIX, 12-25) | 12-25 01:30 | APP-SHELL-WEBSOCKET-FALLBACK done; APP-SHELL-PHONE-CELL-FIX-REVIEW done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-SHELL-PHONE-CELL-FIX-2 (appended by APP-SHELL-PHONE-CELL-FIX-REVIEW, 12-25: B1 the plan's A3 lower bound 2.12 × against the page's 2.05 ×, M1 the `am_kill` by pid untested) | 12-25 02:45 | — | `claude/app-shell-phone-cell`, PR 844 updated; the plan on `claude/work-ledger` | 12-28 12:00 |
| APP-SHELL-PHONE-CELL-FIX-2-REVIEW (appended by APP-SHELL-PHONE-CELL-FIX-REVIEW, 12-25) | 12-25 02:45 | APP-SHELL-PHONE-CELL-FIX-2 done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-SHELL-WEBSOCKET-FALLBACK-FIX (appended by APP-SHELL-WEBSOCKET-FALLBACK-REVIEW, 12-25: B1 the plan's A5 and the page's A5 commands still name the shell's `ws` form) | 12-25 05:45 | — | the plan on `claude/work-ledger`; `claude/app-shell-phone-cell`, PR 844 updated | 12-28 12:00 |
| APP-SHELL-WEBSOCKET-FALLBACK-FIX-REVIEW (appended by APP-SHELL-WEBSOCKET-FALLBACK-REVIEW, 12-25) | 12-25 05:45 | APP-SHELL-WEBSOCKET-FALLBACK-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| NATIVE-FIRST-VERSION-PHONE-ARM (appended by PHONE-PLAN-NATIVE, 12-24: sitting N's reconnect arm is not the version that would ship) | 12-24 20:35 | — | `claude/native-first-version-phone-arm` from `claude/native-shared-switch-parts`: arm `F` in `phone.py`, the client for the phone from CI; draft PR into `claude/native-shared-switch-parts` | 12-28 12:00 |
| NATIVE-FIRST-VERSION-PHONE-ARM-REVIEW (appended by PHONE-PLAN-NATIVE, 12-24) | 12-24 20:35 | NATIVE-FIRST-VERSION-PHONE-ARM done | blind, §Reviews; not merged | 12-28 20:00 |
| NATIVE-KEEP-ALIVE-ARM (appended by NATIVE-FIRST-VERSION-PHONE-ARM-REVIEW, 12-24: sitting N's keep-alive arm, and `F` is `D1`) | 12-24 21:20 | — | `claude/native-keep-alive-arm` from `claude/native-first-version-phone-arm`: arm `E-os-ka` in `phone.py`, the client for the phone from CI; draft PR into `claude/native-first-version-phone-arm` | 12-28 12:00 |
| NATIVE-KEEP-ALIVE-ARM-REVIEW (appended by NATIVE-FIRST-VERSION-PHONE-ARM-REVIEW, 12-24) | 12-24 21:20 | NATIVE-KEEP-ALIVE-ARM done | blind, §Reviews; not merged | 12-28 20:00 |
| NATIVE-KEEP-ALIVE-ARM-FIX (appended by NATIVE-KEEP-ALIVE-ARM-REVIEW, 12-24: what the keep-alive buys, and which arm N runs with it) | 12-24 22:25 | — | `claude/native-keep-alive-arm` (PR 834): §5.3 corrected, §1.6's emulated C0 cell run, N's keep-alive arm chosen by it | 12-28 12:00 |
| NATIVE-KEEP-ALIVE-ARM-FIX-REVIEW (appended by NATIVE-KEEP-ALIVE-ARM-REVIEW, 12-24) | 12-24 22:25 | NATIVE-KEEP-ALIVE-ARM-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| NATIVE-KEEP-ALIVE-LATE-ROUTE (appended by NATIVE-KEEP-ALIVE-ARM-FIX, 12-24: the keep-alive cell's control lived) | 12-24 23:50 | NATIVE-KEEP-ALIVE-ARM-FIX-REVIEW done | `claude/native-keep-alive-late-route` from `claude/native-keep-alive-arm`'s reviewed commit, a draft PR into it | 12-28 12:00 |
| NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW | 12-24 23:50 | NATIVE-KEEP-ALIVE-LATE-ROUTE done | blind, §Reviews; not merged | 12-28 20:00 |
| NATIVE-KEEP-ALIVE-LATE-ROUTE-FIX (appended by NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW, 12-25: the resumes on one origin) | 12-25 00:15 | — | `claude/native-keep-alive-late-route` (PR 845): B1 of `docs/queue/NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW/findings.md` | 12-28 12:00 |
| NATIVE-KEEP-ALIVE-LATE-ROUTE-FIX-REVIEW (appended by NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW, 12-25) | 12-25 00:15 | NATIVE-KEEP-ALIVE-LATE-ROUTE-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| NATIVE-C0-FILL-MOVES (appended by NATIVE-KEEP-ALIVE-LATE-ROUTE, 12-25: C0's fill no longer dies on the netem emulation) | 12-25 00:30 | — | `claude/native-c0-fill-moves` from `claude/native-keep-alive-late-route`'s tip, a draft PR into it | 12-28 20:00 |
| NATIVE-C0-FILL-MOVES-REVIEW | 12-25 00:30 | NATIVE-C0-FILL-MOVES done | blind, §Reviews; not merged | 12-29 12:00 |
| NATIVE-C0-FILL-MOVES-FIX (appended by NATIVE-C0-FILL-MOVES-REVIEW, 12-25: B1, the verdict applied to a server Sitting 3 does not run; m1, m4) | 12-25 03:13 | — | `claude/native-c0-fill-moves`, PR 860 updated, and the ledger's Sitting 3 | 12-28 20:00 |
| NATIVE-C0-FILL-MOVES-FIX-REVIEW (appended by NATIVE-C0-FILL-MOVES-REVIEW, 12-25) | 12-25 03:13 | NATIVE-C0-FILL-MOVES-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| ZERO-RTT-ARM (appended by PHONE-PLAN-NATIVE, 12-24: 0-RTT cannot run, the server refuses it) | 12-24 20:35 | NATIVE-TRANSPORT-DECISION-REVIEW done | a verdict in its status file, and only if it builds, `claude/zero-rtt-arm` from `claude/native-shared-switch-parts`, draft PR into it | 12-29 12:00 |
| ZERO-RTT-ARM-REVIEW (appended by PHONE-PLAN-NATIVE, 12-24) | 12-24 20:35 | ZERO-RTT-ARM done | blind, §Reviews; not merged | 12-29 20:00 |
| RECONNECT-CASES-HOW-OFTEN (the coordinating session, 12-24: the owner asks how common the cases are that only a reconnect serves) | 12-24 15:30 | — | `claude/reconnect-cases` from `claude/release-v0`, a page and a draft PR into it | 12-27 12:00 |
| RECONNECT-CASES-HOW-OFTEN-REVIEW | 12-24 15:30 | RECONNECT-CASES-HOW-OFTEN done | blind, §Reviews; not merged | 12-28 12:00 |
| RECONNECT-CASES-HOW-OFTEN-FIX | 12-24 16:30 | RECONNECT-CASES-HOW-OFTEN-REVIEW done | `claude/reconnect-cases`, PR 821 updated | 12-27 12:00 |
| RECONNECT-CASES-HOW-OFTEN-FIX-REVIEW | 12-24 16:30 | RECONNECT-CASES-HOW-OFTEN-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| REPORT-ASKS-AGAIN (the coordinating session, 12-24: the owner's yes to new words and asking everyone again) | 12-24 15:30 | — | `claude/visit-records-switches`, PR 798 updated | 12-27 12:00 |
| REPORT-ASKS-AGAIN-REVIEW | 12-24 15:30 | REPORT-ASKS-AGAIN done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 12:00 |
| MEMORY-BUDGET-FROM-DEVICE (the coordinating session, 12-24: the owner wants the frames' memory to follow what the device has free) | 12-24 15:30 | — | `claude/memory-budget-from-device` from `claude/release-v0`, a design and a draft PR into it | 12-27 12:00 |
| MEMORY-BUDGET-FROM-DEVICE-REVIEW | 12-24 15:30 | MEMORY-BUDGET-FROM-DEVICE done | blind, §Reviews; not merged | 12-28 12:00 |
| MEMORY-BUDGET-FROM-DEVICE-FIX (MEMORY-BUDGET-FROM-DEVICE-REVIEW, 12-24: B1) | 12-24 16:00 | MEMORY-BUDGET-FROM-DEVICE-REVIEW done | `claude/memory-budget-from-device`, PR 820 updated | 12-28 12:00 |
| MEMORY-BUDGET-FROM-DEVICE-FIX-REVIEW | 12-24 16:00 | MEMORY-BUDGET-FROM-DEVICE-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| REDIAL-FILL-ONCE (the coordinating session, 12-24: taken alone from PR 799, which is not adopted) | 12-24 15:30 | — | `claude/redial-fill-once` from `claude/release-v0`, a draft PR into it | 12-27 12:00 |
| REDIAL-FILL-ONCE-REVIEW | 12-24 15:30 | REDIAL-FILL-ONCE done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 12:00 |
| E-LOSS-J1-TAIL-TRACE (appended by ONE-DOWNLOADER-RECOUNT) | 12-24 01:59 | — | `claude/one-downloader-trial`, PR 771 updated: the trace on the page | 12-27 12:00 |
| E-LOSS-J1-TAIL-TRACE-REVIEW (ready since 02:28, hidden until 12-24 12:35: `due.py` misread a name whose first part is one letter) | 12-24 01:59 | E-LOSS-J1-TAIL-TRACE done | blind, §Reviews; not merged | 12-28 12:00 |
| E-LOSS-J1-TAIL-TRACE-FIX (appended by E-LOSS-J1-TAIL-TRACE-REVIEW, 12-24: B1 the brief's tail correction not applied; M1, M2) | 12-24 13:00 | — | `claude/one-downloader-trial`; the page; PR 771 updated | 12-27 12:00 |
| E-LOSS-J1-TAIL-TRACE-FIX-REVIEW (appended by E-LOSS-J1-TAIL-TRACE-REVIEW, 12-24) | 12-24 13:00 | E-LOSS-J1-TAIL-TRACE-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| NATIVE-SHARED-SWITCH-PARTS (the coordinating session, 12-24) | 12-24 00:14 | — | `claude/native-shared-switch-parts`, a draft PR | 12-27 12:00 |
| NATIVE-SHARED-SWITCH-PARTS-REVIEW | 12-24 00:14 | NATIVE-SHARED-SWITCH-PARTS done | blind, §Reviews; not merged | 12-28 12:00 |
| RELEASE-GATHER-5 (the coordinating session, 12-24) | 12-24 00:14 | RELEASE-GATHER-4-REVIEW done | `claude/release-gather-5`, a draft PR | 12-26 12:00 |
| RELEASE-GATHER-5-REVIEW | 12-24 00:14 | RELEASE-GATHER-5 done | blind, §Reviews; not merged | 12-26 20:00 |
| REPORTS-IN-SERVER-BUILD (the coordinating session, 12-24) | 12-24 02:00 | REPORTS-IN-SERVER-DESIGN done | `claude/reports-in-server-build`, a draft PR into `claude/release-v0` | 12-26 12:00 |
| REPORTS-IN-SERVER-BUILD-REVIEW | 12-24 02:00 | REPORTS-IN-SERVER-BUILD done | blind, §Reviews; not merged | 12-26 12:00 |
| REPORTS-IN-SERVER-BUILD-FIX (appended by REPORTS-IN-SERVER-BUILD-REVIEW, 12-24: B1 the exact server keeps reports no switch reaches; B2 the phone dry run passes a removed flag) | 12-24 03:35 | — | `claude/reports-in-server-build`, PR 795 updated | 12-26 20:00 |
| REPORTS-IN-SERVER-BUILD-FIX-REVIEW (appended by REPORTS-IN-SERVER-BUILD-REVIEW, 12-24) | 12-24 03:35 | REPORTS-IN-SERVER-BUILD-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-27 12:00 |
| NEARBY-STRIP-AGAINST-DESIGN (the coordinating session, 12-24) | 12-24 02:16 | — | `claude/nearby-strip-design`, a draft PR into `claude/release-v0` | 12-25 20:00 |
| NEARBY-STRIP-AGAINST-DESIGN-REVIEW | 12-24 02:16 | NEARBY-STRIP-AGAINST-DESIGN done | blind, §Reviews; not merged | 12-25 20:00 |
| NEARBY-PLAY-TIME (appended by NEARBY-STRIP-AGAINST-DESIGN, 12-24) | 12-24 04:30 | NEARBY-STRIP-AGAINST-DESIGN-REVIEW done | `claude/nearby-play-time` from `claude/nearby-strip-design`; page, rows; draft PR into it | 12-27 20:00 |
| NEARBY-PLAY-TIME-REVIEW (appended by NEARBY-STRIP-AGAINST-DESIGN, 12-24) | 12-24 04:30 | NEARBY-PLAY-TIME done | blind, §Reviews; not merged | 12-28 20:00 |
| NEARBY-PLAY-TIME-FIX (appended by NEARBY-PLAY-TIME-REVIEW, 12-24: B1 P3 redefined on seen data, B2 the release's G 1 lateness misattributed; M1, M2) | 12-24 05:33 | — | `claude/nearby-play-time`; page, rows; PR 809 updated | 12-27 20:00 |
| NEARBY-PLAY-TIME-FIX-REVIEW (appended by NEARBY-PLAY-TIME-REVIEW, 12-24) | 12-24 05:33 | NEARBY-PLAY-TIME-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| NEARBY-STRIP-AGAINST-DESIGN-FIX (appended by NEARBY-STRIP-AGAINST-DESIGN-REVIEW, 12-24: B1 the promise relaxed after the fix, "every place matches" against it; M1 a test re-recorded from the fix) | 12-24 03:15 | — | `claude/nearby-strip-design`, PR 799 updated | 12-26 20:00 |
| NEARBY-STRIP-AGAINST-DESIGN-FIX-REVIEW (appended by NEARBY-STRIP-AGAINST-DESIGN-REVIEW, 12-24) | 12-24 03:15 | NEARBY-STRIP-AGAINST-DESIGN-FIX done | blind, §Reviews; not merged | 12-27 20:00 |
| VIEW-MEMORY-BY-DEVICE (the coordinating session, 12-24) | 12-24 02:16 | — | `claude/view-memory-by-device`, one page, a draft PR | 12-26 12:00 |
| VIEW-MEMORY-BY-DEVICE-REVIEW | 12-24 02:16 | VIEW-MEMORY-BY-DEVICE done | blind, §Reviews; not merged | 12-26 12:00 |
| VIEW-MEMORY-REPORT (VIEW-MEMORY-BY-DEVICE, 12-24) | 12-24 05:10 | VIEW-MEMORY-BY-DEVICE-REVIEW done | `claude/view-memory-report` from `claude/release-v0`, a draft PR | 12-27 12:00 |
| VIEW-MEMORY-REPORT-REVIEW | 12-24 05:10 | VIEW-MEMORY-REPORT done | blind, §Reviews; not merged | 12-27 12:00 |
| RELEASE-GATHER-6 (the coordinating session, 12-24) | 12-24 09:30 | RELEASE-GATHER-5-REVIEW done | `claude/release-gather-6`, a draft PR into `claude/release-v0` | 12-24 16:00 |
| RELEASE-GATHER-6-REVIEW | 12-24 09:30 | RELEASE-GATHER-6 done | blind, §Reviews; not merged | 12-24 16:00 |
| GATHER-6-LEFT-OUT (appended by RELEASE-GATHER-6, 12-24) | 12-24 09:56 | — | `claude/release-gather-6` merged into each of `claude/lab-stamps-out`, `claude/visit-records-switches`, `claude/reports-in-server-build`, `claude/nearby-strip-design`; PRs 805, 798, 795, 799 updated | 12-26 12:00 |
| GATHER-6-LEFT-OUT-REVIEW | 12-24 09:56 | GATHER-6-LEFT-OUT done | blind, §Reviews; ends "ready to merge: branch, commit" for each | 12-26 20:00 |
| NEARBY-WINDOW-ON-GATHER-6 (appended by GATHER-6-LEFT-OUT, 12-24) | 12-24 10:25 | — | `claude/release-gather-6` merged into `claude/nearby-strip-design`, the re-dial's repeated fill fixed; PR 799 updated | 12-27 12:00 |
| NEARBY-WINDOW-ON-GATHER-6-REVIEW | 12-24 10:25 | NEARBY-WINDOW-ON-GATHER-6 done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-27 20:00 |
| REPORTS-BEHIND-TUNNEL (appended by GATHER-6-LEFT-OUT, 12-24) | 12-24 10:25 | — | `claude/release-gather-6` merged into `claude/reports-in-server-build`, the report's address behind nginx's tunnel; PR 795 updated | 12-27 12:00 |
| REPORTS-BEHIND-TUNNEL-REVIEW | 12-24 10:25 | REPORTS-BEHIND-TUNNEL done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-27 20:00 |
| BY-HAND-REPORTS-IN-SERVER (appended by REPORTS-BEHIND-TUNNEL, 12-24; renamed 13:10: its first name was a finished row's, so it never started) | 12-24 10:40 | — | `claude/by-hand-reports` from `claude/reports-in-server-build` `8c14ea0d5`: `deploy/BY-HAND.md` and its workflow keep reports in the server; draft PR into `claude/reports-in-server-build` | 12-28 12:00 |
| BY-HAND-REPORTS-IN-SERVER-REVIEW | 12-24 10:40 | BY-HAND-REPORTS-IN-SERVER done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 20:00 |
| BY-HAND-REPORTS-IN-SERVER-FIX (appended by BY-HAND-REPORTS-IN-SERVER-REVIEW, 12-24: B1 CI's gate red on the merged tree, an unresolved path) | 12-24 14:30 | — | `claude/by-hand-reports`, PR 818 updated | 12-28 12:00 |
| BY-HAND-REPORTS-IN-SERVER-FIX-REVIEW | 12-24 14:30 | BY-HAND-REPORTS-IN-SERVER-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 20:00 |
| WEB-HOST-TUNNEL-READER (**held**: the owner's §10.6 answer, (b); appended by REPORTS-BEHIND-TUNNEL-REVIEW, 12-24: with `WEB_HOST_NETWORK=1` every tunnelled reader counts as nginx's one address) | 12-24 12:00 | REPORTS-BEHIND-TUNNEL-REVIEW done | `claude/web-host-tunnel-reader` from `claude/reports-in-server-build`, a draft PR into it | 12-29 12:00 |
| WEB-HOST-TUNNEL-READER-REVIEW (appended by REPORTS-BEHIND-TUNNEL-REVIEW, 12-24) | 12-24 12:00 | WEB-HOST-TUNNEL-READER done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 20:00 |
| TO-DECIDE-12-24 (the coordinating session, 12-24) | 12-24 11:15 | — | `docs/queue/TO-DECIDE-12-24.md` on `claude/work-ledger` | 12-24 16:00 |
| NEARBY-SMALL-WINDOW (the coordinating session, 12-24) | 12-24 02:00 | — | `claude/nearby-small-window`, a draft PR into `claude/release-v0` | 12-25 20:00 |
| NEARBY-SMALL-WINDOW-REVIEW | 12-24 02:00 | NEARBY-SMALL-WINDOW done | blind, §Reviews; not merged | 12-25 20:00 |
| NEARBY-SMALL-WINDOW-FIX (appended by NEARBY-SMALL-WINDOW-REVIEW, 12-24) | 12-24 04:00 | NEARBY-SMALL-WINDOW-REVIEW done | `claude/nearby-small-window`, PR 802 updated | 12-26 20:00 |
| NEARBY-SMALL-WINDOW-FIX-REVIEW | 12-24 04:00 | NEARBY-SMALL-WINDOW-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-27 12:00 |
| APP-ROUTES-JUDGED (the coordinating session, 12-24) | 12-24 02:00 | — | `claude/app-options`, PR 707 updated | 12-26 12:00 |
| APP-ROUTES-JUDGED-REVIEW | 12-24 02:00 | APP-ROUTES-JUDGED done | blind, §Reviews; not merged | 12-26 12:00 |
| APP-ROUTES-JUDGED-FIX (appended by APP-ROUTES-JUDGED-REVIEW, 12-24) | 12-24 03:30 | — | `claude/app-options`, PR 707 updated | 12-26 12:00 |
| APP-ROUTES-JUDGED-FIX-REVIEW | 12-24 03:40 | APP-ROUTES-JUDGED-FIX done | blind, §Reviews; not merged | 12-26 20:00 |
| APP-CLIENT-COST-EMULATED (appended by APP-ROUTES-JUDGED, 12-24) | 12-24 02:20 | — | `claude/app-client-cost`, the page and its rows, a draft PR into `claude/app-options` | 12-29 12:00 |
| APP-CLIENT-COST-EMULATED-REVIEW | 12-24 02:20 | APP-CLIENT-COST-EMULATED done | blind, §Reviews; not merged | 12-29 20:00 |
| EXACT-IN-ITS-OWN-FILE (the coordinating session, 12-24) | 12-24 02:00 | ONE-DOWNLOADER-RECOUNT done | `claude/one-downloader-design`, PR 761 updated | 12-26 12:00 |
| EXACT-IN-ITS-OWN-FILE-REVIEW | 12-24 02:00 | EXACT-IN-ITS-OWN-FILE done | blind, §Reviews; not merged | 12-26 12:00 |
| EXACT-IN-ITS-OWN-FILE-FIX (appended by EXACT-IN-ITS-OWN-FILE-REVIEW, 12-24) | 12-24 03:30 | EXACT-IN-ITS-OWN-FILE-REVIEW done | `claude/one-downloader-design`, PR 761 updated | 12-26 20:00 |
| EXACT-IN-ITS-OWN-FILE-FIX-REVIEW | 12-24 03:30 | EXACT-IN-ITS-OWN-FILE-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| EXACT-OWN-FILE-BUILD (the owner's yes 12-24, after the lossy trace's review; appended by EXACT-IN-ITS-OWN-FILE, 12-24) | 12-24 03:00 | E-LOSS-J1-TAIL-TRACE-FIX-REVIEW done | `claude/exact-own-file` from `claude/one-downloader-trial`, draft PR into it; a dated section of `exact-frames-as-further-indexes.md` | 12-29 12:00 |
| EXACT-OWN-FILE-BUILD-REVIEW | 12-24 03:00 | EXACT-OWN-FILE-BUILD done | blind, §Reviews; not merged | 12-29 20:00 |
| EXACT-OWN-FILE-DIAL-FIX (appended by EXACT-OWN-FILE-BUILD, 12-24) | 12-24 21:30 | EXACT-OWN-FILE-BUILD done | `claude/exact-own-file-dial` from `claude/exact-own-file`, draft PR into it; a dated section of `exact-frames-as-further-indexes.md` | 12-29 12:00 |
| EXACT-OWN-FILE-DIAL-FIX-REVIEW | 12-24 21:30 | EXACT-OWN-FILE-DIAL-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| EXACT-OWN-FILE-REDIAL-FIX (appended by EXACT-OWN-FILE-BUILD-REVIEW, 12-24) | 12-24 22:30 | EXACT-OWN-FILE-DIAL-FIX done | `claude/exact-own-file-redial` from `claude/exact-own-file-dial`, draft PR into it; a dated section of `exact-frames-as-further-indexes.md` | 12-29 12:00 |
| EXACT-OWN-FILE-REDIAL-FIX-REVIEW | 12-24 22:30 | EXACT-OWN-FILE-REDIAL-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| EXACT-OWN-FILE-REDIAL-TEST (appended by EXACT-OWN-FILE-REDIAL-FIX-REVIEW, 12-25) | 12-25 00:40 | EXACT-OWN-FILE-REDIAL-FIX-REVIEW done | on `claude/exact-own-file-redial` (or the branch it was merged into), draft PR into `claude/exact-own-file-dial` | 12-29 12:00 |
| EXACT-OWN-FILE-REDIAL-TEST-REVIEW | 12-25 00:40 | EXACT-OWN-FILE-REDIAL-TEST done | blind, §Reviews; not merged | 12-29 20:00 |
| MESSAGES-COMPLETE (the coordinating session, 12-24) | 12-24 02:00 | — | `claude/ideal-protocol`, PR 763 updated | 12-25 20:00 |
| MESSAGES-COMPLETE-REVIEW | 12-24 02:00 | MESSAGES-COMPLETE done | blind, §Reviews; not merged | 12-25 20:00 |
| MESSAGES-COMPLETE-FIX | 12-24 03:38 | MESSAGES-COMPLETE-REVIEW done | `docs/design/protocol.md` on `claude/ideal-protocol`, PR 763 updated | 12-25 20:00 |
| MESSAGES-COMPLETE-FIX-REVIEW | 12-24 03:38 | MESSAGES-COMPLETE-FIX done | blind, §Reviews; not merged | 12-26 12:00 |
| SWITCHES-HOW-OFTEN (the coordinating session, 12-24) | 12-24 02:00 | — | `claude/switch-cases`, PR 762 updated | 12-26 12:00 |
| SWITCHES-HOW-OFTEN-REVIEW | 12-24 02:00 | SWITCHES-HOW-OFTEN done | blind, §Reviews; not merged | 12-26 12:00 |
| VISIT-RECORDS-SWITCHES (the coordinating session, 12-24) | 12-24 02:00 | REPORTS-IN-SERVER-DESIGN done | `claude/visit-records-switches`, a draft PR into `claude/release-v0` | 12-26 12:00 |
| VISIT-RECORDS-SWITCHES-REVIEW | 12-24 02:00 | VISIT-RECORDS-SWITCHES done | blind, §Reviews; not merged | 12-27 12:00 |
| VISIT-RECORDS-SWITCHES-FIX (appended by VISIT-RECORDS-SWITCHES-REVIEW, 12-24) | 12-24 04:30 | — | `claude/visit-records-switches`, PR 798 updated | 12-27 12:00 |
| VISIT-RECORDS-SWITCHES-FIX-REVIEW (appended by VISIT-RECORDS-SWITCHES-REVIEW, 12-24) | 12-24 04:30 | VISIT-RECORDS-SWITCHES-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 12:00 |
| APP-CHANGE-WITH-FRAME-OWED (the coordinating session, 12-24) | 12-24 02:00 | — | `claude/app-change-frame-owed`, a draft PR | 12-28 12:00 |
| APP-CHANGE-WITH-FRAME-OWED-REVIEW | 12-24 02:00 | APP-CHANGE-WITH-FRAME-OWED done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-CHANGE-WITH-FRAME-OWED-FIX (appended by APP-CHANGE-WITH-FRAME-OWED-REVIEW, 12-24: M1 the port's bytes "paid" are the emulator NAT's; m1-m6) | 12-24 05:55 | — | `claude/app-change-frame-owed`, PR 806 updated | 12-27 12:00 |
| APP-CHANGE-WITH-FRAME-OWED-FIX-REVIEW (appended by APP-CHANGE-WITH-FRAME-OWED-REVIEW, 12-24) | 12-24 05:55 | APP-CHANGE-WITH-FRAME-OWED-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| TRUNCATED-FRAME-OWED (appended by APP-CHANGE-WITH-FRAME-OWED, 12-24) | 12-24 05:20 | — | `claude/truncated-frame-owed`, a draft PR into `claude/release-v0` | 12-27 12:00 |
| TRUNCATED-FRAME-OWED-REVIEW | 12-24 05:20 | TRUNCATED-FRAME-OWED done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 12:00 |
| TRUNCATED-FRAME-OWED-FIX (appended by TRUNCATED-FRAME-OWED-REVIEW, 12-24: B1) | 12-24 06:30 | — | `claude/truncated-frame-owed` (PR 810) | 12-27 12:00 |
| TRUNCATED-FRAME-OWED-FIX-REVIEW | 12-24 06:30 | TRUNCATED-FRAME-OWED-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 12:00 |
| OLD-SESSION-CLOSED (appended by APP-CHANGE-WITH-FRAME-OWED, 12-24) | 12-24 05:20 | — | `claude/old-session-closed`, a draft PR into `claude/release-v0` | 12-27 12:00 |
| OLD-SESSION-CLOSED-REVIEW | 12-24 05:20 | OLD-SESSION-CLOSED done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 12:00 |
| IDLE-SESSION-REDIAL (appended by OLD-SESSION-CLOSED, 12-24) | 12-24 06:25 | — | `claude/idle-session-redial`, a draft PR into `claude/release-v0` | 12-28 12:00 |
| IDLE-SESSION-REDIAL-REVIEW | 12-24 06:25 | IDLE-SESSION-REDIAL done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 12:00 |
| WINDOW-IDLE-SESSION (appended by IDLE-SESSION-REDIAL-REVIEW, 12-24) | 12-24 07:30 | — | `claude/window-idle-session`, a draft PR into `claude/release-v0` | 12-29 12:00 |
| WINDOW-IDLE-SESSION-REVIEW | 12-24 07:30 | WINDOW-IDLE-SESSION done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 18:00 |
| WANT-MESSAGE-TRIAL (the coordinating session, 12-24) | 12-24 02:16 | MESSAGES-COMPLETE-REVIEW done | `claude/want-message-trial`, a draft PR | 12-28 12:00 |
| WANT-MESSAGE-TRIAL-REVIEW | 12-24 02:16 | WANT-MESSAGE-TRIAL done | blind, §Reviews; not merged | 12-29 12:00 |
| WANT-MESSAGE-TRIAL-FIX (appended by WANT-MESSAGE-TRIAL-REVIEW, 12-24: B1 C's re-sends are the server's bytes ahead and the want naming frames on their way, C not at its best; M1) | 12-24 06:20 | — | `claude/want-message-trial`; page, rows; PR 812 updated | 12-28 20:00 |
| WANT-MESSAGE-TRIAL-FIX-REVIEW (appended by WANT-MESSAGE-TRIAL-REVIEW, 12-24) | 12-24 06:20 | WANT-MESSAGE-TRIAL-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| SIMPLIFY-SEARCH-12-24 (the coordinating session, 12-24) | 12-24 02:16 | RELEASE-GATHER-5-REVIEW done | `claude/simplify-search-1224`, one page | 12-27 12:00 |
| SIMPLIFY-SEARCH-12-24-REVIEW | 12-24 02:16 | SIMPLIFY-SEARCH-12-24 done | blind, §Reviews; not merged | 12-28 12:00 |
| CINE-LOG-ON-ASK (appended by SIMPLIFY-SEARCH-12-24, 12-24) | 12-24 02:30 | — | `claude/cine-log-on-ask`, a draft PR into `claude/release-v0` | 12-27 12:00 |
| CINE-LOG-ON-ASK-REVIEW | 12-24 02:30 | CINE-LOG-ON-ASK done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 12:00 |
| SIMPLIFY-SEARCH-12-24-FIX (appended by SIMPLIFY-SEARCH-12-24-REVIEW, 12-24) | 12-24 04:35 | — | `claude/simplify-search-1224`, PR 794 updated | 12-27 12:00 |
| SIMPLIFY-SEARCH-12-24-FIX-REVIEW | 12-24 04:35 | SIMPLIFY-SEARCH-12-24-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| LAB-STAMPS-OUT (appended by SIMPLIFY-SEARCH-12-24-REVIEW, 12-24) | 12-24 04:35 | — | `claude/lab-stamps-out`, a draft PR into `claude/release-v0` | 12-28 12:00 |
| LAB-STAMPS-OUT-REVIEW | 12-24 04:35 | LAB-STAMPS-OUT done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 12:00 |
| TLS-READ-ONCE (appended by SIMPLIFY-SEARCH-12-24-REVIEW, 12-24) | 12-24 04:35 | — | `claude/tls-read-once`, a draft PR into `claude/release-v0` | 12-28 12:00 |
| TLS-READ-ONCE-REVIEW | 12-24 04:35 | TLS-READ-ONCE done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 12:00 |
| ONE-SERVER-PAIR (appended by SIMPLIFY-SEARCH-12-24-FIX-REVIEW, 12-24) | 12-24 04:55 | — | `claude/one-server-pair`, a draft PR into `claude/release-v0` | 12-28 12:00 |
| ONE-SERVER-PAIR-REVIEW | 12-24 04:55 | ONE-SERVER-PAIR done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 12:00 |
| RELEASE-GATHER-4 (the coordinating session, 12-23) | 12-23 23:48 | — | `claude/release-gather-4`, a draft PR into `claude/release-v0` | 12-26 12:00 |
| RELEASE-GATHER-4-REVIEW | 12-23 23:48 | RELEASE-GATHER-4 done | blind, §Reviews; not merged: the owner's word | 12-26 20:00 |
| CHECK-WINDOWED-SERIES-FIX (RELEASE-GATHER-4, 12-24) | 12-24 00:40 | — | `claude/check-windowed-series-fix`, a draft PR into `claude/release-v0` | 12-26 12:00 |
| CHECK-WINDOWED-SERIES-FIX-REVIEW | 12-24 00:40 | CHECK-WINDOWED-SERIES-FIX done | blind, §Reviews; not merged | 12-26 20:00 |
| ONE-DOWNLOADER-RECOUNT (the coordinating session, 12-23) | 12-23 23:48 | — | `claude/one-downloader-trial`, PR 771 updated | 12-27 12:00 |
| ONE-DOWNLOADER-RECOUNT-REVIEW | 12-23 23:48 | ONE-DOWNLOADER-RECOUNT done | blind, §Reviews | 12-28 12:00 |
| BBR-START-FOR-RELEASE (the coordinating session, 12-23) | 12-23 23:48 | — | `claude/bbr-start-for-release`, a draft PR into `claude/release-v0` | 12-27 12:00 |
| BBR-START-FOR-RELEASE-REVIEW | 12-23 23:48 | BBR-START-FOR-RELEASE done | blind, §Reviews; not merged | 12-28 12:00 |
| BBR-START-FOR-RELEASE-FIX (found by BBR-START-FOR-RELEASE-REVIEW, 12-24) | 12-24 01:05 | — | `claude/bbr-start-for-release`, PR 785 updated | 12-27 12:00 |
| BBR-START-FOR-RELEASE-FIX-REVIEW | 12-24 01:05 | BBR-START-FOR-RELEASE-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| BBR-START-UNDER-BOUND (found by BBR-START-FOR-RELEASE, 12-24) | 12-24 02:16 | — | `claude/bbr-start-for-release-run`, rows and the page's new section on `claude/bbr-start-for-release` | 12-28 12:00 |
| BBR-START-UNDER-BOUND-REVIEW | 12-24 02:16 | BBR-START-UNDER-BOUND done | blind, §Reviews | 12-29 12:00 |
| BBR-START-UNDER-BOUND-FIX (appended by BBR-START-UNDER-BOUND-REVIEW, 12-24) | 12-24 04:18 | — | `loss_bound.rs` on `claude/bbr-bound-first-round`; §8 and the design line corrected on `claude/bbr-start-for-release` | 12-28 12:00 |
| BBR-START-UNDER-BOUND-FIX-REVIEW | 12-24 04:18 | BBR-START-UNDER-BOUND-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 12:00 |
| PATCH-APPLY-SILENT-FIX (found by BBR-START-FOR-RELEASE, 12-24) | 12-24 01:30 | — | `claude/patch-apply-silent-fix`, a draft PR into `claude/release-v0` | 12-28 12:00 |
| PATCH-APPLY-SILENT-FIX-REVIEW | 12-24 01:30 | PATCH-APPLY-SILENT-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| RELEASE-GATHER-3 (the coordinating session, 12-23) | 12-23 18:56 | — | `claude/release-gather-3`, a draft PR into `claude/release-v0` | 12-24 12:00 |
| RELEASE-GATHER-3-REVIEW | 12-23 18:56 | RELEASE-GATHER-3 done | blind, §Reviews; not merged: the owner's word | 12-24 16:00 |
| REPORTS-WITHOUT-LOOPBACK (the coordinating session, 12-23: a host is waiting for it) | 12-23 19:04 | — | `claude/reports-without-loopback`, a draft PR into `claude/release-v0` | 12-24 12:00 |
| REPORTS-WITHOUT-LOOPBACK-REVIEW | 12-23 19:04 | REPORTS-WITHOUT-LOOPBACK done | blind, §Reviews; not merged | 12-24 18:00 |
| BY-HAND-NO-INNER (appended by REPORTS-WITHOUT-LOOPBACK, 12-23: the by-hand page keeps the old hop) | 12-23 19:50 | REPORTS-WITHOUT-LOOPBACK-REVIEW done, BY-HAND-ANY-HOST-FIX-REVIEW done | `claude/host-by-hand`, PR 758 updated | 12-26 20:00 |
| BY-HAND-NO-INNER-REVIEW (appended by REPORTS-WITHOUT-LOOPBACK, 12-23) | 12-23 19:50 | BY-HAND-NO-INNER done | blind, §Reviews; not merged | 12-27 12:00 |
| CHECK-WINDOWED-SERIES (the coordinating session, 12-23) | 12-23 18:56 | — | `claude/check-windowed-series`, a draft PR into `claude/release-v0` | 12-26 12:00 |
| CHECK-WINDOWED-SERIES-REVIEW | 12-23 18:56 | CHECK-WINDOWED-SERIES done | blind, §Reviews | 12-27 12:00 |
| BY-HAND-REPORTS (the coordinating session, 12-23: the owner wants telemetry in the by-hand deploy) | 12-23 17:20 | HOST-BY-HAND-GUIDE-FIX done | `claude/host-by-hand`, PR 758 updated | 12-24 12:00 |
| BY-HAND-REPORTS-REVIEW | 12-23 17:20 | BY-HAND-REPORTS done | blind, §Reviews; not merged | 12-24 20:00 |
| BY-HAND-REPORTS-FIX (appended by BY-HAND-REPORTS-REVIEW, 12-23: B1, B2, B3; m1, m2) | 12-23 17:50 | — | `claude/host-by-hand`, PR 758 updated | 12-24 20:00 |
| BY-HAND-REPORTS-FIX-REVIEW (appended by BY-HAND-REPORTS-REVIEW, 12-23) | 12-23 17:50 | BY-HAND-REPORTS-FIX done | blind, §Reviews; not merged | 12-25 12:00 |
| BY-HAND-REPORTS-FIX-2 (appended by BY-HAND-REPORTS-FIX-REVIEW, 12-23: M1) | 12-23 18:35 | — | `claude/host-by-hand`, PR 758 updated | 12-25 12:00 |
| BY-HAND-REPORTS-FIX-2-REVIEW (appended by BY-HAND-REPORTS-FIX-REVIEW, 12-23) | 12-23 18:35 | BY-HAND-REPORTS-FIX-2 done | blind, §Reviews; not merged | 12-25 20:00 |
| BY-HAND-ANY-HOST (the coordinating session, 12-23: the owner asks what a host without nginx does) | 12-23 17:30 | BY-HAND-REPORTS-FIX done | `claude/new-machine`, a draft PR into `claude/release-v0`, `claude/host-by-hand` merged in | 12-24 20:00 |
| BY-HAND-ANY-HOST-REVIEW | 12-23 17:30 | BY-HAND-ANY-HOST done | blind, §Reviews; not merged | 12-25 12:00 |
| BY-HAND-ANY-HOST-FIX (appended by BY-HAND-ANY-HOST-REVIEW, 12-23: M1; m1 to m3) | 12-23 19:20 | BY-HAND-REPORTS-FIX-2-REVIEW done | `claude/host-by-hand` (PR 758) and `claude/new-machine` (PR 769) updated | 12-25 20:00 |
| BY-HAND-ANY-HOST-FIX-REVIEW (appended by BY-HAND-ANY-HOST-REVIEW, 12-23) | 12-23 19:20 | BY-HAND-ANY-HOST-FIX done | blind, §Reviews; not merged | 12-26 12:00 |
| RELEASE-LAB-HOST | 12-23 16:24 | — | the lab host at `f893d7743`, checked from outside; its status file | 12-23 17:15 |
| RELEASE-LAB-HOST-REVIEW | 12-23 16:24 | RELEASE-LAB-HOST done | blind, §Reviews; not merged | 12-24 12:00 |
| LAB-HOST-EARLIER | 12-23 16:19 | — | the lab host at `d38be878b`, checked from outside; its status file | 12-23 17:30 |
| WIFI-FIX-CODE-REVIEW | 12-23 16:19 | — | blind, of the code of `claude/wifi-loss-websocket-fix` at its tip; its status file | 12-23 17:30 |
| WIFI-SWITCH-DURING-DIAL-FIX | 12-23 16:40 | WIFI-LOSS-WEBSOCKET-FIX done | `claude/wifi-switch-during-dial-fix` from `claude/wifi-loss-websocket-fix`'s tip; draft PR into `claude/release-v0` | 12-27 12:00 |
| WIFI-SWITCH-DURING-DIAL-FIX-REVIEW | 12-23 16:40 | WIFI-SWITCH-DURING-DIAL-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| WIFI-SWITCH-DURING-DIAL-FIX-2 (appended by WIFI-SWITCH-DURING-DIAL-FIX-REVIEW, 12-23) | 12-23 17:24 | WIFI-SWITCH-DURING-DIAL-FIX-REVIEW done | `claude/wifi-switch-during-dial-fix`, PR 766 updated | 12-28 12:00 |
| WIFI-SWITCH-DURING-DIAL-FIX-2-REVIEW (appended by WIFI-SWITCH-DURING-DIAL-FIX-REVIEW, 12-23) | 12-23 17:24 | WIFI-SWITCH-DURING-DIAL-FIX-2 done | blind, §Reviews; not merged | 12-29 12:00 |
| SWITCH-CASES-WEIGHED | 12-23 16:19 | — | `docs/native/evidence/switch-cases.md` on `claude/switch-cases` from `claude/native-first-version`; `docs/native/design.md` §First version updated; draft PR | 12-26 12:00 |
| SWITCH-CASES-WEIGHED-REVIEW | 12-23 16:19 | SWITCH-CASES-WEIGHED done | blind, §Reviews; not merged | 12-27 12:00 |
| IPHONE-WAYS-COMPLETE | 12-23 16:19 | — | `docs/app/evidence/ways-into-an-app.md` on `claude/app-options`, PR 707 updated; an inventory table | 12-26 12:00 |
| IPHONE-WAYS-COMPLETE-REVIEW | 12-23 16:19 | IPHONE-WAYS-COMPLETE done | blind, §Reviews; not merged | 12-27 12:00 |
| APP-TRIAL-NAMED-BUFFER (appended by IPHONE-WAYS-COMPLETE, 12-23) | 12-23 17:00 | IPHONE-WAYS-COMPLETE-REVIEW done | `claude/app-trial-named-buffer` from `claude/app-trial-no-socket`: the shell's carrier on iOS 27's named buffers, its CI job, a page, rows; draft PR | 12-29 12:00 |
| APP-TRIAL-NAMED-BUFFER-REVIEW (appended by IPHONE-WAYS-COMPLETE, 12-23) | 12-23 17:00 | APP-TRIAL-NAMED-BUFFER done | blind, §Reviews; not merged | 12-29 20:00 |
| APP-TRIAL-PAINT-UNDER-PAGE (appended by IPHONE-WAYS-COMPLETE, 12-23) | 12-23 17:00 | IPHONE-WAYS-COMPLETE-REVIEW done | `claude/app-trial-paint-under-page` from `claude/app-trial-no-socket`: the page's controls over the native painter on an iOS simulator, its CI job, a page, rows; draft PR | 12-29 12:00 |
| APP-TRIAL-PAINT-UNDER-PAGE-REVIEW (appended by IPHONE-WAYS-COMPLETE, 12-23) | 12-23 17:00 | APP-TRIAL-PAINT-UNDER-PAGE done | blind, §Reviews; not merged | 12-29 20:00 |
| APP-TRIAL-PAINT-UNDER-PAGE-FIX (appended by APP-TRIAL-PAINT-UNDER-PAGE-REVIEW, 12-23 21:00: B1, M1–M4) | 12-23 21:00 | — | `claude/app-trial-paint-under-page`: the lab lock on the root's versions, the verdict's checks, the read-backs kept, a counted rerun, the page corrected in place; PR 776 updated | 12-28 20:00 |
| APP-TRIAL-PAINT-UNDER-PAGE-FIX-REVIEW (appended by APP-TRIAL-PAINT-UNDER-PAGE-REVIEW, 12-23) | 12-23 21:00 | APP-TRIAL-PAINT-UNDER-PAGE-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| IPHONE-WAYS-COMPLETE-FIX (appended by IPHONE-WAYS-COMPLETE-REVIEW, 12-23) | 12-23 16:50 | IPHONE-WAYS-COMPLETE-REVIEW done | `docs/app/evidence/ways-into-an-app.md` §9 on `claude/app-options`, PR 707 updated | 12-27 20:00 |
| IPHONE-WAYS-COMPLETE-FIX-REVIEW (appended by IPHONE-WAYS-COMPLETE-REVIEW, 12-23) | 12-23 16:50 | IPHONE-WAYS-COMPLETE-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| ONE-DOWNLOADER-DESIGN | 12-23 16:19 | EXACT-ONE-DOWNLOADER-THEORY-REVIEW done | `docs/client/evidence/one-downloader-design.md` on `claude/one-downloader-design` from `claude/one-connection-trial`; draft PR | 12-27 12:00 |
| ONE-DOWNLOADER-DESIGN-REVIEW | 12-23 16:19 | ONE-DOWNLOADER-DESIGN done | blind, §Reviews; not merged | 12-28 12:00 |
| ONE-DOWNLOADER-DESIGN-FIX (appended by ONE-DOWNLOADER-DESIGN-REVIEW, 12-23) | 12-23 16:45 | ONE-DOWNLOADER-DESIGN-REVIEW done | the page on `claude/one-downloader-design`; PR 761 updated | 12-27 20:00 |
| ONE-DOWNLOADER-DESIGN-FIX-REVIEW | 12-23 16:45 | ONE-DOWNLOADER-DESIGN-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| IDEAL-PROTOCOL | 12-23 16:19 | — | `docs/design/protocol.md` on `claude/ideal-protocol` from `claude/release-v0`; draft PR | 12-26 12:00 |
| IDEAL-PROTOCOL-REVIEW | 12-23 16:19 | IDEAL-PROTOCOL done | blind, §Reviews; not merged | 12-27 12:00 |
| IDEAL-PROTOCOL-FIX (appended by IDEAL-PROTOCOL-REVIEW, 12-23) | 12-23 17:15 | IDEAL-PROTOCOL-REVIEW done | the page on `claude/ideal-protocol`; PR 763 updated | 12-27 12:00 |
| IDEAL-PROTOCOL-FIX-REVIEW | 12-23 17:15 | IDEAL-PROTOCOL-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| IDEAL-PROTOCOL-FIX-2 (appended by IDEAL-PROTOCOL-FIX-REVIEW, 12-23) | 12-23 17:50 | IDEAL-PROTOCOL-FIX-REVIEW done | the page on `claude/ideal-protocol`; PR 763 updated | 12-28 12:00 |
| IDEAL-PROTOCOL-FIX-2-REVIEW (appended by IDEAL-PROTOCOL-FIX-REVIEW, 12-23) | 12-23 17:50 | IDEAL-PROTOCOL-FIX-2 done | blind, §Reviews; not merged | 12-29 12:00 |
| RELEASE-GATHERED (**held**: replaced by RELEASE-LAB-HOST) | 12-23 02:40 | FLAKY-CHECKS-FIX-REVIEW done | `claude/release-v0` fast-forwarded to `19b9465fa`; the lab host deployed there and checked from outside; its status file | 12-23 20:00 |
| RELEASE-GATHERED-REVIEW (**held**: replaced by RELEASE-LAB-HOST) | 12-23 02:40 | RELEASE-GATHERED done | blind, §Reviews; the merge commit read against its parents | 12-24 12:00 |
| LAB-TOOLS-GATHER | 12-22 00:00 | — | `claude/lab-tools` from `claude/release-v0`; its status file; draft PR | 12-24 12:00 |
| LAB-TOOLS-GATHER-REVIEW | 12-22 00:00 | LAB-TOOLS-GATHER done | blind, §Reviews; not merged | 12-25 12:00 |
| SWITCH-DRIVER-FROM-READY | 12-22 00:00 | LAB-TOOLS-GATHER done | `claude/switch-driver-from-ready`; draft PR | 12-24 20:00 |
| SWITCH-DRIVER-FROM-READY-REVIEW | 12-22 00:00 | SWITCH-DRIVER-FROM-READY done | blind, §Reviews; not merged | 12-25 20:00 |
| SWITCH-DRIVER-FROM-READY-FIX | 12-22 02:00 | SWITCH-DRIVER-FROM-READY-REVIEW done | `claude/switch-driver-from-ready`, PR 614 updated | 12-25 12:00 |
| SWITCH-DRIVER-FROM-READY-FIX-REVIEW | 12-22 02:00 | SWITCH-DRIVER-FROM-READY-FIX done | blind, §Reviews; not merged | 12-26 12:00 |
| SWITCH-ARMS-ADVOCATES | 12-22 00:00 | — | `docs/queue/SWITCH-ARMS-ADVOCATES/page.md`; a branch only if a fix is needed | 12-24 12:00 |
| SWITCH-ARMS-FIXES-REVIEW | 12-22 00:15 | SWITCH-ARMS-ADVOCATES done | blind, §Reviews; ready to merge into `claude/lab-tools` or its fix rows | 12-25 12:00 |
| NATIVE-SWITCH-PHONE-HARNESS | 12-22 00:00 | LAB-TOOLS-GATHER done | `claude/native-switch-harness`; draft PR | 12-25 12:00 |
| NATIVE-SWITCH-PHONE-HARNESS-REVIEW | 12-22 00:00 | NATIVE-SWITCH-PHONE-HARNESS done | blind, §Reviews; not merged | 12-26 12:00 |
| NATIVE-SWITCH-PHONE-HARNESS-FIX | 12-22 01:45 | NATIVE-SWITCH-PHONE-HARNESS-REVIEW done | `claude/native-switch-harness`; PR 615 updated | 12-25 12:00 |
| NATIVE-SWITCH-PHONE-HARNESS-FIX-REVIEW | 12-22 01:45 | NATIVE-SWITCH-PHONE-HARNESS-FIX done | blind, §Reviews; not merged | 12-26 20:00 |
| EMULATOR-PILOT | 12-22 00:00 | — | `claude/emulator-pilot`; page, workflow, rows; draft PR | 12-24 12:00 |
| EMULATOR-PILOT-REVIEW | 12-22 00:00 | EMULATOR-PILOT done | blind, §Reviews; not merged | 12-25 12:00 |
| EMULATOR-PILOT-FIX | 12-22 02:00 | EMULATOR-PILOT-REVIEW done | `claude/emulator-pilot`; page corrected, one re-check run, rows; PR 617 | 12-25 12:00 |
| EMULATOR-PILOT-FIX-REVIEW | 12-22 02:00 | EMULATOR-PILOT-FIX done | blind, §Reviews; not merged | 12-26 12:00 |
| EMULATOR-SWITCH-ORDER | 12-22 00:00 | EMULATOR-PILOT-REVIEW done, EMULATOR-PILOT-FIX-REVIEW done | `claude/emulator-switch-order`; page, rows; draft PR | 12-26 12:00 |
| EMULATOR-SWITCH-ORDER-REVIEW | 12-22 00:00 | EMULATOR-SWITCH-ORDER done | blind, §Reviews; not merged | 12-27 12:00 |
| NATIVE-SWITCH-EMULATED | 12-22 00:00 | — | `claude/native-switch-emulated`; rows, results; draft PR | 12-25 12:00 |
| NATIVE-SWITCH-EMULATED-REVIEW | 12-22 00:00 | NATIVE-SWITCH-EMULATED done | blind, §Reviews; not merged | 12-26 12:00 |
| NATIVE-SWITCH-EMULATED-FIX | 12-22 03:20 | — | `claude/native-switch-emulated`, PR 613 updated | 12-26 12:00 |
| NATIVE-SWITCH-EMULATED-FIX-REVIEW | 12-22 03:20 | NATIVE-SWITCH-EMULATED-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| FILL-CUT-COST | 12-22 00:00 | — | `claude/fill-cut-cost`; page, rows; draft PR | 12-25 12:00 |
| FILL-CUT-COST-REVIEW | 12-22 00:00 | FILL-CUT-COST done | blind, §Reviews; not merged | 12-26 12:00 |
| PORT-CHANGE-IPV6 | 12-22 00:00 | — | `claude/port-change-ipv6` over `claude/server-port-change-window-review`; draft PR | 12-24 12:00 |
| PORT-CHANGE-IPV6-REVIEW | 12-22 00:00 | PORT-CHANGE-IPV6 done | blind, §Reviews; not merged | 12-25 12:00 |
| LOCAL-LINK-ANDROID-EMULATOR | 12-22 00:00 | EMULATOR-PILOT-REVIEW done | `claude/local-link-emulator`; rows; draft PR | 12-26 12:00 |
| LOCAL-LINK-ANDROID-EMULATOR-REVIEW | 12-22 00:00 | LOCAL-LINK-ANDROID-EMULATOR done | blind, §Reviews; not merged | 12-27 12:00 |
| LOCAL-LINK-ANDROID-EMULATOR-FIX | 12-22 05:00 | — | `claude/local-link-emulator`; PR 618 updated | 12-27 12:00 |
| LOCAL-LINK-ANDROID-EMULATOR-FIX-REVIEW | 12-22 05:00 | LOCAL-LINK-ANDROID-EMULATOR-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| LOCAL-LINK-IOS-SIMULATOR | 12-22 00:00 | — | `claude/local-link-ios`; the probe app, rows; draft PR | 12-26 12:00 |
| LOCAL-LINK-IOS-SIMULATOR-REVIEW | 12-22 00:00 | LOCAL-LINK-IOS-SIMULATOR done | blind, §Reviews; not merged | 12-27 12:00 |
| RELAY-HOP-COST | 12-22 00:00 | — | `claude/relay-hop-cost`; page, lab relay, rows; draft PR | 12-26 12:00 |
| RELAY-HOP-COST-REVIEW | 12-22 00:00 | RELAY-HOP-COST done | blind, §Reviews; not merged | 12-27 12:00 |
| RELAY-HOP-COST-FIX | 12-22 02:00 | RELAY-HOP-COST-REVIEW done | `claude/relay-hop-cost`; PR 611 updated | 12-26 20:00 |
| RELAY-HOP-COST-FIX-REVIEW | 12-22 02:00 | RELAY-HOP-COST-FIX done | blind, §Reviews; not merged | 12-27 20:00 |
| HTJ2K-TRANSPORTS-PROTOCOL | 12-22 00:00 | — | `claude/htj2k-transports`: the page only; draft PR | 12-24 12:00 |
| HTJ2K-TRANSPORTS-PROTOCOL-REVIEW | 12-22 00:00 | HTJ2K-TRANSPORTS-PROTOCOL done | blind, §Reviews, an advocate for each transport; not merged | 12-25 12:00 |
| HTJ2K-TRANSPORTS-PROTOCOL-FIX | 12-22 00:00 | HTJ2K-TRANSPORTS-PROTOCOL-REVIEW done | `claude/htj2k-transports`: the page amended, B1-B4 and m1-m8; PR 603 | 12-24 20:00 |
| HTJ2K-TRANSPORTS-PROTOCOL-FIX-REVIEW | 12-22 00:00 | HTJ2K-TRANSPORTS-PROTOCOL-FIX done | blind, §Reviews; not merged | 12-25 20:00 |
| HTJ2K-TRANSPORTS-RUN | 12-22 00:00 | HTJ2K-TRANSPORTS-PROTOCOL-FIX-REVIEW done | the same branch: harness, rows, results | 12-27 12:00 |
| HTJ2K-TRANSPORTS-RUN-REVIEW | 12-22 00:00 | HTJ2K-TRANSPORTS-RUN done | blind, §Reviews; not merged | 12-28 12:00 |
| HTJ2K-TRANSPORTS-RUN-FIX | 12-22 06:00 | HTJ2K-TRANSPORTS-RUN-REVIEW done | `claude/htj2k-transports`: §11, `design.md`, the line doc amended, B1 and m1-m7; PR 603 | 12-27 20:00 |
| HTJ2K-TRANSPORTS-RUN-FIX-REVIEW | 12-22 06:00 | HTJ2K-TRANSPORTS-RUN-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| SHORT-TRANSFER-GAP | 12-22 00:00 | — | `claude/short-transfer-gap`; page, rows; draft PR | 12-25 12:00 |
| SHORT-TRANSFER-GAP-REVIEW | 12-22 00:00 | SHORT-TRANSFER-GAP done | blind, §Reviews; not merged | 12-26 12:00 |
| SHORT-TRANSFER-GAP-FIX | 12-22 02:00 | SHORT-TRANSFER-GAP-REVIEW done | `claude/short-transfer-gap`; page, rows; PR 610 updated | 12-27 12:00 |
| SHORT-TRANSFER-GAP-FIX-REVIEW | 12-22 02:00 | SHORT-TRANSFER-GAP-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| SAFARI-SESSION | 12-22 00:00 | — | `claude/safari-session`; workflow, rows; draft PR | 12-25 12:00 |
| SAFARI-SESSION-REVIEW | 12-22 00:00 | SAFARI-SESSION done | blind, §Reviews; not merged | 12-26 12:00 |
| SAFARI-SESSION-FIX | 12-22 02:00 | — | `claude/safari-session`; page section, rows; PR 607 updated | 12-27 12:00 |
| SAFARI-SESSION-FIX-REVIEW | 12-22 02:00 | SAFARI-SESSION-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| ROOTLESS-PUBLISH-DROPS | 12-22 00:00 | — | `claude/rootless-publish`; rows, results; draft PR | 12-25 12:00 |
| ROOTLESS-PUBLISH-DROPS-REVIEW | 12-22 00:00 | ROOTLESS-PUBLISH-DROPS done | blind, §Reviews; not merged | 12-26 12:00 |
| PHONE-DECODE-MEMORY-PROTOCOL | 12-22 00:00 | — | `claude/phone-decode-memory`: the page, and its driver if none exists; draft PR | 12-25 12:00 |
| PHONE-DECODE-MEMORY-PROTOCOL-REVIEW | 12-22 00:00 | PHONE-DECODE-MEMORY-PROTOCOL done | blind, §Reviews; not merged | 12-26 12:00 |
| PHONE-DECODE-MEMORY-PROTOCOL-FIX | 12-22 00:00 | PHONE-DECODE-MEMORY-PROTOCOL-REVIEW done | `claude/phone-decode-memory`, PR 606 | 12-25 12:00 |
| PHONE-DECODE-MEMORY-PROTOCOL-FIX-REVIEW | 12-22 00:00 | PHONE-DECODE-MEMORY-PROTOCOL-FIX done | blind, §Reviews; not merged | 12-26 12:00 |
| PHONE-SITTING-PLAN | 12-22 00:00 | SWITCH-DRIVER-FROM-READY-FIX-REVIEW done, SWITCH-ARMS-ADVOCATES done, NATIVE-SWITCH-PHONE-HARNESS-FIX-REVIEW done, PHONE-DECODE-MEMORY-PROTOCOL-REVIEW done | `docs/queue/PHONE-SITTING-PLAN/page.md`; the builds as CI artifacts from `claude/phone-sitting-builds` | 12-28 12:00 |
| PHONE-SITTING-PLAN-REVIEW | 12-22 00:00 | PHONE-SITTING-PLAN done | blind, §Reviews | 12-29 12:00 |
| PHONE-SITTING-PLAN-FIX | 12-22 03:45 | PHONE-SITTING-PLAN-REVIEW done | `docs/queue/PHONE-SITTING-PLAN/page.md` corrected in place | 12-27 12:00 |
| PHONE-SITTING-PLAN-FIX-REVIEW | 12-22 03:45 | PHONE-SITTING-PLAN-FIX done | blind, §Reviews | 12-28 12:00 |
| PHONE-SITTING-PLAN-FIX-2 | 12-22 03:55 | PHONE-SITTING-PLAN-FIX-REVIEW done | `docs/queue/PHONE-SITTING-PLAN/page.md` corrected in place | 12-27 12:00 |
| PHONE-SITTING-PLAN-FIX-2-REVIEW | 12-22 03:55 | PHONE-SITTING-PLAN-FIX-2 done | blind, §Reviews | 12-28 12:00 |
| TELEMETRY-INTO-PRODUCT | 12-22 00:00 | MIGRATION-DOCS-INTO-RELEASE-FIX-REVIEW done | `claude/telemetry-into-product`; draft PR | 12-24 12:00 |
| TELEMETRY-INTO-PRODUCT-REVIEW | 12-22 00:00 | TELEMETRY-INTO-PRODUCT done | blind, §Reviews; not merged | 12-25 12:00 |
| PRODUCT-LAB-BOUNDARY-FIX | 12-22 00:00 | — | `claude/product-lab-boundary` | 12-23 12:00 |
| PRODUCT-LAB-BOUNDARY-FIX-REVIEW | 12-22 00:00 | PRODUCT-LAB-BOUNDARY-FIX done | blind, §Reviews; not merged | 12-24 12:00 |
| COMPLEXITY-SERVER | 12-22 00:00 | — | `docs/queue/COMPLEXITY-SERVER/page.md` | 12-24 12:00 |
| COMPLEXITY-CLIENT | 12-22 00:00 | — | `docs/queue/COMPLEXITY-CLIENT/page.md` | 12-24 12:00 |
| COMPLEXITY-DECODE | 12-22 00:00 | — | `docs/queue/COMPLEXITY-DECODE/page.md` | 12-24 12:00 |
| COMPLEXITY-INGEST | 12-22 00:00 | — | `docs/queue/COMPLEXITY-INGEST/page.md` | 12-24 12:00 |
| COMPLEXITY-BUILD | 12-22 00:00 | — | `docs/queue/COMPLEXITY-BUILD/page.md` | 12-24 12:00 |
| COMPLEXITY-DEFENCE | 12-22 00:00 | COMPLEXITY-SERVER done, COMPLEXITY-CLIENT done, COMPLEXITY-DECODE done, COMPLEXITY-INGEST done, COMPLEXITY-BUILD done | `docs/queue/COMPLEXITY-DEFENCE/page.md` | 12-25 12:00 |
| COMPLEXITY-SUMMARY | 12-22 00:00 | COMPLEXITY-DEFENCE done | `docs/queue/COMPLEXITY-SUMMARY/page.md` | 12-26 12:00 |
| TEST-GAPS | 12-22 00:00 | — | `docs/queue/TEST-GAPS/page.md`; tests on `claude/test-gaps`, draft PR | 12-25 12:00 |
| TEST-GAPS-REVIEW | 12-22 00:00 | TEST-GAPS done | blind, §Reviews; not merged | 12-26 12:00 |
| DEFECT-HUNT | 12-22 00:00 | — | `docs/queue/DEFECT-HUNT/page.md`; a failing test per defect on `claude/defect-hunt` | 12-25 12:00 |
| DEFECT-HUNT-REVIEW | 12-22 00:00 | DEFECT-HUNT done | blind, §Reviews; not merged | 12-26 12:00 |
| INGEST-DEFECTS-FIX | 12-22 03:00 | DEFECT-HUNT-REVIEW done | `claude/ingest-defects-fix` from `claude/release-v0`; draft PR into it | 12-27 12:00 |
| INGEST-DEFECTS-FIX-REVIEW | 12-22 03:00 | INGEST-DEFECTS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| CLIENT-DEFECTS-FIX | 12-22 03:00 | DEFECT-HUNT-REVIEW done | `claude/client-defects-fix` from `claude/release-v0`; draft PR into it | 12-27 12:00 |
| CLIENT-DEFECTS-FIX-REVIEW | 12-22 03:00 | CLIENT-DEFECTS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| CLIENT-DEFECTS-FIX-2 | 12-22 03:00 | — | `claude/client-defects-fix`; PR 621 updated | 12-27 12:00 |
| CLIENT-DEFECTS-FIX-2-REVIEW | 12-22 03:00 | CLIENT-DEFECTS-FIX-2 done | blind, §Reviews; not merged | 12-28 12:00 |
| JUMP-WAIT (from here: added 12-22 12:59) | 12-22 13:00 | — | `claude/jump-wait`; page, rows, the smallest fix behind its test; draft PR | 12-24 12:00 |
| JUMP-WAIT-REVIEW | 12-22 13:00 | JUMP-WAIT done | blind, §Reviews; not merged | 12-25 12:00 |
| JUMP-WAIT-FIX (added 12-22 16:26 by JUMP-WAIT-REVIEW) | 12-22 16:26 | — | `claude/jump-wait`; page amended, scroll rerun, rows; PR 632 updated | 12-25 20:00 |
| JUMP-WAIT-FIX-REVIEW | 12-22 16:26 | JUMP-WAIT-FIX done | blind, §Reviews; not merged | 12-26 20:00 |
| JUMP-WAIT-SCROLL-COST (added 12-22 17:35 by JUMP-WAIT-FIX-REVIEW) | 12-22 17:35 | — | `claude/jump-wait-scroll-cost` from `claude/jump-wait` `d5f18195a`; page section, rows, the owner's words; draft PR | 12-27 12:00 |
| JUMP-WAIT-SCROLL-COST-REVIEW | 12-22 17:35 | JUMP-WAIT-SCROLL-COST done | blind, §Reviews; not merged | 12-28 12:00 |
| JUMP-WAIT-SCROLL-COST-FIX (added 12-22 18:20 by JUMP-WAIT-SCROLL-COST-REVIEW) | 12-22 18:20 | — | `claude/jump-wait-scroll-cost`; §7 and the owner's words corrected; PR 654 updated | 12-27 12:00 |
| JUMP-WAIT-SCROLL-COST-FIX-REVIEW | 12-22 18:20 | JUMP-WAIT-SCROLL-COST-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| KEEP-AHEAD-DEPTH | 12-22 13:00 | JUMP-WAIT-REVIEW done | `claude/keep-ahead-depth`; page, rows, proposal; draft PR | 12-26 12:00 |
| KEEP-AHEAD-DEPTH-REVIEW | 12-22 13:00 | KEEP-AHEAD-DEPTH done | blind, §Reviews, an advocate for each K; not merged | 12-27 12:00 |
| JUMP-SLOW-MODE (added 12-22 18:40 by KEEP-AHEAD-DEPTH) | 12-22 18:40 | — | `claude/jump-slow-mode` from `claude/release-v0`; page, rows, the smallest fix behind its test; draft PR | 12-27 20:00 |
| JUMP-SLOW-MODE-REVIEW | 12-22 18:40 | JUMP-SLOW-MODE done | blind, §Reviews; not merged | 12-28 20:00 |
| STOP-KEEP-REACH (added 12-22 18:40 by KEEP-AHEAD-DEPTH) | 12-22 18:40 | — | `claude/stop-keep-reach` from `claude/jump-wait-scroll-cost` `c795c2248`; the stop's spare set, its test, rows on the viewer; draft PR into `claude/jump-wait` | 12-27 20:00 |
| STOP-KEEP-REACH-REVIEW | 12-22 18:40 | STOP-KEEP-REACH done | blind, §Reviews; not merged | 12-28 20:00 |
| STOP-KEEP-REACH-FIX (appended by STOP-KEEP-REACH-REVIEW, 12-22 20:45: B1) | 12-22 20:45 | — | `claude/stop-keep-reach`; §8's DROP enacted, the page and line corrected; PR 664 updated | 12-27 20:00 |
| STOP-KEEP-REACH-FIX-REVIEW | 12-22 20:45 | STOP-KEEP-REACH-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| KEEP-AHEAD-DEPTH-FIX (appended by KEEP-AHEAD-DEPTH-REVIEW, 12-22: B1; m1-m3, n1) | 12-22 18:45 | KEEP-AHEAD-DEPTH-REVIEW done | `claude/keep-ahead-depth`, pulled first; page corrected, the one-way K arm run once, rows; PR 656 updated | 12-27 20:00 |
| KEEP-AHEAD-DEPTH-FIX-REVIEW (appended by KEEP-AHEAD-DEPTH-REVIEW, 12-22) | 12-22 18:45 | KEEP-AHEAD-DEPTH-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| KEEP-AHEAD-ONE-WAY-RERUN (appended by KEEP-AHEAD-DEPTH-FIX, 12-22) | 12-22 19:50 | JUMP-SLOW-MODE-REVIEW done | `claude/keep-ahead-depth`, pulled first; §9 re-run once on the slow mode's fix, rows; PR 656 updated | 12-29 20:00 |
| KEEP-AHEAD-ONE-WAY-RERUN-REVIEW (appended by KEEP-AHEAD-DEPTH-FIX, 12-22) | 12-22 19:50 | KEEP-AHEAD-ONE-WAY-RERUN done | blind, §Reviews; not merged | 12-29 23:00 |
| RETURN-SEEN-WAIT (appended by KEEP-AHEAD-DEPTH-REVIEW, 12-22: B2) | 12-22 18:45 | — | `claude/return-seen-wait` from `claude/release-v0`; page, rows, the smallest fix behind its test; draft PR | 12-27 20:00 |
| RETURN-SEEN-WAIT-REVIEW (appended by KEEP-AHEAD-DEPTH-REVIEW, 12-22) | 12-22 18:45 | RETURN-SEEN-WAIT done | blind, §Reviews; not merged | 12-28 20:00 |
| RETURN-SEEN-WAIT-FIX (appended by RETURN-SEEN-WAIT-REVIEW, 12-22: m1-m3, the deciding run) | 12-22 20:15 | RETURN-SEEN-WAIT-REVIEW done | `claude/return-seen-wait`; page corrected, the mode-count run pre-registered and run; PR 663 updated | 12-28 20:00 |
| RETURN-SEEN-WAIT-FIX-REVIEW (appended by RETURN-SEEN-WAIT-REVIEW, 12-22) | 12-22 20:15 | RETURN-SEEN-WAIT-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| RETURN-SEEN-WAIT-FIX-2 (appended by RETURN-SEEN-WAIT-FIX-REVIEW, 12-22: m4, the rank-test run) | 12-22 21:45 | RETURN-SEEN-WAIT-FIX-REVIEW done | `claude/return-seen-wait`; m4 corrected, RETURN's rank-test run pre-registered and run; F kept or reverted; PR 663 updated | 12-29 12:00 |
| RETURN-SEEN-WAIT-FIX-2-REVIEW (appended by RETURN-SEEN-WAIT-FIX-REVIEW, 12-22) | 12-22 21:45 | RETURN-SEEN-WAIT-FIX-2 done | blind, §Reviews; not merged | 12-29 20:00 |
| GATHER-PRODUCT | 12-22 13:00 | — | `claude/release-gather-product` from `claude/release-v0`; draft PR | 12-23 20:00 |
| GATHER-PRODUCT-REVIEW | 12-22 13:00 | GATHER-PRODUCT done | blind, §Reviews; not merged | 12-24 12:00 |
| GATHER-STUDIES | 12-22 13:00 | GATHER-PRODUCT done | `claude/release-gather-studies` over `claude/release-gather-product`; draft PR | 12-24 12:00 |
| GATHER-STUDIES-REVIEW | 12-22 13:00 | GATHER-STUDIES done | blind, §Reviews; not merged | 12-24 20:00 |
| PHONE-SHORT-SITTING | 12-22 13:00 | GATHER-STUDIES done | `docs/queue/PHONE-SHORT-SITTING/page.md`; tools on `claude/phone-short-sitting`; draft PR | 12-25 12:00 |
| PHONE-SHORT-SITTING-REVIEW | 12-22 13:00 | PHONE-SHORT-SITTING done | blind, §Reviews; not merged | 12-26 12:00 |
| EMULATOR-DATA-OFF | 12-22 13:00 | — | `claude/emulator-data-off` over `claude/emulator-pilot`; rows; draft PR | 12-24 12:00 |
| EMULATOR-DATA-OFF-REVIEW | 12-22 13:00 | EMULATOR-DATA-OFF done | blind, §Reviews; not merged | 12-25 12:00 |
| EMULATOR-DATA-OFF-FIX | 12-22 15:00 | EMULATOR-DATA-OFF-REVIEW done | `claude/emulator-data-off`; the two pages corrected in place, no run; PR 626 updated | 12-25 12:00 |
| EMULATOR-DATA-OFF-FIX-REVIEW | 12-22 15:00 | EMULATOR-DATA-OFF-FIX done | blind, §Reviews; not merged | 12-26 12:00 |
| WEBSOCKET-FALLBACK-DESIGN | 12-22 13:00 | — | `claude/websocket-fallback`: a design page, nothing built; draft PR | 12-24 12:00 |
| WEBSOCKET-FALLBACK-DESIGN-REVIEW | 12-22 13:00 | WEBSOCKET-FALLBACK-DESIGN done | blind, an advocate for each option; not merged | 12-25 12:00 |
| SENT-BYTES (from here: added 12-22 14:26) | 12-22 14:20 | — | `claude/sent-bytes`; page, the metric in the telemetry build and the rig, rows; draft PR | 12-25 12:00 |
| SENT-BYTES-REVIEW | 12-22 14:20 | SENT-BYTES done | blind, §Reviews; not merged | 12-26 12:00 |
| FAST-LINK-DESIGN | 12-22 14:20 | — | `claude/fast-link-design`: a design page and its tools, nothing on a host; draft PR | 12-24 20:00 |
| FAST-LINK-DESIGN-REVIEW | 12-22 14:20 | FAST-LINK-DESIGN done | blind, §Reviews; not merged | 12-25 20:00 |
| FAST-LINK-DESIGN-FIX | 12-22 14:45 | FAST-LINK-DESIGN-REVIEW done | `claude/fast-link-design`; the page and `floors.py` corrected in place; PR 625 updated | 12-26 20:00 |
| FAST-LINK-DESIGN-FIX-REVIEW | 12-22 14:45 | FAST-LINK-DESIGN-FIX done | blind, §Reviews; not merged | 12-27 20:00 |
| HTTP3-SWITCH-EMULATED | 12-22 14:20 | EMULATOR-DATA-OFF done | `claude/http3-switch-emulated` over `claude/emulator-data-off`; rows; draft PR | 12-25 12:00 |
| HTTP3-SWITCH-EMULATED-REVIEW | 12-22 14:20 | HTTP3-SWITCH-EMULATED done | blind, §Reviews; not merged | 12-26 12:00 |
| HTTP3-SWITCH-EMULATED-FIX | 12-22 15:56 | HTTP3-SWITCH-EMULATED-REVIEW done | `claude/http3-switch-emulated`; a dated section, rows; PR 628 updated | 12-26 12:00 |
| HTTP3-SWITCH-EMULATED-FIX-REVIEW | 12-22 15:56 | HTTP3-SWITCH-EMULATED-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| NATIVE-HARNESS-CLOSE-FIX | 12-22 14:20 | — | on `claude/native-switch-harness` (PR 615), a test that fails first | 12-23 20:00 |
| NATIVE-HARNESS-CLOSE-FIX-REVIEW | 12-22 14:20 | NATIVE-HARNESS-CLOSE-FIX done | blind, §Reviews; not merged | 12-24 12:00 |
| STAND-IN-AUDIT | 12-22 14:20 | — | `docs/queue/STAND-IN-AUDIT/page.md` | 12-24 12:00 |
| STAND-IN-AUDIT-REVIEW | 12-22 14:20 | STAND-IN-AUDIT done | blind, §Reviews | 12-25 12:00 |
| FINDINGS-WITHOUT-ACTION (from here: added 12-22 15:30) | 12-22 15:20 | — | `docs/queue/FINDINGS-WITHOUT-ACTION/page.md`; fix rows appended here | 12-24 12:00 |
| FINDINGS-WITHOUT-ACTION-REVIEW | 12-22 15:20 | FINDINGS-WITHOUT-ACTION done | blind, §Reviews; not merged | 12-25 12:00 |
| WASTE-TRANSPORT | 12-22 15:20 | — | `docs/queue/WASTE-TRANSPORT/page.md`, §The waste brief; counts on `claude/waste-transport` | 12-25 12:00 |
| WASTE-TRANSPORT-REVIEW | 12-22 15:20 | WASTE-TRANSPORT done | blind, §Reviews; not merged | 12-26 12:00 |
| WASTE-TRANSPORT-FIX | 12-22 16:15 | — | on `claude/waste-transport` (PR 631): the page, `design.md` and the line doc corrected in place | 12-24 20:00 |
| WASTE-TRANSPORT-FIX-REVIEW | 12-22 16:15 | WASTE-TRANSPORT-FIX done | blind, §Reviews; not merged | 12-25 12:00 |
| WASTE-TRANSPORT-UNITS | 12-22 16:30 | — | on `claude/waste-transport` (PR 631): the memory's unit, the loopback ratio, the plain words, one rounding, corrected in place | 12-25 12:00 |
| WASTE-TRANSPORT-UNITS-REVIEW | 12-22 16:30 | WASTE-TRANSPORT-UNITS done | blind, §Reviews; not merged | 12-26 12:00 |
| WASTE-TRANSPORT-ROUNDING | 12-22 17:30 | — | on `claude/waste-transport` (PR 631): two roundings corrected in place | 12-26 12:00 |
| WASTE-TRANSPORT-ROUNDING-REVIEW | 12-22 17:30 | WASTE-TRANSPORT-ROUNDING done | blind, §Reviews; not merged | 12-27 12:00 |
| WASTE-TRANSPORT-LINE-DOC-TRIM | 12-22 18:15 | WASTE-TRANSPORT-ROUNDING-REVIEW done | `claude/waste-transport`, PR 631 updated | 12-27 12:00 |
| WASTE-TRANSPORT-LINE-DOC-TRIM-REVIEW | 12-22 18:15 | WASTE-TRANSPORT-LINE-DOC-TRIM done | blind, §Reviews; not merged | 12-28 12:00 |
| WINDOW-FOLLOWS-CWND-FIX | 12-22 16:30 | — | `docs/transport/evidence/send-window-held.md`, §WINDOW-FOLLOWS-CWND-FIX; `claude/window-follows-cwnd`, draft PR into `claude/release-v0` | 12-27 12:00 |
| WINDOW-FOLLOWS-CWND-FIX-REVIEW | 12-22 17:00 | WINDOW-FOLLOWS-CWND-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| WINDOW-HELD-CAUSE | 12-22 18:00 | — | `docs/transport/evidence/send-window-held.md`, a dated section; `claude/window-held-cause` from `claude/window-follows-cwnd`, draft PR into `claude/release-v0` | 12-28 12:00 |
| WINDOW-HELD-CAUSE-REVIEW | 12-22 18:30 | WINDOW-HELD-CAUSE done | blind, §Reviews; not merged | 12-29 12:00 |
| WASTE-DISK | 12-22 15:20 | — | `docs/queue/WASTE-DISK/page.md`, §The waste brief; counts on `claude/waste-disk` | 12-25 12:00 |
| WASTE-DISK-REVIEW | 12-22 15:20 | WASTE-DISK done | blind, §Reviews; not merged | 12-26 12:00 |
| GOODBYE-ENDS-FILL | 12-22 15:50 | — | `claude/goodbye-ends-fill` from `claude/release-v0`, draft PR into it; its status file; not merged | 12-25 12:00 |
| GOODBYE-ENDS-FILL-REVIEW | 12-22 15:50 | GOODBYE-ENDS-FILL done | blind, §Reviews; not merged | 12-26 12:00 |
| WASTE-CLIENT | 12-22 15:20 | — | `docs/queue/WASTE-CLIENT/page.md`, §The waste brief; counts on `claude/waste-client` | 12-25 12:00 |
| WASTE-CLIENT-REVIEW | 12-22 15:20 | WASTE-CLIENT done | blind, §Reviews; not merged | 12-26 12:00 |
| WASTE-DECODE | 12-22 15:20 | — | `docs/queue/WASTE-DECODE/page.md`, §The waste brief; counts on `claude/waste-decode` | 12-25 12:00 |
| WASTE-DECODE-REVIEW | 12-22 15:20 | WASTE-DECODE done | blind, §Reviews; not merged | 12-26 12:00 |
| PAINT-REUSE-FIX | 12-22 16:30 | WASTE-DECODE-REVIEW done | `claude/paint-reuse` from `claude/release-v0`: the change, its tests, an interleaved run's rows; draft PR into `claude/release-v0`, not merged | 12-27 12:00 |
| PAINT-REUSE-FIX-REVIEW | 12-22 16:30 | PAINT-REUSE-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| IDLE-DECODERS-FIX | 12-22 16:30 | WASTE-DECODE-REVIEW done | `claude/idle-decoders` from `claude/release-v0`: a setting, default unchanged, its tests, the page and rows of its interleaved run; draft PR into `claude/release-v0`, not merged | 12-27 12:00 |
| IDLE-DECODERS-FIX-REVIEW | 12-22 16:30 | IDLE-DECODERS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| EXACT-DECODER-ON-ASK (appended by IDLE-DECODERS-FIX, 12-22 17:50) | 12-22 17:50 | IDLE-DECODERS-FIX-REVIEW done | on `claude/idle-decoders`: the exact downloader's lab options reachable, the page's option (1) pre-registered and run; rows; no PR of its own | 12-28 12:00 |
| EXACT-DECODER-ON-ASK-REVIEW | 12-22 17:50 | EXACT-DECODER-ON-ASK done | blind, §Reviews; not merged | 12-29 12:00 |
| IDLE-DECODERS-FIX-2 (appended by IDLE-DECODERS-FIX-REVIEW, 12-22 18:20) | 12-22 18:20 | — | `claude/idle-decoders`; PR 646 updated | 12-27 12:00 |
| IDLE-DECODERS-FIX-2-REVIEW | 12-22 18:20 | IDLE-DECODERS-FIX-2 done | blind, §Reviews; not merged | 12-28 12:00 |
| EXACT-DECODER-ON-ASK-FIX (appended by EXACT-DECODER-ON-ASK-REVIEW, 12-22 18:35) | 12-22 18:35 | IDLE-DECODERS-FIX-2 done | `claude/idle-decoders`; PR 646 updated | 12-28 12:00 |
| EXACT-DECODER-ON-ASK-FIX-REVIEW | 12-22 18:35 | EXACT-DECODER-ON-ASK-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| WASTE-OPEN | 12-22 15:20 | — | `docs/queue/WASTE-OPEN/page.md`, §The waste brief; counts on `claude/waste-open` | 12-25 12:00 |
| WASTE-OPEN-REVIEW | 12-22 15:20 | WASTE-OPEN done | blind, §Reviews; not merged | 12-26 12:00 |
| SENT-BYTES-FIX | 12-22 15:20 | SENT-BYTES-PAGE-FIX-REVIEW done | `claude/sent-bytes-fix`; the change behind its test; draft PR | 12-26 12:00 |
| SENT-BYTES-FIX-REVIEW | 12-22 15:20 | SENT-BYTES-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| FILL-WRITTEN-ONCE (appended by SENT-BYTES-FIX, 12-22) | 12-22 19:30 | SENT-BYTES-FIX done | `claude/fill-written-once` from `claude/sent-bytes-fix`: the proposal, then the change behind its tests, an interleaved run's rows; draft PR, not merged | 12-28 12:00 |
| FILL-WRITTEN-ONCE-REVIEW | 12-22 19:30 | FILL-WRITTEN-ONCE done | blind, §Reviews; not merged | 12-29 12:00 |
| FILL-WRITTEN-ONCE-FIX (appended by FILL-WRITTEN-ONCE-REVIEW, 12-22 21:45: B1, M1) | 12-22 21:45 | — | `claude/fill-written-once`, PR 667 updated | 12-28 12:00 |
| FILL-WRITTEN-ONCE-FIX-REVIEW | 12-22 21:45 | FILL-WRITTEN-ONCE-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| SENT-BYTES-FIX-TEST (appended by SENT-BYTES-FIX-REVIEW, 12-22) | 12-22 19:15 | — | `claude/sent-bytes-fix`: the test only, and m3–m5's wording; PR 658 updated | 12-26 12:00 |
| SENT-BYTES-FIX-TEST-REVIEW | 12-22 19:15 | SENT-BYTES-FIX-TEST done | blind, §Reviews; not merged | 12-27 12:00 |
| SENT-BYTES-PAGE-FIX (added 12-22 17:08 by SENT-BYTES-REVIEW) | 12-22 17:05 | — | `claude/sent-bytes`, the page and `design.md` only; PR 633 updated | 12-24 12:00 |
| SENT-BYTES-PAGE-FIX-REVIEW | 12-22 17:05 | SENT-BYTES-PAGE-FIX done | blind, §Reviews; not merged | 12-24 20:00 |
| PHONE-CONTROLLER-CELL | 12-22 15:20 | SENT-BYTES-PAGE-FIX-REVIEW done, PHONE-SHORT-SITTING-REVIEW done | a cell on `docs/queue/PHONE-SHORT-SITTING/page.md`; tools on `claude/phone-controller-cell` | 12-26 12:00 |
| PHONE-CONTROLLER-CELL-REVIEW | 12-22 15:20 | PHONE-CONTROLLER-CELL done | blind, §Reviews; not merged | 12-27 12:00 |
| PHONE-CONTROLLER-CELL-FIX | 12-22 18:10 | PHONE-CONTROLLER-CELL-REVIEW done | `claude/phone-controller-cell`, PR 653 updated; §Sitting C re-pushed | 12-26 12:00 |
| PHONE-CONTROLLER-CELL-FIX-REVIEW | 12-22 18:10 | PHONE-CONTROLLER-CELL-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| NATIVE-PARTS-SURVEY | 12-22 15:20 | — | `claude/native-parts-survey`; a page; draft PR | 12-24 20:00 |
| NATIVE-PARTS-SURVEY-REVIEW | 12-22 15:20 | NATIVE-PARTS-SURVEY done | blind, §Reviews; not merged | 12-25 20:00 |
| NATIVE-PARTS-SURVEY-FIX | 12-22 16:10 | — | `claude/native-parts-survey`; page lines; PR 630 updated | 12-25 20:00 |
| NATIVE-PARTS-SURVEY-FIX-REVIEW | 12-22 16:10 | NATIVE-PARTS-SURVEY-FIX done | blind, §Reviews; not merged | 12-26 20:00 |
| LAB-OUT-OF-PRODUCT | 12-22 15:20 | — | `claude/lab-out-of-product`; draft PR | 12-24 20:00 |
| LAB-OUT-OF-PRODUCT-REVIEW | 12-22 15:20 | LAB-OUT-OF-PRODUCT done | blind, §Reviews; not merged | 12-25 20:00 |
| AV1-UNUSED-OUT | 12-22 15:20 | — | `claude/av1-unused-out`; draft PR | 12-24 12:00 |
| AV1-UNUSED-OUT-REVIEW | 12-22 15:20 | AV1-UNUSED-OUT done | blind, §Reviews; not merged | 12-25 12:00 |
| UNUSED-CODE-OUT | 12-22 15:20 | — | `claude/unused-code-out`; draft PR | 12-24 20:00 |
| UNUSED-CODE-OUT-REVIEW | 12-22 15:20 | UNUSED-CODE-OUT done | blind, §Reviews; not merged | 12-25 20:00 |
| MINOR-DEFECTS-FIX | 12-22 15:20 | — | `claude/minor-defects-fix`; tests that fail first; draft PR | 12-24 12:00 |
| MINOR-DEFECTS-FIX-REVIEW | 12-22 15:20 | MINOR-DEFECTS-FIX done | blind, §Reviews; not merged | 12-25 12:00 |
| STAND-IN-AUDIT-FIX | 12-22 14:45 | STAND-IN-AUDIT-REVIEW done | `docs/queue/STAND-IN-AUDIT/page.md` corrected in place | 12-25 12:00 |
| STAND-IN-AUDIT-FIX-REVIEW | 12-22 14:45 | STAND-IN-AUDIT-FIX done | blind, §Reviews | 12-26 12:00 |
| STALL-FROM-OLDEST-ASK (from here: appended by FINDINGS-WITHOUT-ACTION, 12-22 16:15) | 12-22 16:00 | FINDINGS-WITHOUT-ACTION-FIX-REVIEW done | `claude/stall-from-oldest-ask` from `claude/release-v0`; tests that fail first; draft PR | 12-26 12:00 |
| STALL-FROM-OLDEST-ASK-REVIEW | 12-22 16:00 | STALL-FROM-OLDEST-ASK done | blind, §Reviews; not merged | 12-27 12:00 |
| EXACT-PAUSES-FILL | 12-22 16:00 | FINDINGS-WITHOUT-ACTION-FIX-REVIEW done, EXACT-PAUSES-PREDICT-FIX-REVIEW done | `claude/exact-pauses-fill` from `claude/release-v0`; page pushed before its run; rows; draft PR | 12-26 12:00 |
| EXACT-PAUSES-FILL-REVIEW | 12-22 16:00 | EXACT-PAUSES-FILL done | blind, §Reviews; not merged | 12-27 12:00 |
| REPLACED-DECODER-GROUP | 12-22 16:00 | FINDINGS-WITHOUT-ACTION-FIX-REVIEW done | `claude/replaced-decoder-group` from `claude/release-v0`; a test that fails first; draft PR | 12-26 12:00 |
| REPLACED-DECODER-GROUP-REVIEW | 12-22 16:00 | REPLACED-DECODER-GROUP done | blind, §Reviews; not merged | 12-27 12:00 |
| REPLACED-DECODER-GROUP-FIX | 12-22 19:45 | REPLACED-DECODER-GROUP-REVIEW done | `claude/replaced-decoder-group`, PR 659 updated; a test that fails first | 12-27 12:00 |
| REPLACED-DECODER-GROUP-FIX-REVIEW | 12-22 19:45 | REPLACED-DECODER-GROUP-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| DAV1D-ON-NEED | 12-22 16:00 | FINDINGS-WITHOUT-ACTION-REVIEW done | `claude/dav1d-on-need` from `claude/release-v0`; page pushed before its run; rows; draft PR | 12-26 12:00 |
| DAV1D-ON-NEED-REVIEW | 12-22 16:00 | DAV1D-ON-NEED done | blind, §Reviews; not merged | 12-27 12:00 |
| DAV1D-ON-NEED-FIX | 12-22 19:00 | DAV1D-ON-NEED-REVIEW done | `claude/dav1d-on-need`, PR 649 updated | 12-27 12:00 |
| DAV1D-ON-NEED-FIX-REVIEW | 12-22 19:00 | DAV1D-ON-NEED-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| DAV1D-ON-NEED-FIX-2 (appended by DAV1D-ON-NEED-FIX-REVIEW, 12-22 19:50) | 12-22 19:50 | — | `claude/dav1d-on-need`, PR 649 updated | 12-27 12:00 |
| DAV1D-ON-NEED-FIX-2-REVIEW | 12-22 19:50 | DAV1D-ON-NEED-FIX-2 done | blind, §Reviews; not merged | 12-28 12:00 |
| DECODER-REPIN | 12-22 16:00 | FINDINGS-WITHOUT-ACTION-FIX-REVIEW done | `claude/decoder-repin` from `claude/release-v0`; page pushed before its run; rows; draft PR | 12-26 12:00 |
| DECODER-REPIN-REVIEW | 12-22 16:00 | DECODER-REPIN done | blind, §Reviews; not merged | 12-27 12:00 |
| DECODER-REPIN-FIX | 12-22 20:05 | — | `claude/decoder-repin`; the page corrected; PR 657 updated | 12-27 12:00 |
| DECODER-REPIN-FIX-REVIEW | 12-22 20:05 | DECODER-REPIN-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| LIST-CONNECT-WORKER | 12-22 16:00 | FINDINGS-WITHOUT-ACTION-REVIEW done | `claude/list-connect-worker` from `claude/release-v0`; a test that fails first; draft PR | 12-26 12:00 |
| LIST-CONNECT-WORKER-REVIEW | 12-22 16:00 | LIST-CONNECT-WORKER done | blind, §Reviews; not merged | 12-27 12:00 |
| EXACT-CONNECT-WORKER | 12-22 20:00 | LIST-CONNECT-WORKER-REVIEW done | `claude/exact-connect-worker` from `claude/list-connect-worker`; a test that fails first; draft PR | 12-27 12:00 |
| EXACT-CONNECT-WORKER-REVIEW | 12-22 20:00 | EXACT-CONNECT-WORKER done | blind, §Reviews; not merged | 12-28 12:00 |
| FINDINGS-WITHOUT-ACTION-FIX (appended by FINDINGS-WITHOUT-ACTION-REVIEW, 12-22 15:41: B1, B2; M1, M2; m1 to m4) | 12-22 15:40 | — | the four briefs and `docs/queue/FINDINGS-WITHOUT-ACTION/page.md` corrected in place; three doc lines on `claude/findings-docs-fix` from `claude/release-v0`, draft PR | 12-23 20:00 |
| FINDINGS-WITHOUT-ACTION-FIX-REVIEW | 12-22 15:40 | FINDINGS-WITHOUT-ACTION-FIX done | blind, §Reviews; not merged | 12-24 12:00 |
| MENDED-FRAME-TEST (appended by FINDINGS-WITHOUT-ACTION-FIX, 12-22 16:36) | 12-22 16:30 | — | `claude/mended-frame-test` from `claude/release-v0`; a test that fails first; draft PR | 12-26 12:00 |
| MENDED-FRAME-TEST-REVIEW | 12-22 16:30 | MENDED-FRAME-TEST done | blind, §Reviews; not merged | 12-27 12:00 |
| WANT-ORDER-ONCE (from here: appended by WASTE-CLIENT, 12-22 15:50) | 12-22 15:50 | WASTE-CLIENT-REVIEW done | `claude/want-order-once` from `claude/release-v0`; tests that fail first; an interleaved run; draft PR | 12-27 12:00 |
| WANT-ORDER-ONCE-REVIEW | 12-22 15:50 | WANT-ORDER-ONCE done | blind, §Reviews; not merged | 12-28 12:00 |
| KEPT-PASS-ON-NEED | 12-22 15:50 | WASTE-CLIENT-REVIEW done | `claude/kept-pass-on-need` from `claude/release-v0`; tests that fail first; an interleaved run; draft PR | 12-27 12:00 |
| KEPT-PASS-ON-NEED-REVIEW | 12-22 15:50 | KEPT-PASS-ON-NEED done | blind, §Reviews; not merged | 12-28 12:00 |
| KEEP-SET-BESIDE-ORDER | 12-22 17:40 | KEPT-PASS-ON-NEED-REVIEW done | `claude/keep-set-beside-order` from `claude/kept-pass-on-need` (its review's fixes in); tests that fail first; an interleaved run; draft PR into `claude/release-v0` | 12-28 12:00 |
| KEEP-SET-BESIDE-ORDER-REVIEW | 12-22 17:40 | KEEP-SET-BESIDE-ORDER done | blind, §Reviews; not merged | 12-29 12:00 |
| KEEP-SET-BESIDE-ORDER-FIX | 12-22 20:46 | KEEP-SET-BESIDE-ORDER-REVIEW done | `claude/keep-set-beside-order-fix` from `claude/keep-set-beside-order` (its review's fixes in); locate first, then tests that fail first; an interleaved run; draft PR into `claude/release-v0` | 12-29 12:00 |
| KEEP-SET-BESIDE-ORDER-FIX-REVIEW | 12-22 20:46 | KEEP-SET-BESIDE-ORDER-FIX done | blind, §Reviews; not merged | 12-29 18:00 |
| CACHE-WRITE-NO-COPY | 12-22 15:50 | WASTE-CLIENT-REVIEW done | `claude/cache-write-no-copy` from `claude/release-v0`; a test that fails first; an interleaved run; draft PR | 12-27 12:00 |
| CACHE-WRITE-NO-COPY-REVIEW | 12-22 15:50 | CACHE-WRITE-NO-COPY done | blind, §Reviews; not merged | 12-28 12:00 |
| CACHE-WRITE-NO-COPY-FIX (appended by CACHE-WRITE-NO-COPY-REVIEW, 12-22 20:45) | 12-22 20:45 | — | `claude/cache-write-no-copy`, PR 638 updated; pushed to `claude/release-cache-write-no-copy` too | 12-27 12:00 |
| CACHE-WRITE-NO-COPY-FIX-REVIEW | 12-22 20:45 | CACHE-WRITE-NO-COPY-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| WEBSOCKET-CLOSE-LAG (from here: appended by GOODBYE-ENDS-FILL, 12-22 16:05) | 12-22 16:05 | — | `claude/websocket-close-lag` from `claude/release-v0`; page pushed before its run; rows; the fix behind a test that fails first; draft PR | 12-27 12:00 |
| WEBSOCKET-CLOSE-LAG-REVIEW | 12-22 16:05 | WEBSOCKET-CLOSE-LAG done | blind, §Reviews; not merged | 12-28 12:00 |
| WEB-IMAGE-SLIM (from here: appended by WASTE-OPEN, 12-22 16:55) | 12-22 16:55 | WASTE-OPEN-REVIEW done | `claude/web-image-slim` from `claude/release-v0`; CI's image and gate runs; draft PR | 12-27 12:00 |
| WEB-IMAGE-SLIM-REVIEW | 12-22 16:55 | WEB-IMAGE-SLIM done | blind, §Reviews; not merged | 12-28 12:00 |
| OPENJPH-C-ABI | 12-22 16:55 | WASTE-OPEN-REVIEW done, DECODER-REPIN-REVIEW done | `claude/openjph-c-abi` from `claude/release-v0`; the decoders rebuilt by CI; an interleaved run; draft PR | 12-28 12:00 |
| OPENJPH-C-ABI-REVIEW | 12-22 16:55 | OPENJPH-C-ABI done | blind, §Reviews; not merged | 12-29 12:00 |
| OPENJPH-C-ABI-FIX | 12-22 22:10 | OPENJPH-C-ABI-REVIEW done | `claude/openjph-c-abi`'s page corrected in place; the line doc; PR 669 updated | 12-28 20:00 |
| OPENJPH-C-ABI-FIX-REVIEW | 12-22 22:10 | OPENJPH-C-ABI-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| FILL-STOPS-SHORT (from here: appended by WASTE-DECODE-REVIEW, 12-22 16:35) | 12-22 16:30 | — | `claude/fill-stops-short` from `claude/release-v0`: the harness's waits fixed, a page pushed before its rows, rows; if the fill stops short, the fix behind a test that fails first; draft PR into `claude/release-v0`, not merged | 12-27 12:00 |
| FILL-STOPS-SHORT-REVIEW | 12-22 16:30 | FILL-STOPS-SHORT done | blind, §Reviews; not merged | 12-28 12:00 |
| ISOLATION-NEED (appended by LAB-OUT-OF-PRODUCT, 12-22 19:45) | 12-22 19:45 | LAB-OUT-OF-PRODUCT-REVIEW done | `claude/isolation-need` from `claude/release-v0`; a page; a draft PR only if a change is proposed | 12-27 12:00 |
| ISOLATION-NEED-REVIEW | 12-22 19:45 | ISOLATION-NEED done | blind, §Reviews; not merged | 12-28 12:00 |
| WEBSOCKET-FALLBACK (from here: added by the owner's word) | 12-22 17:20 | WEBSOCKET-FALLBACK-DESIGN-REVIEW done | `claude/websocket-fallback-build` from `claude/release-v0`; draft PR | 12-26 12:00 |
| WEBSOCKET-FALLBACK-REVIEW | 12-22 17:20 | WEBSOCKET-FALLBACK done | blind, §Reviews; not merged | 12-27 12:00 |
| WEBSOCKET-FALLBACK-FIX (appended by WEBSOCKET-FALLBACK-REVIEW, 12-22 21:00: B1, m1, m2) | 12-22 21:00 | — | `claude/websocket-fallback-build`, PR 650 updated | 12-27 20:00 |
| WEBSOCKET-FALLBACK-FIX-REVIEW | 12-22 21:00 | WEBSOCKET-FALLBACK-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| AV1-LOSSLESS-TO-LAB | 12-22 17:20 | AV1-UNUSED-OUT-REVIEW done | `claude/av1-lossless-to-lab` from `claude/release-v0`, `claude/av1-unused-out` merged in; draft PR | 12-26 12:00 |
| AV1-LOSSLESS-TO-LAB-REVIEW | 12-22 17:20 | AV1-LOSSLESS-TO-LAB done | blind, §Reviews; not merged | 12-27 12:00 |
| AV1-LOSSLESS-TO-LAB-FIX | 12-22 23:50 | AV1-LOSSLESS-TO-LAB-REVIEW done | `claude/av1-lossless-to-lab-fix` from `claude/av1-lossless-to-lab` `bb2922223`; draft PR into `claude/release-v0` | 12-28 20:00 |
| AV1-LOSSLESS-TO-LAB-FIX-REVIEW | 12-22 23:50 | AV1-LOSSLESS-TO-LAB-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| DISK-READERS-PLAN | 12-22 17:20 | — | `claude/disk-readers`: a page and the arms behind lab levers, nothing timed for a verdict; draft PR | 12-25 12:00 |
| DISK-READERS-PLAN-REVIEW | 12-22 17:20 | DISK-READERS-PLAN done | blind, an advocate for each arm; not merged | 12-26 12:00 |
| DISK-READERS-PLAN-FIX (appended by DISK-READERS-PLAN-REVIEW, 12-22 21:10) | 12-22 21:10 | — | `claude/disk-readers`, PR 648 updated | 12-27 12:00 |
| DISK-READERS-PLAN-FIX-REVIEW | 12-22 21:10 | DISK-READERS-PLAN-FIX done | blind, an advocate for each arm; not merged | 12-28 12:00 |
| DISK-READERS-PLAN-FIX-2 (appended by DISK-READERS-PLAN-FIX-REVIEW, 12-22 21:45: M6; m4, m5) | 12-22 21:45 | — | `claude/disk-readers`, PR 648 updated | 12-28 12:00 |
| DISK-READERS-PLAN-FIX-2-REVIEW (appended by DISK-READERS-PLAN-FIX-REVIEW, 12-22) | 12-22 21:45 | DISK-READERS-PLAN-FIX-2 done | blind, §Reviews; not merged | 12-29 12:00 |
| IMAGE-PUSH-RETRY | 12-22 17:20 | — | `claude/image-push-retry` from `claude/release-v0`; draft PR | 12-23 20:00 |
| IMAGE-PUSH-RETRY-REVIEW | 12-22 17:20 | IMAGE-PUSH-RETRY done | blind, §Reviews; not merged | 12-24 20:00 |
| IMAGE-PUSH-RETRY-FIX | 12-22 22:00 | IMAGE-PUSH-RETRY-REVIEW done | `claude/image-push-retry`'s README paragraph corrected in place; PR 644 updated | 12-24 20:00 |
| IMAGE-PUSH-RETRY-FIX-REVIEW | 12-22 22:00 | IMAGE-PUSH-RETRY-FIX done | blind, §Reviews; not merged | 12-25 20:00 |
| EXACT-PAUSES-PREDICT (appended by FINDINGS-WITHOUT-ACTION-FIX-REVIEW, 12-22 17:35: B1) | 12-22 17:30 | — | `docs/queue/EXACT-PAUSES-FILL/predictions.md` on `claude/work-ledger`; EXACT-PAUSES-FILL's brief corrected in place | 12-24 12:00 |
| EXACT-PAUSES-PREDICT-REVIEW | 12-22 17:30 | EXACT-PAUSES-PREDICT done | blind, §Reviews; not merged | 12-25 12:00 |
| EXACT-PAUSES-PREDICT-FIX (appended by EXACT-PAUSES-PREDICT-REVIEW, 12-22 21:50: B1, B2) | 12-22 21:50 | — | `docs/queue/EXACT-PAUSES-FILL/predictions.md` corrected in place on `claude/work-ledger`; EXACT-PAUSES-FILL's brief cites the new commit | 12-24 20:00 |
| EXACT-PAUSES-PREDICT-FIX-REVIEW | 12-22 21:50 | EXACT-PAUSES-PREDICT-FIX done | blind, §Reviews; not merged | 12-25 20:00 |
| LAB-OUT-OF-PRODUCT-FIX (appended by LAB-OUT-OF-PRODUCT-REVIEW, 12-22 17:35) | 12-22 17:35 | — | `claude/lab-out-of-product`, PR 637 updated (or a new branch from `claude/release-v0` if 637 is merged); draft PR | 12-26 12:00 |
| LAB-OUT-OF-PRODUCT-FIX-REVIEW | 12-22 17:35 | LAB-OUT-OF-PRODUCT-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| WINDOW-HELD-CAUSE-FIX (appended by WINDOW-HELD-CAUSE-REVIEW, 12-22 18:38: B1, B2) | 12-22 18:38 | — | `claude/window-held-cause`, PR 655 updated; no new run | 12-27 12:00 |
| WINDOW-HELD-CAUSE-FIX-REVIEW | 12-22 18:38 | WINDOW-HELD-CAUSE-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| STALL-FROM-OLDEST-ASK-FIX (appended by STALL-FROM-OLDEST-ASK-REVIEW, 12-22 21:12: B1, m1) | 12-22 21:12 | — | `claude/stall-from-oldest-ask`, PR 668 updated; no new run | 12-27 12:00 |
| STALL-FROM-OLDEST-ASK-FIX-REVIEW | 12-22 21:12 | STALL-FROM-OLDEST-ASK-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| START-UNDER-BLACKOUT (appended by STALL-FROM-OLDEST-ASK-REVIEW, 12-22 21:12) | 12-22 21:12 | — | `claude/start-under-blackout` from `claude/release-v0`; tests that fail first; draft PR | 12-28 12:00 |
| START-UNDER-BLACKOUT-REVIEW | 12-22 21:12 | START-UNDER-BLACKOUT done | blind, §Reviews; not merged | 12-29 12:00 |
| STALL-PAGE-HANG-FIX (appended by START-UNDER-BLACKOUT, 12-22 22:59) | 12-22 22:59 | — | `claude/stall-from-oldest-ask`, its own PR #668 | 12-28 12:00 |
| STALL-PAGE-HANG-FIX-REVIEW | 12-22 22:59 | STALL-PAGE-HANG-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| STALL-PAGE-HANG-FIX-2 (appended by STALL-PAGE-HANG-FIX-REVIEW, 12-22 23:15: B1; m1, m2) | 12-22 23:15 | — | `claude/stall-from-oldest-ask`, PR 668 updated; docs only | 12-28 12:00 |
| STALL-PAGE-HANG-FIX-2-REVIEW | 12-22 23:15 | STALL-PAGE-HANG-FIX-2 done | blind, §Reviews; not merged | 12-29 12:00 |
| FIRST-DIAL-CLOSED-CLAUSE (appended by START-UNDER-BLACKOUT-REVIEW, 12-22 23:20: m1) | 12-22 23:20 | — | `claude/first-dial-closed-clause` from `claude/start-under-blackout` `b8436ca0f`; a test that fails first; draft PR into `claude/release-v0` | 12-28 12:00 |
| FIRST-DIAL-CLOSED-CLAUSE-REVIEW | 12-22 23:20 | FIRST-DIAL-CLOSED-CLAUSE done | blind, §Reviews; not merged | 12-29 12:00 |
| FIRST-DIAL-CLOSED-WAIT-FIX (appended by FIRST-DIAL-CLOSED-CLAUSE-REVIEW, 12-22 23:52: m1) | 12-22 23:50 | — | `claude/first-dial-closed-wait` from `claude/first-dial-closed-clause` `2078a05de`; a test that fails first; draft PR into `claude/release-v0` | 12-28 12:00 |
| FIRST-DIAL-CLOSED-WAIT-FIX-REVIEW | 12-22 23:50 | FIRST-DIAL-CLOSED-WAIT-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| GATHER-FIXES | 12-22 22:05 | LAB-OUT-OF-PRODUCT-FIX done | `claude/release-gather-fixes` from `claude/release-v0`: the reviewed fixes, one draft PR, CI green | 12-24 12:00 |
| GATHER-FIXES-REVIEW | 12-22 22:05 | GATHER-FIXES done | blind, §Reviews; not merged | 12-25 12:00 |
| GATHER-FIXES-FIX (appended by GATHER-FIXES-REVIEW, 12-22 23:45: B1, B2; m1, m2, n1) | 12-22 23:45 | — | `claude/release-gather-fixes`, pulled first; draft PR 679 updated, CI green | 12-25 12:00 |
| GATHER-FIXES-FIX-REVIEW (appended by GATHER-FIXES-REVIEW, 12-22) | 12-22 23:45 | GATHER-FIXES-FIX done | blind, §Reviews; not merged | 12-26 12:00 |
| FLAKY-CHECKS-FIX (appended by GATHER-FIXES-FIX, 12-23: m2) | 12-23 00:30 | — | `claude/flaky-checks-fix` from `claude/release-gather-fixes`; draft PR into it | 12-27 12:00 |
| FLAKY-CHECKS-FIX-REVIEW (appended by GATHER-FIXES-FIX, 12-23) | 12-23 02:05 | FLAKY-CHECKS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| GATE-LAB-ASIDE | 12-22 22:05 | — | `claude/gate-lab-aside`; draft PR | 12-24 12:00 |
| GATE-LAB-ASIDE-REVIEW | 12-22 22:05 | GATE-LAB-ASIDE done | blind, §Reviews; not merged | 12-25 12:00 |
| GATE-LAB-ASIDE-FIX (appended by GATE-LAB-ASIDE-REVIEW, 12-22 23:35) | 12-22 23:35 | GATE-LAB-ASIDE-REVIEW done | `claude/gate-lab-aside`, PR 676 updated; tests that fail first | 12-25 12:00 |
| GATE-LAB-ASIDE-FIX-REVIEW | 12-22 23:35 | GATE-LAB-ASIDE-FIX done | blind, §Reviews; not merged | 12-26 12:00 |
| QUIC-PATCH-OUT | 12-22 22:05 | — | `claude/quic-patch-out`; draft PR | 12-24 12:00 |
| QUIC-PATCH-OUT-REVIEW | 12-22 22:05 | QUIC-PATCH-OUT done | blind, §Reviews; not merged | 12-25 12:00 |
| ONE-DOWNLOADER | 12-22 22:05 | — | `claude/one-downloader`: a page; nothing built; draft PR | 12-24 20:00 |
| ONE-DOWNLOADER-REVIEW | 12-22 22:05 | ONE-DOWNLOADER done | blind, an advocate for each option; not merged | 12-25 20:00 |
| ONE-DOWNLOADER-FIX | 12-22 23:00 | ONE-DOWNLOADER-REVIEW done | `claude/one-downloader`: the page corrected in place; draft PR 672 updated | 12-25 20:00 |
| ONE-DOWNLOADER-FIX-REVIEW | 12-22 23:00 | ONE-DOWNLOADER-FIX done | blind, §Reviews; not merged | 12-26 20:00 |
| SURFACE-CENSUS | 12-22 22:05 | — | `claude/surface-census`: a page and its lists; draft PR; a fix row for each removal it proposes | 12-25 12:00 |
| SURFACE-CENSUS-REVIEW | 12-22 22:05 | SURFACE-CENSUS done | blind, §Reviews; not merged | 12-26 12:00 |
| PAGE-MESSAGES-TRIM (appended by SURFACE-CENSUS, 12-22 22:35) | 12-22 22:35 | SURFACE-CENSUS-REVIEW done, LAB-OUT-OF-PRODUCT-FIX done | `claude/page-messages-trim` from `claude/release-v0`; tests that fail first; draft PR | 12-28 12:00 |
| PAGE-MESSAGES-TRIM-REVIEW | 12-22 22:35 | PAGE-MESSAGES-TRIM done | blind, §Reviews; not merged | 12-29 12:00 |
| PAGE-MESSAGES-TRIM-FIX (appended by PAGE-MESSAGES-TRIM-REVIEW, 12-22 23:40: B1; m1, m2) | 12-22 23:40 | — | `claude/page-messages-trim`, PR 684 updated; a test that fails first | 12-28 12:00 |
| PAGE-MESSAGES-TRIM-FIX-REVIEW | 12-22 23:40 | PAGE-MESSAGES-TRIM-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| PAGE-MESSAGES-TRIM-FIX-2 (appended by PAGE-MESSAGES-TRIM-FIX-REVIEW, 12-23 00:05: m1) | 12-23 00:05 | — | `claude/page-messages-trim`, PR 684 updated; docs only | 12-28 12:00 |
| PAGE-MESSAGES-TRIM-FIX-2-REVIEW | 12-23 00:05 | PAGE-MESSAGES-TRIM-FIX-2 done | blind, §Reviews; not merged | 12-29 12:00 |
| PAGE-MESSAGES-TRIM-FIX-3 (appended by PAGE-MESSAGES-TRIM-FIX-2-REVIEW, 12-23 00:25: B1; n1, n2) | 12-23 00:25 | — | `claude/page-messages-trim`, PR 684 updated; docs only | 12-28 12:00 |
| PAGE-MESSAGES-TRIM-FIX-3-REVIEW | 12-23 00:25 | PAGE-MESSAGES-TRIM-FIX-3 done | blind, §Reviews; not merged | 12-29 12:00 |
| WIRE-ASKS-TRIM (appended by SURFACE-CENSUS, 12-22 22:35) | 12-22 22:35 | SURFACE-CENSUS-REVIEW done | `claude/wire-asks-trim` from `claude/release-v0`; draft PR | 12-28 12:00 |
| WIRE-ASKS-TRIM-REVIEW | 12-22 22:35 | WIRE-ASKS-TRIM done | blind, §Reviews; not merged | 12-29 12:00 |
| WIRE-ASKS-TRIM-FIX (appended by WIRE-ASKS-TRIM-REVIEW, 12-23 00:10: B1; m1, m2, n1, n2) | 12-23 00:10 | — | `claude/wire-asks-trim`, PR 687 updated; CI's gate green on a `claude/release-*` push of its tip | 12-28 12:00 |
| WIRE-ASKS-TRIM-FIX-REVIEW | 12-23 00:10 | WIRE-ASKS-TRIM-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| CRAFTED-PORT-RACE (appended by WIRE-ASKS-TRIM-FIX-REVIEW, 12-23 01:24: m1) | 12-23 01:24 | — | `claude/crafted-port-race` from `claude/release-v0`; draft PR | 12-28 12:00 |
| CRAFTED-PORT-RACE-REVIEW | 12-23 03:15 | CRAFTED-PORT-RACE done | blind, §Reviews; not merged | 12-29 12:00 |
| URL-ALIASES-OUT (appended by SURFACE-CENSUS, 12-22 22:35) | 12-22 22:35 | SURFACE-CENSUS-REVIEW done | `claude/url-aliases-out` from `claude/release-v0`; draft PR | 12-28 12:00 |
| URL-ALIASES-OUT-REVIEW | 12-22 22:35 | URL-ALIASES-OUT done | blind, §Reviews; not merged | 12-29 12:00 |
| URL-ALIASES-OUT-FIX (appended by URL-ALIASES-OUT-REVIEW, 12-22 23:52: B1; m1) | 12-22 23:52 | — | `claude/url-aliases-out`, PR 685 updated; CI's gate green | 12-28 12:00 |
| URL-ALIASES-OUT-FIX-REVIEW | 12-22 23:52 | URL-ALIASES-OUT-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| RELEASE-LINE-SIZE-FIX (appended by URL-ALIASES-OUT-FIX-REVIEW, 12-23 01:00) | 12-23 01:00 | — | `claude/release-line-size` from `claude/release-v0`; draft PR; CI's gate green | 12-28 12:00 |
| RELEASE-LINE-SIZE-FIX-REVIEW | 12-23 01:00 | RELEASE-LINE-SIZE-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| SERVER-FLAGS-TRIM (appended by SURFACE-CENSUS, 12-22 22:35) | 12-22 22:35 | SURFACE-CENSUS-REVIEW done | `claude/server-flags-trim` from `claude/release-v0`; draft PR | 12-28 12:00 |
| SERVER-FLAGS-TRIM-REVIEW | 12-22 22:35 | SERVER-FLAGS-TRIM done | blind, §Reviews; not merged | 12-29 12:00 |
| DEPLOY-EXACT-WEBSOCKET (appended by SURFACE-CENSUS, 12-22 22:35) | 12-22 22:35 | — | `claude/deploy-exact-websocket` from `claude/release-v0`; a check that fails first; draft PR | 12-27 12:00 |
| DEPLOY-EXACT-WEBSOCKET-REVIEW | 12-22 22:35 | DEPLOY-EXACT-WEBSOCKET done | blind, §Reviews; not merged | 12-28 12:00 |
| DEPLOY-EXACT-WEBSOCKET-FIX (appended by DEPLOY-EXACT-WEBSOCKET-REVIEW, 12-22 23:50: m1, m3) | 12-22 23:50 | — | `claude/deploy-exact-websocket`, pulled first; the TCP check's target, `docs/defaults.md`'s row; PR 682 updated | 12-28 12:00 |
| DEPLOY-EXACT-WEBSOCKET-FIX-REVIEW (appended by DEPLOY-EXACT-WEBSOCKET-REVIEW, 12-22) | 12-22 23:50 | DEPLOY-EXACT-WEBSOCKET-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| SESSION-CLOSE-ON-LEAVE (appended by SURFACE-CENSUS, 12-22 22:35) | 12-22 22:35 | — | `claude/session-close-on-leave` from `claude/release-v0`; a check that fails first; draft PR | 12-27 12:00 |
| SESSION-CLOSE-ON-LEAVE-REVIEW | 12-22 22:35 | SESSION-CLOSE-ON-LEAVE done | blind, §Reviews; not merged | 12-28 12:00 |
| TRANSPORT-NAMES-PROPOSAL (appended by SURFACE-CENSUS, 12-22 22:35) | 12-22 22:35 | SURFACE-CENSUS-REVIEW done | `claude/transport-names-proposal`: a page; nothing built; draft PR | 12-28 12:00 |
| TRANSPORT-NAMES-PROPOSAL-REVIEW | 12-22 22:35 | TRANSPORT-NAMES-PROPOSAL done | blind, §Reviews; not merged | 12-29 12:00 |
| SURFACE-CENSUS-FIX (appended by SURFACE-CENSUS-REVIEW, 12-22 23:50) | 12-22 23:50 | — | `claude/surface-census`: the page corrected in place; PR 677 updated | 12-27 12:00 |
| SURFACE-CENSUS-FIX-REVIEW | 12-22 23:50 | SURFACE-CENSUS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| APP-FRAMEWORKS | 12-22 22:05 | — | `claude/app-frameworks`: a page; draft PR | 12-24 12:00 |
| APP-FRAMEWORKS-REVIEW | 12-22 22:05 | APP-FRAMEWORKS done | blind, an advocate for each option; not merged | 12-25 12:00 |
| APP-FRAMEWORKS-FIX | 12-23 01:00 | APP-FRAMEWORKS-REVIEW done | `claude/app-frameworks`, PR 671 updated | 12-26 12:00 |
| APP-FRAMEWORKS-FIX-REVIEW | 12-23 01:00 | APP-FRAMEWORKS-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| FAST-LINK-RUN | 12-22 22:05 | — | `claude/fast-link-run` from `claude/fast-link-design`: its §4 on a CI runner; rows; draft PR | 12-25 12:00 |
| FAST-LINK-RUN-REVIEW | 12-22 22:05 | FAST-LINK-RUN done | blind, §Reviews; not merged | 12-26 12:00 |
| FAST-LINK-RUN-FIX | 12-23 01:00 | — | `claude/fast-link-run`, PR 683 updated: the page, `floors.py` and design.md corrected in place; no new run | 12-25 20:00 |
| FAST-LINK-RUN-FIX-REVIEW | 12-23 01:00 | FAST-LINK-RUN-FIX done | blind, §Reviews; not merged | 12-26 20:00 |
| WT-START-MODE | 12-23 01:00 | — | `claude/wt-start-mode` from `claude/fast-link-run`: a page pushed first, its CI job, rows; nothing in the product; draft PR | 12-27 12:00 |
| WT-START-MODE-REVIEW | 12-23 03:15 | WT-START-MODE done | blind, §Reviews; not merged | 12-28 12:00 |
| WT-START-PROBE-RTT-FIX (appended by WT-START-MODE, 12-23: theory (e) shown; the owner's yes 12-23 12:45, lab only) | 12-23 12:50 | — | `claude/wt-start-probe-rtt` from `claude/wt-start-mode`; draft PR | 12-30 12:00 |
| WT-START-PROBE-RTT-FIX-REVIEW | 12-23 03:00 | WT-START-PROBE-RTT-FIX done | blind, §Reviews; not merged | 12-31 12:00 |
| WT-START-WINDOW-READ (appended by WT-START-PROBE-RTT-FIX, 12-23: a 0.3 MB window after Startup, lab only) | 12-23 13:25 | — | `claude/wt-start-window-read` from `claude/wt-start-probe-rtt`; draft PR | 12-30 12:00 |
| WT-START-WINDOW-READ-REVIEW | 12-23 13:25 | WT-START-WINDOW-READ done | blind, §Reviews; not merged | 12-31 12:00 |
| TRANSPORT-BY-LINK | 12-22 22:05 | FAST-LINK-RUN-FIX-REVIEW done | `claude/transport-by-link`: a page; nothing built; draft PR | 12-26 12:00 |
| TRANSPORT-BY-LINK-REVIEW | 12-22 22:05 | TRANSPORT-BY-LINK done | blind, §Reviews; not merged | 12-27 12:00 |
| TRANSPORT-BY-LINK-FIX (added 12-23 01:48 by TRANSPORT-BY-LINK-REVIEW) | 12-23 01:48 | — | `claude/transport-by-link`; page amended in place, design.md T6, lines/transport; PR 697 updated | 12-27 12:00 |
| TRANSPORT-BY-LINK-FIX-REVIEW | 12-23 03:15 | TRANSPORT-BY-LINK-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| APPLE-NETWORK-CHANGE | 12-22 22:05 | — | `claude/apple-network-change`: a page, a CI cell if one can be built; draft PR | 12-25 20:00 |
| APPLE-NETWORK-CHANGE-REVIEW | 12-22 22:05 | APPLE-NETWORK-CHANGE done | blind, §Reviews; not merged | 12-26 20:00 |
| APPLE-NETWORK-CHANGE-FIX | 12-23 00:35 | APPLE-NETWORK-CHANGE-REVIEW done | `claude/apple-network-change`; PR 680 updated | 12-27 20:00 |
| APPLE-NETWORK-CHANGE-FIX-REVIEW | 12-23 00:35 | APPLE-NETWORK-CHANGE-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| APPLE-NETWORK-CHANGE-FIX-2 (appended by APPLE-NETWORK-CHANGE-FIX-REVIEW, 12-23 01:35) | 12-23 03:15 | — | `claude/apple-network-change`; PR 680 updated | 12-27 20:00 |
| APPLE-NETWORK-CHANGE-FIX-2-REVIEW | 12-23 03:15 | APPLE-NETWORK-CHANGE-FIX-2 done | blind, §Reviews; not merged | 12-28 20:00 |
| ELEMENT-BUFFER-CONTROL | 12-22 22:05 | — | `claude/element-buffer-control`: a page and a small cell; draft PR | 12-25 12:00 |
| ELEMENT-BUFFER-CONTROL-REVIEW | 12-22 22:05 | ELEMENT-BUFFER-CONTROL done | blind, §Reviews; not merged | 12-26 12:00 |
| NEXT-PATHS | 12-22 22:05 | — | `docs/queue/NEXT-PATHS/page.md` | 12-24 20:00 |
| NEXT-PATHS-REVIEW | 12-22 22:05 | NEXT-PATHS done | blind, §Reviews; not merged | 12-25 20:00 |
| DISK-FILLS-FIRST | 12-22 22:05 | — | `claude/disk-fills-first` from `claude/disk-readers`: a page; draft PR | 12-25 12:00 |
| DISK-FILLS-FIRST-REVIEW | 12-22 22:05 | DISK-FILLS-FIRST done | blind, §Reviews; not merged | 12-26 12:00 |
| FRAMES-OVER-HTTP3-DESIGN (from here: appended by NEXT-PATHS, 12-22 22:20) | 12-22 22:20 | NEXT-PATHS-REVIEW done | `claude/frames-over-http3-design` from `claude/release-v0`: a page and its pre-registered emulator cell; nothing built in the product; draft PR | 12-26 20:00 |
| FRAMES-OVER-HTTP3-DESIGN-REVIEW | 12-23 03:15 | FRAMES-OVER-HTTP3-DESIGN done | blind, an advocate for WebTransport alone; not merged | 12-27 20:00 |
| FIRST-VISIT-ROUND-TRIPS | 12-22 22:20 | — | `claude/first-visit-round-trips` from `claude/release-v0`: a page, its pre-registered cell in a container or on a CI runner, rows; draft PR | 12-26 12:00 |
| FIRST-VISIT-ROUND-TRIPS-REVIEW | 12-23 03:15 | FIRST-VISIT-ROUND-TRIPS done | blind, §Reviews; not merged | 12-27 12:00 |
| FIRST-VISIT-H3-FAIR | 12-23 02:00 | — | `claude/first-visit-h3-fair` from `claude/first-visit-round-trips`: a page, its pre-registered cell in a container, rows; draft PR | 12-27 12:00 |
| FIRST-VISIT-H3-FAIR-REVIEW | 12-23 02:00 | FIRST-VISIT-H3-FAIR done | blind, §Reviews; not merged | 12-28 12:00 |
| FIRST-VISIT-H3-VIEWER | 12-23 02:30 | — | `claude/first-visit-h3-viewer` from `claude/first-visit-h3-fair`: its pre-registered cell on the product viewer in a container, rows; draft PR | 12-28 12:00 |
| FIRST-VISIT-H3-VIEWER-REVIEW | 12-23 02:30 | FIRST-VISIT-H3-VIEWER done | blind, §Reviews; not merged | 12-29 12:00 |
| ON-DEMAND-FROM-KEPT | 12-22 22:20 | — | `claude/on-demand-from-kept` from `claude/release-v0`: a page, a design per option, the pre-registered timed scroll, rows; nothing adopted; draft PR | 12-26 20:00 |
| ON-DEMAND-FROM-KEPT-REVIEW | 12-23 03:15 | ON-DEMAND-FROM-KEPT done | blind, an advocate for each option; not merged | 12-27 20:00 |
| NEXT-PATHS-FIX (appended by NEXT-PATHS-REVIEW, 12-23 01:20: B2, m1, m4) | 12-23 04:00 | — | `docs/queue/NEXT-PATHS/page.md` on the ledger, corrected in place with a dated note | 12-26 20:00 |
| NEXT-PATHS-FIX-REVIEW (appended by NEXT-PATHS-REVIEW, 12-23) | 12-23 04:00 | NEXT-PATHS-FIX done | blind, §Reviews | 12-27 20:00 |
| FILL-ONE-BUFFER (appended by DISK-FILLS-FIRST, 12-22 22:35) | 12-23 04:00 | DISK-FILLS-FIRST done | `claude/fill-one-buffer` from `claude/disk-fills-first`: a lab lever and its arm in the disk readers' fill stage, nothing timed for a verdict; draft PR | 12-26 12:00 |
| FILL-ONE-BUFFER-REVIEW | 12-23 04:00 | FILL-ONE-BUFFER done | blind, §Reviews; not merged | 12-27 12:00 |
| FILL-ONE-BUFFER-FIX (appended by FILL-ONE-BUFFER-REVIEW, 12-23 05:50) | 12-23 05:50 | FILL-ONE-BUFFER-REVIEW done | `claude/fill-one-buffer`: B1, the lever's link from `Sessions` to the pipeline tested; PR 705 updated | 12-26 12:00 |
| FILL-ONE-BUFFER-FIX-REVIEW | 12-23 05:50 | FILL-ONE-BUFFER-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| RULED-OUT-RECHECK | 12-23 00:30 | — | `docs/queue/RULED-OUT-RECHECK/page.md` on the ledger: every option ruled out, for what goal, and whether that still holds | 12-26 12:00 |
| RULED-OUT-RECHECK-REVIEW | 12-23 03:15 | RULED-OUT-RECHECK done | blind, §Reviews; not merged | 12-27 12:00 |
| RULED-OUT-CORRECTIONS | 12-23 04:00 | RULED-OUT-RECHECK done | `claude/ruled-out-corrections` from `claude/release-v0`: docs only, each stale line corrected in place; draft PR | 12-27 12:00 |
| RULED-OUT-CORRECTIONS-REVIEW | 12-23 04:00 | RULED-OUT-CORRECTIONS done | blind, §Reviews; not merged | 12-28 12:00 |
| RULED-OUT-CORRECTIONS-FIX (appended by RULED-OUT-CORRECTIONS-REVIEW, 12-23 04:55: B1, M1–M3, m1, m2) | 12-23 04:55 | — | `claude/ruled-out-corrections`, PR 706 updated: docs only | 12-27 20:00 |
| RULED-OUT-CORRECTIONS-FIX-REVIEW | 12-23 04:55 | RULED-OUT-CORRECTIONS-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| DATA-CHANNEL-SWITCH | 12-23 05:00 | RULED-OUT-RECHECK done | `claude/data-channel-switch` from `claude/release-v0`: a page pushed first, the emulator's rows; draft PR | 12-28 12:00 |
| DATA-CHANNEL-SWITCH-REVIEW | 12-23 05:00 | DATA-CHANNEL-SWITCH done | blind, §Reviews; not merged | 12-29 12:00 |
| QUIC-PART-LEVERS | 12-23 05:00 | RULED-OUT-RECHECK done | `claude/quic-part-levers` from `claude/release-v0`: one evidence page, theory and sources; draft PR | 12-27 12:00 |
| QUIC-PART-LEVERS-REVIEW | 12-23 05:00 | QUIC-PART-LEVERS done | blind, §Reviews; not merged | 12-28 12:00 |
| QUIC-PART-LEVERS-FIX | 12-23 05:45 | — | `claude/quic-part-levers`: B1, M1, m1–m3, n1 of the review; PR 711 updated | 12-27 12:00 |
| QUIC-PART-LEVERS-FIX-REVIEW | 12-23 05:45 | QUIC-PART-LEVERS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| QUIC-PART-LEVERS-FIX-2 | 12-23 06:15 | — | `claude/quic-part-levers`: N1 of the fix review; PR 711 updated | 12-27 12:00 |
| QUIC-PART-LEVERS-FIX-2-REVIEW | 12-23 06:15 | QUIC-PART-LEVERS-FIX-2 done | blind, §Reviews; not merged | 12-28 12:00 |
| PHONE-OWED-CELLS | 12-23 04:00 | RULED-OUT-RECHECK done | `docs/queue/PHONE-OWED-CELLS/page.md` on the ledger: which owed cells enter the one sitting, each with its protocol or a pointer to one | 12-27 12:00 |
| PHONE-OWED-CELLS-REVIEW | 12-23 04:00 | PHONE-OWED-CELLS done | blind, §Reviews | 12-28 12:00 |
| APP-OPTIONS | 12-23 03:15 | APP-FRAMEWORKS-REVIEW done | `claude/app-options` from `claude/app-frameworks`: `docs/app/README.md` and one evidence page; draft PR | 12-26 12:00 |
| APP-OPTIONS-REVIEW | 12-23 03:15 | APP-OPTIONS done | blind, §Reviews; not merged | 12-27 12:00 |
| APP-OPTIONS-FIX | 12-23 05:30 | APP-OPTIONS-REVIEW done | on `claude/app-options` (PR 707): B1 to B4 and M1 to M7 of `docs/queue/APP-OPTIONS-REVIEW/findings.md`, corrected in place | 12-26 12:00 |
| APP-OPTIONS-FIX-REVIEW | 12-23 05:30 | APP-OPTIONS-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| VIEWER-IN-APP-SHELL | 12-23 00:30 | — | `claude/viewer-in-app-shell` from `claude/release-v0`: a lab shell for each system, its CI job, rows; nothing in the product; draft PR | 12-27 12:00 |
| VIEWER-IN-APP-SHELL-REVIEW | 12-23 03:15 | VIEWER-IN-APP-SHELL done | blind, §Reviews; not merged | 12-28 12:00 |
| VIEWER-IN-APP-SHELL-FIX | 12-23 06:30 | VIEWER-IN-APP-SHELL-REVIEW done | on `claude/viewer-in-app-shell` (PR 716): B1, M1, M2 of `docs/queue/VIEWER-IN-APP-SHELL-REVIEW/findings.md`; an iOS rerun as a dated section | 12-28 12:00 |
| VIEWER-IN-APP-SHELL-FIX-REVIEW | 12-23 06:30 | VIEWER-IN-APP-SHELL-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| TCP-CONTROLLERS | 12-23 04:00 | FAST-LINK-RUN-FIX-REVIEW done | `claude/tcp-controllers` from `claude/fast-link-run`, `claude/sent-bytes-fix` merged in: a page pushed first, rows; draft PR | 12-27 12:00 |
| TCP-CONTROLLERS-REVIEW | 12-23 04:00 | TCP-CONTROLLERS done | blind, §Reviews; not merged | 12-28 12:00 |
| TCP-CONTROLLERS-FIX | 12-23 08:00 | TCP-CONTROLLERS done | `claude/ws-controller` from `claude/release-v0`: the server's WebSocket sockets on `bbr`, dials in the rig's rows; draft PR into `claude/release-v0` | 12-28 12:00 |
| TCP-CONTROLLERS-FIX-REVIEW | 12-23 08:00 | TCP-CONTROLLERS-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| TCP-CONTROLLERS-PAGE-FIX | 12-23 08:30 | TCP-CONTROLLERS-REVIEW done | `claude/tcp-controllers` (PR 723): B1 of `docs/queue/TCP-CONTROLLERS-REVIEW/findings.md`, the page and design.md corrected in place | 12-28 12:00 |
| TCP-CONTROLLERS-PAGE-FIX-REVIEW | 12-23 08:30 | TCP-CONTROLLERS-PAGE-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| PHONE-SITTING-1-READ | 12-23 03:15 | — | the sitting's page (`docs/queue/PHONE-SHORT-SITTING/page.md`), its rules applied, and each design line they move; `claude/phone-sitting-1-read` from `claude/release-v0`; draft PR | 12-25 12:00 |
| PHONE-SITTING-1-READ-REVIEW | 12-23 03:15 | PHONE-SITTING-1-READ done | blind, §Reviews; not merged | 12-26 12:00 |
| PHONE-SITTING-1-READ-FIX | 12-23 05:30 | PHONE-SITTING-1-READ-REVIEW done | `claude/phone-sitting-1-read` (PR 708) and the ledger's read and sitting page, corrected in place | 12-26 12:00 |
| PHONE-SITTING-1-READ-FIX-REVIEW | 12-23 05:30 | PHONE-SITTING-1-READ-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| PROBE-LOOPBACK-FIX | 12-23 03:15 | — | `claude/probe-loopback-fix` from `claude/app-shell-probe`: the fix, its tests, a CI build of both apps; draft PR | 12-25 12:00 |
| PROBE-LOOPBACK-FIX-REVIEW | 12-23 03:15 | PROBE-LOOPBACK-FIX done | blind, §Reviews; not merged | 12-26 12:00 |
| SWITCH-BEST-DESIGNS | 12-23 03:15 | — | `claude/switch-best-designs` from `claude/release-v0`: one page; draft PR | 12-26 12:00 |
| SWITCH-BEST-DESIGNS-REVIEW | 12-23 03:15 | SWITCH-BEST-DESIGNS done | blind, an advocate for reconnecting and one for moving; not merged | 12-27 12:00 |
| SWITCH-BEST-DESIGNS-FIX | 12-23 05:55 | — | `claude/switch-best-designs` (PR 712): B1, B2, M1–M5, m1–m4; draft PR updated | 12-27 12:00 |
| SWITCH-BEST-DESIGNS-FIX-REVIEW | 12-23 05:55 | SWITCH-BEST-DESIGNS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| SWITCH-WAIT-FIRST-ASK | 12-23 05:45 | — | `claude/switch-wait-first-ask` from `claude/release-v0`: the emulated waits from the first ask; draft PR | 12-27 12:00 |
| SWITCH-WAIT-FIRST-ASK-REVIEW | 12-23 05:45 | SWITCH-WAIT-FIRST-ASK done | blind, §Reviews; not merged | 12-28 12:00 |
| SHORT-DROPS | 12-23 04:00 | APPLE-NETWORK-CHANGE-FIX-2-REVIEW done | `claude/short-drops` from `claude/apple-network-change`: a page pushed first, its CI cell, rows; draft PR | 12-27 12:00 |
| SHORT-DROPS-REVIEW | 12-23 04:00 | SHORT-DROPS done | blind, §Reviews; not merged | 12-28 12:00 |
| SHORT-DROPS-FIX | 12-23 06:30 | — | `claude/short-drops`: B1, m1–m4 of `docs/queue/SHORT-DROPS-REVIEW/findings.md`; PR 715 updated | 12-26 12:00 |
| SHORT-DROPS-FIX-REVIEW | 12-23 06:30 | SHORT-DROPS-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| VIEWER-ACROSS-DROPS | 12-23 06:30 | SHORT-DROPS-FIX-REVIEW done | `claude/viewer-across-drops` from `claude/short-drops`: a page pushed first, its CI cell, rows; draft PR | 12-28 12:00 |
| VIEWER-ACROSS-DROPS-REVIEW | 12-23 06:30 | VIEWER-ACROSS-DROPS done | blind, §Reviews; not merged | 12-29 12:00 |
| REDIAL-AFTER-DROP-FIX | 12-23 07:45 | VIEWER-ACROSS-DROPS-REVIEW done | `claude/redial-after-drop-fix` from `claude/viewer-across-drops`: the downloader's re-dial and re-ask, the counted cells rerun; draft PR | 12-27 12:00 |
| REDIAL-AFTER-DROP-FIX-REVIEW | 12-23 07:45 | REDIAL-AFTER-DROP-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| REDIAL-CROSSING-DIAL | 12-23 08:30 | REDIAL-AFTER-DROP-FIX-REVIEW done | `claude/redial-crossing-dial` from `claude/redial-after-drop-fix`: the dial crossing the restore, over loss lengths; its fix or why none | 12-28 12:00 |
| SAFARI-STEPPING-STALL | 12-23 07:45 | VIEWER-ACROSS-DROPS-REVIEW done | `claude/safari-stepping-stall` from `claude/viewer-across-drops`: the cause, then its fix or why none; draft PR | 12-27 12:00 |
| SAFARI-STEPPING-STALL-REVIEW | 12-23 07:45 | SAFARI-STEPPING-STALL done | blind, §Reviews; not merged | 12-28 12:00 |
| SAFARI-PAINT-HOLD-FIX | 12-23 08:30 | SAFARI-STEPPING-STALL done | `claude/safari-paint-hold` from `claude/safari-stepping-stall`: the call that holds the view worker, then its fix and a repaint after a restored context; draft PR | 12-28 12:00 |
| SAFARI-PAINT-HOLD-FIX-REVIEW | 12-23 08:30 | SAFARI-PAINT-HOLD-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| SAFARI-STEPPING-STALL-FIX | 12-23 08:40 | SAFARI-STEPPING-STALL-REVIEW done | `claude/safari-stepping-stall`: B1, the thread held and its end corrected from the rows; m1–m3; no run | 12-27 12:00 |
| SAFARI-STEPPING-STALL-FIX-REVIEW | 12-23 08:40 | SAFARI-STEPPING-STALL-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| SAFARI-BITMAP-HANDOFF (appended by SAFARI-PAINT-HOLD-FIX, 12-23: an `ImageBitmap` hand-off freed Safari's thread on a stand-in; released 12-24, a draft only) | 12-23 10:30 | — | `claude/safari-bitmap-handoff` from `claude/safari-paint-hold`; draft PR | 12-29 12:00 |
| SAFARI-BITMAP-HANDOFF-REVIEW | 12-23 10:30 | SAFARI-BITMAP-HANDOFF done | blind, §Reviews; not merged | 12-29 18:00 |
| SAFARI-BITMAP-HANDOFF-FIX (appended by SAFARI-BITMAP-HANDOFF-REVIEW, 12-24: M1, m1–m3) | 12-24 05:55 | — | `claude/safari-bitmap-handoff` (pulled first), PR 796 updated; not merged | 12-28 12:00 |
| SAFARI-BITMAP-HANDOFF-FIX-REVIEW | 12-24 05:55 | SAFARI-BITMAP-HANDOFF-FIX done | blind, §Reviews; not merged | 12-29 18:00 |
| SAFARI-PAINT-HOLD-FIX-2 (appended by SAFARI-PAINT-HOLD-FIX-REVIEW, 12-23 09:30: blocker B1; M1, M2, m1–m3) | 12-23 09:30 | SAFARI-PAINT-HOLD-FIX-REVIEW done | `claude/safari-paint-hold`: a restored context stepped again, pre-registered and run; the view worker's restore tested; the page's readings corrected from its rows; PR 731 updated | 12-28 12:00 |
| SAFARI-PAINT-HOLD-FIX-2-REVIEW | 12-23 09:30 | SAFARI-PAINT-HOLD-FIX-2 done | blind, §Reviews; not merged | 12-29 12:00 |
| VIEWER-ACROSS-DROPS-FIX | 12-23 07:39 | VIEWER-ACROSS-DROPS-REVIEW done | `claude/viewer-across-drops`: B1, the page's mechanism corrected from its rows; no run | 12-27 12:00 |
| VIEWER-ACROSS-DROPS-FIX-REVIEW | 12-23 07:39 | VIEWER-ACROSS-DROPS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| APP-TRIAL-REACT-NATIVE | 12-23 05:00 | APP-OPTIONS-REVIEW done | `claude/app-trial-react-native` from `claude/release-v0`: a lab app, its CI job, a page, rows; draft PR | 12-28 12:00 |
| APP-TRIAL-REACT-NATIVE-REVIEW | 12-23 05:00 | APP-TRIAL-REACT-NATIVE done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-TRIAL-REACT-NATIVE-FIX | 12-23 06:55 | — | `claude/app-trial-react-native`: B1, M1, m1–m4, n1–n3 of `docs/queue/APP-TRIAL-REACT-NATIVE-REVIEW/findings.md`, the run repeated; PR 720 updated | 12-27 12:00 |
| APP-TRIAL-REACT-NATIVE-FIX-REVIEW | 12-23 06:55 | APP-TRIAL-REACT-NATIVE-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| APP-TRIAL-NO-SOCKET | 12-23 05:00 | APP-OPTIONS-REVIEW done, VIEWER-IN-APP-SHELL-REVIEW done | `claude/app-trial-no-socket` from `claude/viewer-in-app-shell`: the same shell without a socket, a page, rows; draft PR | 12-28 12:00 |
| APP-TRIAL-NO-SOCKET-REVIEW | 12-23 05:00 | APP-TRIAL-NO-SOCKET done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-TRIAL-NO-SOCKET-FIX (appended by APP-TRIAL-NO-SOCKET-REVIEW, 12-23) | 12-23 10:30 | — | `claude/app-trial-no-socket` from `ce32f9143`: B1, M1, M2 and the minors in place; draft PR 735 updated | 12-27 12:00 |
| APP-TRIAL-NO-SOCKET-FIX-REVIEW (appended by APP-TRIAL-NO-SOCKET-REVIEW, 12-23) | 12-23 10:30 | APP-TRIAL-NO-SOCKET-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| START-LOSS-REDIAL (appended by APP-TRIAL-NO-SOCKET, 12-23) | 12-23 10:00 | — | `claude/start-loss-redial` from `claude/release-v0`: the fix, a test that fails without it; draft PR | 12-27 12:00 |
| START-LOSS-REDIAL-REVIEW | 12-23 10:00 | START-LOSS-REDIAL done | blind, §Reviews; ends "ready to merge: branch, commit" or fix rows | 12-28 12:00 |
| POLICER-BUNDLES | 12-23 05:00 | — | `claude/policer-bundles` from `claude/policer-cause`: a CI cell, rows, `h3-fetch.md`'s section; draft PR | 12-28 12:00 |
| POLICER-BUNDLES-REVIEW | 12-23 05:00 | POLICER-BUNDLES done | blind, §Reviews; not merged | 12-29 12:00 |
| POLICER-PROFILE-FIX (appended by POLICER-BUNDLES, 12-23 07:00) | 12-23 07:00 | POLICER-BUNDLES-FIX-REVIEW done (moved by POLICER-BUNDLES-REVIEW, B1) | `claude/policer-profile-fix` from `claude/h2-arm-build`: `policer-10` a policer on arrival, its test on a runner; draft PR | 12-29 12:00 |
| POLICER-PROFILE-FIX-REVIEW | 12-23 07:00 | POLICER-PROFILE-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| POLICER-BUNDLES-FIX (appended by POLICER-BUNDLES-REVIEW, 12-23 07:10) | 12-23 07:00 | — | `claude/policer-bundles` and `claude/policer-bundles-doc`: WIRE policing each datagram, its probe and rerun; the section corrected; PRs 718, 719 updated | 12-28 12:00 |
| POLICER-BUNDLES-FIX-REVIEW | 12-23 07:00 | POLICER-BUNDLES-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| HALF-RTT-FLAKE | 12-23 08:15 | — | `claude/half-rtt-flake` from `claude/release-v0`: the cause, the smallest fix; draft PR | 12-28 12:00 |
| HALF-RTT-FLAKE-REVIEW | 12-23 08:15 | HALF-RTT-FLAKE done | blind, §Reviews; not merged | 12-29 12:00 |
| RELEASE-EMULATOR-CHECK | 12-23 12:50 | — | `claude/release-emulator-check` from `claude/release-v0` with `19b9465fa` merged in: a CI cell, rows; draft PR | 12-28 12:00 |
| RELEASE-EMULATOR-CHECK-REVIEW | 12-23 08:15 | RELEASE-EMULATOR-CHECK done | blind, §Reviews; not merged | 12-29 12:00 |
| WIFI-LOSS-WEBSOCKET-FIX | 12-23 15:10 | — | `claude/wifi-loss-websocket-fix` from `claude/release-emulator-check`: the cause, the smallest fix, the Wi-Fi visits rerun; draft PR into `claude/release-v0` | 12-27 12:00 |
| WIFI-LOSS-WEBSOCKET-FIX-REVIEW | 12-23 15:10 | WIFI-LOSS-WEBSOCKET-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| FIRST-VISIT-443-BUILD | 12-23 08:15 | FIRST-VISIT-ROUND-TRIPS-REVIEW done, FIRST-VISIT-H3-VIEWER-REVIEW done | `claude/first-visit-443` from `claude/release-v0`: the deploy's change, its checks; draft PR | 12-28 12:00 |
| FIRST-VISIT-443-BUILD-REVIEW | 12-23 08:15 | FIRST-VISIT-443-BUILD done | blind, §Reviews; not merged | 12-29 12:00 |
| FIRST-VISIT-443-FIX | 12-23 09:25 | FIRST-VISIT-443-BUILD-REVIEW done | `claude/first-visit-443`: B1, B2 of `docs/queue/FIRST-VISIT-443-BUILD-REVIEW/findings.md`; PR 727 updated | 12-29 12:00 |
| FIRST-VISIT-443-FIX-REVIEW | 12-23 09:25 | FIRST-VISIT-443-FIX done | blind, §Reviews; not merged | 12-29 18:00 |
| FIRST-VISIT-PORT-HINT | 12-23 09:30 | — | `claude/first-visit-port-hint` from `claude/first-visit-h3-viewer`: a page, its pre-registered cell on the product viewer in a container, rows; draft PR | 12-29 12:00 |
| FIRST-VISIT-PORT-HINT-REVIEW | 12-23 09:30 | FIRST-VISIT-PORT-HINT done | blind, §Reviews; not merged | 12-29 18:00 |
| FIRST-VISIT-PORT-HINT-BUILD | 12-23 10:45 | FIRST-VISIT-PORT-HINT-REVIEW done | `claude/first-visit-port-hint-build` from `claude/release-v0`: the hint in the viewer's HTML, rendered from `WT_URL`; its checks; draft PR | 12-29 12:00 |
| FIRST-VISIT-PORT-HINT-BUILD-REVIEW | 12-23 10:45 | FIRST-VISIT-PORT-HINT-BUILD done | blind, §Reviews; not merged | 12-29 18:00 |
| APP-TRIAL-FLUTTER | 12-23 08:15 | APP-OPTIONS-REVIEW done | `claude/app-trial-flutter` from `claude/release-v0`: a lab app, its CI job, a page, rows; draft PR | 12-28 12:00 |
| APP-TRIAL-FLUTTER-REVIEW | 12-23 08:15 | APP-TRIAL-FLUTTER done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-TRIAL-COMPOSE | 12-23 08:15 | APP-OPTIONS-REVIEW done | `claude/app-trial-compose` from `claude/release-v0`: a lab app, its CI job, a page, rows; draft PR | 12-28 12:00 |
| APP-TRIAL-COMPOSE-REVIEW | 12-23 08:15 | APP-TRIAL-COMPOSE done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-TRIAL-COMPOSE-FIX (appended by APP-TRIAL-COMPOSE-REVIEW, 12-23 10:06) | 12-23 10:06 | — | `claude/app-trial-compose`: B1, m1–m3, n1 of `docs/queue/APP-TRIAL-COMPOSE-REVIEW/findings.md`, the iOS visits repeated; PR 734 updated | 12-28 12:00 |
| APP-TRIAL-COMPOSE-FIX-REVIEW | 12-23 10:06 | APP-TRIAL-COMPOSE-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| FETCH-FILL-PHONE-TOOLS | 12-23 08:15 | FRAMES-OVER-HTTP3-DESIGN-REVIEW done | `claude/fetch-fill-phone-tools` from `claude/frames-over-http3-design`: the phone cell's protocol and driver, dry-run on the emulator; draft PR | 12-28 12:00 |
| FETCH-FILL-PHONE-TOOLS-REVIEW | 12-23 08:15 | FETCH-FILL-PHONE-TOOLS done | blind, §Reviews; not merged | 12-29 12:00 |
| FETCH-FILL-PHONE-TOOLS-FIX (appended by FETCH-FILL-PHONE-TOOLS-REVIEW, 12-23 12:20: B1, B2, m1, m2, n1) | 12-23 12:20 | — | `claude/fetch-fill-phone-tools`: B1, B2, m1, m2, n1 of `docs/queue/FETCH-FILL-PHONE-TOOLS-REVIEW/findings.md`, one clean emulator dry run; PR 730 updated | 12-28 12:00 |
| FETCH-FILL-PHONE-TOOLS-FIX-REVIEW (appended by FETCH-FILL-PHONE-TOOLS-REVIEW, 12-23) | 12-23 12:20 | FETCH-FILL-PHONE-TOOLS-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| GATHER-READY-2 | 12-23 12:50 | — | `claude/release-gather-2` from `claude/release-v0` with `19b9465fa` merged in; the list on the ledger; draft PR | 12-28 12:00 |
| GATHER-READY-2-REVIEW | 12-23 12:50 | GATHER-READY-2 done | blind, §Reviews; not merged | 12-29 12:00 |
| WIRE-ASKS-TRIM-ONTO-GATHER | 12-23 15:00 | GATHER-READY-2 done | `claude/release-wire-asks-trim` from `claude/release-gather-2` with PR 687 merged; draft PR | 12-29 12:00 |
| WIRE-ASKS-TRIM-ONTO-GATHER-REVIEW | 12-23 15:00 | WIRE-ASKS-TRIM-ONTO-GATHER done | blind, §Reviews; not merged | 12-29 20:00 |
| PAGE-MESSAGES-TRIM-ONTO-GATHER | 12-23 15:00 | GATHER-READY-2 done | `claude/release-page-messages-trim` from `claude/release-gather-2` with PR 684 merged; draft PR | 12-29 12:00 |
| PAGE-MESSAGES-TRIM-ONTO-GATHER-REVIEW | 12-23 15:00 | PAGE-MESSAGES-TRIM-ONTO-GATHER done | blind, §Reviews; not merged | 12-29 20:00 |
| PROBE-LOOPBACK-ONTO-GATHER | 12-23 15:00 | GATHER-READY-2 done | the probe's one loopback fix on `claude/release-probe-loopback` from `claude/release-gather-2`; draft PR | 12-29 12:00 |
| PROBE-LOOPBACK-ONTO-GATHER-REVIEW | 12-23 15:00 | PROBE-LOOPBACK-ONTO-GATHER done | blind, §Reviews; not merged | 12-29 20:00 |
| STRIP-ON-DEMAND-COUNTS (appended by WIRE-ASKS-TRIM-ONTO-GATHER, 12-23) | 12-23 15:50 | — | `claude/strip-on-demand-counts` from `claude/release-gather-2`: the cause, the smallest fix; draft PR into it | 12-29 12:00 |
| STRIP-ON-DEMAND-COUNTS-REVIEW (appended by WIRE-ASKS-TRIM-ONTO-GATHER, 12-23) | 12-23 15:50 | STRIP-ON-DEMAND-COUNTS done | blind, §Reviews; not merged | 12-29 20:00 |
| RELAY-OPENING-ASK-FILL-ONLY (appended by WIRE-ASKS-TRIM-ONTO-GATHER-REVIEW, 12-23: M1, m1) | 12-23 16:00 | — | `claude/relay-opening-ask-fill-only` from `claude/release-wire-asks-trim` `c359e3427`; draft PR into it | 12-29 12:00 |
| RELAY-OPENING-ASK-FILL-ONLY-REVIEW (appended by WIRE-ASKS-TRIM-ONTO-GATHER-REVIEW, 12-23) | 12-23 16:00 | RELAY-OPENING-ASK-FILL-ONLY done | blind, §Reviews; not merged | 12-29 20:00 |
| PHONE-SITTING-3-SHEET | 12-23 13:15 | SWITCH-BEST-DESIGNS-REVIEW done, PHONE-OWED-CELLS-REVIEW done, FETCH-FILL-PHONE-TOOLS-REVIEW done, FETCH-FILL-PHONE-TOOLS-FIX-REVIEW done (added by FETCH-FILL-PHONE-TOOLS-REVIEW, 12-23), PHONE-SITTING-1-READ-REVIEW done | `docs/queue/PHONE-SITTING-3-SHEET/page.md` on the ledger | 12-28 12:00 |
| PHONE-SITTING-3-SHEET-REVIEW | 12-23 13:15 | PHONE-SITTING-3-SHEET done | blind, §Reviews | 12-29 12:00 |
| PHONE-SITTING-3-SHEET-FIX (appended by PHONE-SITTING-3-SHEET-REVIEW, 12-23 13:40: B1, B2, M1) | 12-23 13:40 | — | `docs/queue/PHONE-SITTING-3-SHEET/page.md` on the ledger, corrected in place; the reader's build row and its review appended | 12-28 12:00 |
| PHONE-SITTING-3-SHEET-FIX-REVIEW (appended by PHONE-SITTING-3-SHEET-REVIEW, 12-23) | 12-23 13:40 | PHONE-SITTING-3-SHEET-FIX done | blind, §Reviews | 12-29 12:00 |
| PHONE-ROWS-READER (appended by PHONE-SITTING-3-SHEET-FIX, 12-23 13:45: the review's M1) | 12-23 13:45 | — | `claude/phone-rows-reader` from `claude/switch-wait-first-ask`: the reader of `phone.py`'s rows, tested and mutated; draft PR into `claude/switch-wait-first-ask` | 12-28 12:00 |
| PHONE-ROWS-READER-REVIEW (appended by PHONE-SITTING-3-SHEET-FIX, 12-23) | 12-23 13:45 | PHONE-ROWS-READER done | blind, §Reviews; not merged | 12-29 12:00 |
| PHONE-ROWS-READER-FIX (appended by PHONE-ROWS-READER-REVIEW, 12-23 14:05: B1, M1) | 12-23 14:05 | — | `claude/phone-rows-reader`, PR 745 updated | 12-29 12:00 |
| PHONE-ROWS-READER-FIX-REVIEW (appended by PHONE-ROWS-READER-REVIEW, 12-23) | 12-23 14:05 | PHONE-ROWS-READER-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| PHONE-ROWS-READER-FIX-2 (appended by PHONE-ROWS-READER-FIX-REVIEW, 12-23 14:35: B1) | 12-23 14:35 | — | `claude/phone-rows-reader`, PR 745 updated | 12-29 12:00 |
| PHONE-ROWS-READER-FIX-2-REVIEW (appended by PHONE-ROWS-READER-FIX-REVIEW, 12-23) | 12-23 14:35 | PHONE-ROWS-READER-FIX-2 done | blind, §Reviews; not merged | 12-29 20:00 |
| APP-TRIALS-COMPARED | 12-23 12:50 | APP-TRIAL-REACT-NATIVE-REVIEW done, APP-TRIAL-NO-SOCKET-REVIEW done, APP-TRIAL-FLUTTER-REVIEW done, APP-TRIAL-COMPOSE-REVIEW done | `docs/app/README.md`'s table, on `claude/app-options` | 12-29 12:00 |
| APP-TRIALS-COMPARED-REVIEW | 12-23 12:50 | APP-TRIALS-COMPARED done | blind, an advocate for each option; not merged | 12-29 20:00 |
| APP-TRIALS-COMPARED-FIX | 12-23 13:40 | APP-TRIALS-COMPARED-REVIEW done | `claude/app-options`, PR 707 updated | 12-29 12:00 |
| APP-TRIALS-COMPARED-FIX-REVIEW | 12-23 13:40 | APP-TRIALS-COMPARED-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| WEB-VIEW-OWN-TRANSPORT | 12-23 12:50 | — | `claude/web-view-own-transport` from `claude/app-trial-no-socket`; page, rows; draft PR | 12-27 12:00 |
| WEB-VIEW-OWN-TRANSPORT-REVIEW (**held**: the owner, 12-23, the way cannot move a connection, so it decides nothing for the goal) | 12-23 12:50 | WEB-VIEW-OWN-TRANSPORT done | blind, §Reviews; not merged | 12-28 12:00 |
| SAFARI-HOLD-SOURCE | 12-23 12:50 | — | a section of `where-safari-holds-the-asks.md` on `claude/safari-hold-source` from `claude/safari-paint-hold`; draft PR | 12-27 12:00 |
| SAFARI-HOLD-SOURCE-REVIEW | 12-23 12:50 | SAFARI-HOLD-SOURCE done | blind, §Reviews; not merged | 12-28 12:00 |
| SAFARI-HOLD-SOURCE-FIX (appended by SAFARI-HOLD-SOURCE-REVIEW, 12-23: B1, M1, m1–m9) | 12-23 13:40 | — | `claude/safari-hold-source` (PR 742), pulled first; one pre-registered arm on `safari-hold-source.yml` | 12-28 12:00 |
| SAFARI-HOLD-SOURCE-FIX-REVIEW (appended by SAFARI-HOLD-SOURCE-REVIEW, 12-23) | 12-23 13:40 | SAFARI-HOLD-SOURCE-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| DEPLOY-FROM-ZERO | 12-23 12:50 | — | `docs/design/deploy-from-zero.md` on `claude/deploy-from-zero` from `claude/release-v0`; draft PR | 12-27 12:00 |
| DEPLOY-FROM-ZERO-REVIEW | 12-23 12:50 | DEPLOY-FROM-ZERO done | blind, an advocate for today's deployment and one for each option; not merged | 12-28 12:00 |
| DEPLOY-FROM-ZERO-FIX | 12-23 13:20 | DEPLOY-FROM-ZERO-REVIEW done | `claude/deploy-from-zero`; PR 740 updated | 12-27 20:00 |
| DEPLOY-FROM-ZERO-FIX-REVIEW | 12-23 13:20 | DEPLOY-FROM-ZERO-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| NEW-GOAL-RULE-TEST | 12-23 12:50 | — | `docs/queue/NEW-GOAL-RULE-TEST/page.md` | 12-26 12:00 |
| APPLE-VERSIONS-FLOOR | 12-23 12:50 | — | `claude/apple-versions-floor` from `claude/release-v0`; draft PR | 12-26 12:00 |
| APPLE-VERSIONS-FLOOR-REVIEW | 12-23 12:50 | APPLE-VERSIONS-FLOOR done | blind, §Reviews; not merged | 12-27 12:00 |
| DEPLOY-TWO-PROGRAMS | 12-23 13:45 | DEPLOY-FROM-ZERO-FIX done | `claude/deploy-from-zero`, PR 740 updated | 12-28 12:00 |
| DEPLOY-TWO-PROGRAMS-REVIEW | 12-23 13:45 | DEPLOY-TWO-PROGRAMS done | blind, §Reviews; not merged | 12-29 12:00 |
| ONE-CONNECTION-TRIAL | 12-23 13:45 | — | `claude/one-connection-trial` from `claude/exact-pauses-fill`; page, rows; draft PR | 12-28 12:00 |
| ONE-CONNECTION-TRIAL-REVIEW | 12-23 13:45 | ONE-CONNECTION-TRIAL done | blind, §Reviews; not merged | 12-29 12:00 |
| ONE-CONNECTION-TRIAL-FIX | 12-23 15:00 | ONE-CONNECTION-TRIAL-REVIEW done | `claude/one-connection-trial`; PR 747 updated | 12-29 12:00 |
| ONE-CONNECTION-TRIAL-FIX-REVIEW | 12-23 15:00 | ONE-CONNECTION-TRIAL-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| DISK-FILLS-FIRST-FIX (appended by DISK-FILLS-FIRST-REVIEW, 12-23 01:06: B1-B4, M1, m1-m4) | 12-23 04:00 | — | `claude/disk-fills-first`, PR 678 updated: the page, the ADR paragraph and the line doc corrected in place; B4 in `run.sh` and `summary.py` with a smoke rerun | 12-26 12:00 |
| DISK-FILLS-FIRST-FIX-REVIEW (appended by DISK-FILLS-FIRST-REVIEW, 12-23) | 12-23 04:00 | DISK-FILLS-FIRST-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| FRAMES-OVER-HTTP3-DESIGN-FIX (appended by FRAMES-OVER-HTTP3-DESIGN-REVIEW, 12-23 05:00: B1, m1-m4) | 12-23 05:00 | — | `claude/frames-over-http3-design`, PR 701 updated: the page only, nothing rerun | 12-26 20:00 |
| FRAMES-OVER-HTTP3-DESIGN-FIX-REVIEW (appended by FRAMES-OVER-HTTP3-DESIGN-REVIEW, 12-23) | 12-23 05:00 | FRAMES-OVER-HTTP3-DESIGN-FIX done | blind, §Reviews; not merged | 12-27 20:00 |
| ON-DEMAND-FROM-KEPT-FIX | 12-23 04:30 | — | `claude/on-demand-from-kept` (PR 702): the page corrected in place, then the run with *nearby* and (c) bounded on a series past the window, pre-registered; draft PR updated | 12-28 20:00 |
| ON-DEMAND-FROM-KEPT-FIX-REVIEW | 12-23 04:30 | ON-DEMAND-FROM-KEPT-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| DISK-FILLS-FIRST-FIX-2 (appended by DISK-FILLS-FIRST-FIX-REVIEW, 12-23 07:20: B1) | 12-23 07:20 | — | `claude/disk-fills-first`, PR 678 updated: §3's row-171 paragraph and one clause in §What the runs add, nothing rerun | 12-27 12:00 |
| DISK-FILLS-FIRST-FIX-2-REVIEW (appended by DISK-FILLS-FIRST-FIX-REVIEW, 12-23) | 12-23 07:20 | DISK-FILLS-FIRST-FIX-2 done | blind, §Reviews; not merged | 12-28 12:00 |
| APPLE-VERSIONS-FLOOR-FIX (appended by APPLE-VERSIONS-FLOOR, 12-23 13:30) | 12-23 13:30 | APPLE-VERSIONS-FLOOR done | `claude/apple-versions-floor-fix` from `claude/release-v0`; draft PR | 12-28 12:00 |
| APPLE-VERSIONS-FLOOR-FIX-REVIEW (appended by APPLE-VERSIONS-FLOOR, 12-23) | 12-23 13:30 | APPLE-VERSIONS-FLOOR-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| DEPLOY-TWO-PROGRAMS-FIX (appended by DEPLOY-TWO-PROGRAMS-REVIEW, 12-23 14:10: B1, M1) | 12-23 14:10 | DEPLOY-TWO-PROGRAMS-REVIEW done | `claude/deploy-from-zero`, PR 740 updated | 12-28 12:00 |
| DEPLOY-TWO-PROGRAMS-FIX-REVIEW (appended by DEPLOY-TWO-PROGRAMS-REVIEW, 12-23) | 12-23 14:10 | DEPLOY-TWO-PROGRAMS-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| DEV-IMAGE-PAINT-SETTLE-REVIEW | 12-23 15:10 | — | blind, §Reviews, of PR 748; the development images built on it | 12-24 12:00 |
| NATIVE-FIRST-VERSION | 12-23 15:10 | — | `docs/native/design.md` §First version on `claude/native-first-version` from `claude/release-v0`; draft PR | 12-26 12:00 |
| NATIVE-FIRST-VERSION-REVIEW | 12-23 15:10 | NATIVE-FIRST-VERSION done | blind, §Reviews; not merged | 12-27 12:00 |
| NATIVE-FIRST-VERSION-FIX (appended by NATIVE-FIRST-VERSION-REVIEW, 12-23 16:00: B1, M1, M2) | 12-23 16:00 | — | `claude/native-first-version`, §5 and the minors; PR 753 updated | 12-26 20:00 |
| NATIVE-FIRST-VERSION-FIX-REVIEW (appended by NATIVE-FIRST-VERSION-REVIEW, 12-23) | 12-23 16:00 | NATIVE-FIRST-VERSION-FIX done | blind, §Reviews; not merged | 12-27 20:00 |
| NATIVE-FIRST-VERSION-TRIAL | 12-23 16:30 | NATIVE-FIRST-VERSION-FIX-REVIEW done | `docs/native/evidence/first-version-trial.md` and rows on `claude/native-first-version-trial` from `claude/native-first-version`; draft PR into it | 12-29 12:00 |
| NATIVE-FIRST-VERSION-TRIAL-REVIEW | 12-23 16:30 | NATIVE-FIRST-VERSION-TRIAL done | blind, §Reviews; not merged | 12-29 23:00 |
| APP-ENGINE-AND-MESSAGES | 12-23 15:10 | — | `docs/app/evidence/ways-into-an-app.md` on `claude/app-options`, PR 707 updated | 12-26 12:00 |
| APP-ENGINE-AND-MESSAGES-REVIEW | 12-23 15:10 | APP-ENGINE-AND-MESSAGES done | blind, §Reviews; not merged | 12-27 12:00 |
| APP-ENGINE-AND-MESSAGES-FIX (appended by APP-ENGINE-AND-MESSAGES-REVIEW, 12-23 16:10: B1, M1) | 12-23 16:10 | — | `claude/app-options`, 5.3 and 5.14 and the minors; PR 707 updated | 12-27 12:00 |
| APP-ENGINE-AND-MESSAGES-FIX-REVIEW (appended by APP-ENGINE-AND-MESSAGES-REVIEW, 12-23) | 12-23 16:10 | APP-ENGINE-AND-MESSAGES-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| NATIVE-LOAD-BASELINE | 12-23 15:10 | — | `docs/server/session-cost.md` (or the page that owns it) on `claude/native-load-baseline` from `claude/release-v0`; tables, a pre-registered run; draft PR | 12-27 12:00 |
| NATIVE-LOAD-BASELINE-REVIEW | 12-23 15:10 | NATIVE-LOAD-BASELINE done | blind, §Reviews; not merged | 12-28 12:00 |
| NATIVE-FILL-CLOSE-FIX (appended by NATIVE-LOAD-BASELINE, 12-23) | 12-23 16:30 | — | `claude/native-fill-close` from `claude/release-v0`; draft PR | 12-26 12:00 |
| NATIVE-FILL-CLOSE-FIX-REVIEW (appended by NATIVE-LOAD-BASELINE, 12-23) | 12-23 16:30 | NATIVE-FILL-CLOSE-FIX done | blind, §Reviews; not merged | 12-27 12:00 |
| NATIVE-FILL-CLOSE-FIX-2 (appended by NATIVE-FILL-CLOSE-FIX-REVIEW, 12-23) | 12-23 17:45 | — | `claude/native-fill-close`, on top of `bdaa7f1a0`; PR 765 updated | 12-26 12:00 |
| NATIVE-FILL-CLOSE-FIX-2-REVIEW (appended by NATIVE-FILL-CLOSE-FIX-REVIEW, 12-23) | 12-23 17:45 | NATIVE-FILL-CLOSE-FIX-2 done | blind, §Reviews; not merged | 12-27 12:00 |
| NATIVE-LOAD-RUN (appended by NATIVE-LOAD-BASELINE, 12-23) | 12-23 16:30 | NATIVE-LOAD-BASELINE-REVIEW done, NATIVE-FILL-CLOSE-FIX-REVIEW done | `claude/native-load-run` from `claude/native-load-baseline`; driver, workflow, rows, §Results; draft PR into `claude/native-load-baseline` | 12-29 12:00 |
| NATIVE-LOAD-RUN-REVIEW (appended by NATIVE-LOAD-BASELINE, 12-23) | 12-23 16:30 | NATIVE-LOAD-RUN done | blind, §Reviews; not merged | 12-29 23:00 |
| DECISIONS-WITH-A-HOME | 12-23 15:10 | — | `docs/adr/two-programs.md`, `docs/adr/README.md`, a list in `docs/queue/DECISIONS-WITH-A-HOME/page.md`; `claude/decisions-with-a-home` from `claude/release-v0`; draft PR | 12-26 12:00 |
| DECISIONS-WITH-A-HOME-REVIEW | 12-23 15:10 | DECISIONS-WITH-A-HOME done | blind, §Reviews; not merged | 12-27 12:00 |
| DECISIONS-WITH-A-HOME-FIX (appended by DECISIONS-WITH-A-HOME, 12-23: the stale lines its table found) | 12-23 16:50 | DECISIONS-WITH-A-HOME-REVIEW done | `claude/decisions-with-a-home`, its PR updated; `docs/lines/coordination.md` on this branch | 12-28 12:00 |
| DECISIONS-WITH-A-HOME-FIX-REVIEW (appended by DECISIONS-WITH-A-HOME, 12-23) | 12-23 16:50 | DECISIONS-WITH-A-HOME-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| HOST-BY-HAND-GUIDE | 12-23 15:10 | — | `deploy/BY-HAND.md`, `.github/workflows/by-hand.yml` on `claude/host-by-hand` from `claude/deploy-from-zero`; draft PR | 12-26 12:00 |
| HOST-BY-HAND-GUIDE-REVIEW | 12-23 15:10 | HOST-BY-HAND-GUIDE done | blind, §Reviews; not merged | 12-27 12:00 |
| HOST-BY-HAND-GUIDE-FIX (appended by HOST-BY-HAND-GUIDE-REVIEW, 12-23: B1) | 12-23 16:20 | HOST-BY-HAND-GUIDE-REVIEW done | `claude/host-by-hand`, PR 758 updated | 12-27 12:00 |
| HOST-BY-HAND-GUIDE-FIX-REVIEW (appended by HOST-BY-HAND-GUIDE-REVIEW, 12-23) | 12-23 16:20 | HOST-BY-HAND-GUIDE-FIX done | blind, §Reviews; the mutants of `claude/host-by-hand-review` rerun on the fix; not merged | 12-28 12:00 |
| HOST-BY-HAND-GUIDE-FIX-2 (appended by HOST-BY-HAND-GUIDE-FIX-REVIEW, 12-23: B1, B2; n1, n2) | 12-23 17:29 | HOST-BY-HAND-GUIDE-FIX-REVIEW done | `claude/host-by-hand`, PR 758 updated | 12-27 12:00 |
| HOST-BY-HAND-GUIDE-FIX-2-REVIEW (appended by HOST-BY-HAND-GUIDE-FIX-REVIEW, 12-23) | 12-23 17:29 | HOST-BY-HAND-GUIDE-FIX-2 done | blind, §Reviews; the mutants of `claude/host-by-hand-fix-review-mutants` rerun on the fix; not merged | 12-28 12:00 |
| EXACT-ONE-DOWNLOADER-THEORY | 12-23 15:10 | ONE-CONNECTION-TRIAL-FIX done | `docs/client/evidence/one-connection-for-both-series.md` §Under the new goal, on `claude/one-connection-trial`; draft PR updated | 12-27 12:00 |
| EXACT-ONE-DOWNLOADER-THEORY-REVIEW | 12-23 15:10 | EXACT-ONE-DOWNLOADER-THEORY done | blind, §Reviews; not merged | 12-28 12:00 |
| EXACT-ONE-DOWNLOADER-THEORY-FIX | 12-23 16:30 | EXACT-ONE-DOWNLOADER-THEORY-REVIEW done | the same section on `claude/one-connection-trial`; PR 747 updated | 12-27 20:00 |
| EXACT-ONE-DOWNLOADER-THEORY-FIX-REVIEW | 12-23 16:30 | EXACT-ONE-DOWNLOADER-THEORY-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| EXACT-ONE-DOWNLOADER-TRIAL | 12-23 16:40 | ONE-DOWNLOADER-DESIGN-REVIEW done | `claude/one-downloader-trial` from `claude/one-connection-trial`; `docs/client/evidence/exact-frames-as-further-indexes.md`, rows; draft PR | 12-29 12:00 |
| EXACT-ONE-DOWNLOADER-TRIAL-REVIEW | 12-23 16:40 | EXACT-ONE-DOWNLOADER-TRIAL done | blind, §Reviews; not merged | 12-29 20:00 |
| WT-START-FIRST-SAMPLE | 12-23 15:10 | — | `docs/transport/evidence/late-quic-start.md` on `claude/wt-start-window-read`, PR 744 updated; rows | 12-26 12:00 |
| WT-START-FIRST-SAMPLE-REVIEW | 12-23 15:10 | WT-START-FIRST-SAMPLE done | blind, §Reviews; not merged | 12-27 12:00 |
| SHAPER-DROP-COUNT (appended by WT-START-FIRST-SAMPLE, 12-23: the shaper's drop count at 300 · 40 reads ~1/20 of the packets lost) | 12-23 17:20 | — | `claude/shaper-drop-count` from `claude/wt-start-window-read`: the reading, the rig's count corrected if wrong, the pages that quoted it corrected in place; draft PR | 12-27 12:00 |
| SHAPER-DROP-COUNT-REVIEW | 12-23 17:20 | SHAPER-DROP-COUNT done | blind, §Reviews; not merged | 12-28 12:00 |
| NATIVE-NEW-CONNECTION-TRANSFER-FIX (appended by NATIVE-FIRST-VERSION-TRIAL, 12-23) | 12-23 18:50 | NATIVE-FIRST-VERSION-TRIAL-REVIEW done | `claude/native-new-connection-transfer` from `claude/native-first-version-trial`; a page section, rows, the fix or why none; draft PR into it | 12-28 12:00 |
| NATIVE-NEW-CONNECTION-TRANSFER-FIX-REVIEW (appended by NATIVE-FIRST-VERSION-TRIAL, 12-23) | 12-23 18:50 | NATIVE-NEW-CONNECTION-TRANSFER-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| NATIVE-NEARBY-DEPTH (appended by NATIVE-FIRST-VERSION-TRIAL, 12-23) | 12-23 18:50 | NATIVE-NEW-CONNECTION-TRANSFER-FIX-REVIEW done | `claude/native-nearby-depth` from `claude/native-first-version-trial`; page, rows; draft PR into it | 12-29 12:00 |
| NATIVE-NEARBY-DEPTH-REVIEW (appended by NATIVE-FIRST-VERSION-TRIAL, 12-23) | 12-23 18:50 | NATIVE-NEARBY-DEPTH done | blind, §Reviews; not merged | 12-29 23:00 |
| PR-STOP-ON-LEAVE-TRIAL (appended by EXACT-ONE-DOWNLOADER-TRIAL, 12-23: E fails J1 against PR, U:§5's owed arm) | 12-23 19:30 | — | `claude/pr-stop-on-leave` from `claude/one-downloader-trial`; a page beside `exact-frames-as-further-indexes.md`, rows; draft PR into it | 12-29 12:00 |
| PR-STOP-ON-LEAVE-TRIAL-REVIEW (appended by EXACT-ONE-DOWNLOADER-TRIAL, 12-23) | 12-23 19:30 | PR-STOP-ON-LEAVE-TRIAL done | blind, §Reviews; not merged | 12-29 20:00 |
| PR-STOP-ON-LEAVE-TRIAL-FIX (appended by PR-STOP-ON-LEAVE-TRIAL-REVIEW, 12-23: B1, a pressed slice not asked again on return; M1, m1 to m4) | 12-23 21:55 | — | `claude/pr-stop-on-leave`, PR 780 updated | 12-29 12:00 |
| PR-STOP-ON-LEAVE-TRIAL-FIX-REVIEW (appended by PR-STOP-ON-LEAVE-TRIAL-REVIEW, 12-23) | 12-23 21:55 | PR-STOP-ON-LEAVE-TRIAL-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| OPENING-RUN-SENT-TWICE-FIX (appended by EXACT-ONE-DOWNLOADER-TRIAL, 12-23: the release writes a view frame twice in most LTE visits) | 12-23 19:30 | — | `claude/opening-run-sent-twice` from `claude/release-v0`; the fix, its test; draft PR into `claude/release-v0` | 12-28 12:00 |
| OPENING-RUN-SENT-TWICE-FIX-REVIEW (appended by EXACT-ONE-DOWNLOADER-TRIAL, 12-23) | 12-23 19:30 | OPENING-RUN-SENT-TWICE-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" or the fix rows | 12-29 12:00 |
| OPENING-RUN-SENT-TWICE-FIX-2 (appended by OPENING-RUN-SENT-TWICE-FIX-REVIEW, 12-23: B1, the FIX arm ran the release's whole downloader; m1) | 12-23 20:05 | OPENING-RUN-SENT-TWICE-FIX-REVIEW done | `claude/opening-run-sent-twice`; the rig rerun with the fix's hunk only, the page corrected in place, two tests; PR 774 updated | 12-28 12:00 |
| OPENING-RUN-SENT-TWICE-FIX-2-REVIEW (appended by OPENING-RUN-SENT-TWICE-FIX-REVIEW, 12-23) | 12-23 20:05 | OPENING-RUN-SENT-TWICE-FIX-2 done | blind, §Reviews; ends "ready to merge: branch, commit" or the fix rows | 12-29 12:00 |
| EXACT-ONE-DOWNLOADER-J1-TRACE (appended by EXACT-ONE-DOWNLOADER-TRIAL-REVIEW, 12-23: B1, E's J1 loss unexplained by its rows) | 12-23 19:55 | EXACT-ONE-DOWNLOADER-TRIAL-REVIEW done | `claude/one-downloader-trial`; `exact-frames-as-further-indexes.md` §J1 traced, rows; PR 771 updated | 12-29 12:00 |
| EXACT-ONE-DOWNLOADER-J1-TRACE-REVIEW (appended by EXACT-ONE-DOWNLOADER-TRIAL-REVIEW, 12-23) | 12-23 19:55 | EXACT-ONE-DOWNLOADER-J1-TRACE done | blind, §Reviews; not merged | 12-29 20:00 |
| WS-DEAD-READER-FIX (appended by NATIVE-LOAD-RUN, 12-23: P6, a vanished reader's WebSocket place held past 120 s) | 12-23 20:30 | — | `claude/ws-dead-reader` from `claude/release-v0`; draft PR into `claude/release-v0` | 12-27 12:00 |
| WS-DEAD-READER-FIX-REVIEW (appended by NATIVE-LOAD-RUN, 12-23) | 12-23 20:30 | WS-DEAD-READER-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| WS-TUNNEL-DEAD-READER-FIX (appended by WS-DEAD-READER-FIX, 12-23: behind nginx, a vanished idle reader's WebSocket place held up to `proxy_read_timeout 1h`, *theory*) | 12-23 21:15 | — | `claude/ws-tunnel-dead-reader` from `claude/release-v0`; draft PR into `claude/release-v0` | 12-28 12:00 |
| WS-TUNNEL-DEAD-READER-FIX-REVIEW (appended by WS-DEAD-READER-FIX, 12-23) | 12-23 21:15 | WS-TUNNEL-DEAD-READER-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| NATIVE-LOAD-RUN-FIX (appended by NATIVE-LOAD-RUN-REVIEW, 12-23: B1, M1) | 12-23 21:45 | — | `claude/native-load-run`, PR 777 updated | 12-27 12:00 |
| NATIVE-LOAD-RUN-FIX-REVIEW (appended by NATIVE-LOAD-RUN-REVIEW, 12-23) | 12-23 21:45 | NATIVE-LOAD-RUN-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| WS-CSP-PORT-443 (appended by REPORTS-IN-SERVER-DESIGN, 12-24: with `WT_PORT=443` the page's `connect-src` names no `:4433`, *derived*) | 12-24 01:40 | — | `claude/ws-csp-port-443`, a draft PR into `claude/release-v0` | 12-27 12:00 |
| WS-CSP-PORT-443-REVIEW (appended by REPORTS-IN-SERVER-DESIGN, 12-24) | 12-24 01:40 | WS-CSP-PORT-443 done | blind, §Reviews; not merged | 12-28 12:00 |
| WS-CSP-PORT-443-FIX (appended by WS-CSP-PORT-443-REVIEW, 12-24: B1, web's `WS_URL` in `compose.host.yml` untested) | 12-24 02:00 | — | `claude/ws-csp-port-443`, PR 791 updated | 12-28 12:00 |
| WS-CSP-PORT-443-FIX-REVIEW (appended by WS-CSP-PORT-443-REVIEW, 12-24) | 12-24 02:00 | WS-CSP-PORT-443-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| REPORTS-IN-SERVER-DESIGN-FIX (appended by REPORTS-IN-SERVER-DESIGN-REVIEW, 12-24) | 12-24 00:40 | — | `claude/reports-in-server`, §10 corrected in place, PR 783 | 12-25 12:00 |
| REPORTS-IN-SERVER-DESIGN-FIX-REVIEW (appended by REPORTS-IN-SERVER-DESIGN-REVIEW, 12-24) | 12-24 00:40 | REPORTS-IN-SERVER-DESIGN-FIX done | blind, §Reviews; not merged | 12-25 20:00 |
| WS-TUNNEL-ONE-ADDRESS (appended by REPORTS-IN-SERVER-DESIGN-FIX, 12-24: behind nginx's `/id/` tunnel every WebSocket's peer is nginx, so 16 an address caps the published deployment's WebSocket readers at 16 at once, *derived*) | 12-24 01:30 | — | `claude/ws-tunnel-one-address`, a draft PR into `claude/release-v0` | 12-28 12:00 |
| WS-TUNNEL-ONE-ADDRESS-REVIEW (appended by REPORTS-IN-SERVER-DESIGN-FIX, 12-24) | 12-24 01:30 | WS-TUNNEL-ONE-ADDRESS done | blind, §Reviews; not merged | 12-29 12:00 |
| WS-TUNNEL-ONE-ADDRESS-FIX (appended by WS-TUNNEL-ONE-ADDRESS-REVIEW, 12-24: m1 a surviving mutant, the header also counted without the flag; n1 an unlabelled bound) | 12-24 06:30 | — | `claude/ws-tunnel-one-address`, PR 792 updated | 12-29 12:00 |
| WS-TUNNEL-ONE-ADDRESS-FIX-REVIEW (appended by WS-TUNNEL-ONE-ADDRESS-REVIEW, 12-24) | 12-24 06:30 | WS-TUNNEL-ONE-ADDRESS-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| NATIVE-SHARED-SWITCH-PARTS-FIX (appended by NATIVE-SHARED-SWITCH-PARTS-REVIEW, 12-24: B1 a silent accepted session spends no try, re-dialled for ever; B2 the lab suite flaky at the change) | 12-24 01:44 | — | `claude/native-shared-switch-parts`, PR 788 updated | 12-27 12:00 |
| NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW (appended by NATIVE-SHARED-SWITCH-PARTS-REVIEW, 12-24) | 12-24 01:44 | NATIVE-SHARED-SWITCH-PARTS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| SWITCH-CLIENT-REASK-FLAKE (appended by NATIVE-SHARED-SWITCH-PARTS-FIX, 12-24: a lab test failing 3–5 of 18 runs before and after the change) | 12-24 07:40 | — | `claude/native-shared-switch-parts`, PR 788 updated | 12-28 12:00 |
| SWITCH-CLIENT-REASK-FLAKE-REVIEW (appended by NATIVE-SHARED-SWITCH-PARTS-FIX, 12-24) | 12-24 07:40 | SWITCH-CLIENT-REASK-FLAKE done | blind, §Reviews; not merged | 12-29 12:00 |
| SWITCH-CLIENT-LOADED-SILENCE (appended by SWITCH-CLIENT-REASK-FLAKE, 12-24: a lab test counting two silences under load) | 12-24 09:10 | — | `claude/native-shared-switch-parts`, PR 788 updated | 12-28 12:00 |
| SWITCH-CLIENT-LOADED-SILENCE-REVIEW (appended by SWITCH-CLIENT-REASK-FLAKE, 12-24) | 12-24 09:10 | SWITCH-CLIENT-LOADED-SILENCE done | blind, §Reviews; not merged | 12-29 12:00 |
| SWITCH-CLIENT-RECONNECT-SILENCE (appended by SWITCH-CLIENT-LOADED-SILENCE-REVIEW, 12-24: the forced reconnect test's third connection from a 300 ms silence, no relay) | 12-24 10:35 | — | `claude/native-shared-switch-parts`, PR 788 updated | 12-28 20:00 |
| SWITCH-CLIENT-RECONNECT-SILENCE-REVIEW (appended by SWITCH-CLIENT-LOADED-SILENCE-REVIEW, 12-24) | 12-24 10:35 | SWITCH-CLIENT-RECONNECT-SILENCE done | blind, §Reviews; not merged | 12-29 16:00 |
| SWITCH-CLIENT-SLOW-LINK-DROPS (appended by NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW, 12-24: the slow-link relay still drops 85–96 datagrams a run; the test failed 1 of 12 at the fix) | 12-24 08:15 | SWITCH-CLIENT-REASK-FLAKE done | `claude/native-shared-switch-parts`, PR 788 updated | 12-29 12:00 |
| SWITCH-CLIENT-SLOW-LINK-DROPS-REVIEW (appended by NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW, 12-24) | 12-24 08:15 | SWITCH-CLIENT-SLOW-LINK-DROPS done | blind, §Reviews; not merged | 12-29 18:00 |
| SWITCH-CLIENT-PORT-RACE (appended by SWITCH-CLIENT-RECONNECT-SILENCE, 12-24: the lab tests' server takes a port a probe freed; another server's certificate met) | 12-24 11:20 | SWITCH-CLIENT-RECONNECT-SILENCE done | `claude/native-shared-switch-parts`, PR 788 updated | 12-29 12:00 |
| SWITCH-CLIENT-PORT-RACE-REVIEW (appended by SWITCH-CLIENT-RECONNECT-SILENCE, 12-24) | 12-24 11:20 | SWITCH-CLIENT-PORT-RACE done | blind, §Reviews; not merged | 12-29 20:00 |
| SERVER-BOUND-ADDRESS (appended by SWITCH-CLIENT-PORT-RACE, 12-24: an in-process server cannot be bound on port 0 and its address read back, so tests probe a port and race) | 12-24 12:45 | — | `claude/server-bound-address` from `claude/release-v0`; draft PR | 12-29 12:00 |
| SERVER-BOUND-ADDRESS-REVIEW (appended by SWITCH-CLIENT-PORT-RACE, 12-24) | 12-24 12:45 | SERVER-BOUND-ADDRESS done | blind, §Reviews; not merged | 12-29 20:00 |
| SERVER-TEST-PORTS (appended by SERVER-BOUND-ADDRESS, 12-24: the server's own tests still probe a free port) | 12-24 13:40 | SERVER-BOUND-ADDRESS-REVIEW done | `claude/server-test-ports` from `claude/server-bound-address`, or from `claude/release-v0` once it is merged; draft PR | 12-29 12:00 |
| SERVER-TEST-PORTS-REVIEW (appended by SERVER-BOUND-ADDRESS, 12-24) | 12-24 13:40 | SERVER-TEST-PORTS done | blind, §Reviews; not merged | 12-29 20:00 |
| SWITCH-CLIENT-SLOW-LINK-LOADED (appended by SWITCH-CLIENT-PORT-RACE, 12-24: the slow-link test counts a change under three suites at once, §7.2's open cause) | 12-24 12:45 | SWITCH-CLIENT-PORT-RACE-REVIEW done | `claude/native-shared-switch-parts`, PR 788 updated | 12-29 12:00 |
| SWITCH-CLIENT-SLOW-LINK-LOADED-REVIEW (appended by SWITCH-CLIENT-PORT-RACE, 12-24) | 12-24 12:45 | SWITCH-CLIENT-SLOW-LINK-LOADED done | blind, §Reviews; not merged | 12-29 20:00 |
| VISIT-RECORDS-MACOS-BUILD (appended by GATHER-6-LEFT-OUT-REVIEW, 12-24: B1, the merge left a macOS build swap for a function 816 removed) | 12-24 10:58 | — | `claude/visit-records-switches`, its macOS build step green again; PR 798 updated | 12-27 12:00 |
| VISIT-RECORDS-MACOS-BUILD-REVIEW (appended by GATHER-6-LEFT-OUT-REVIEW, 12-24) | 12-24 10:58 | VISIT-RECORDS-MACOS-BUILD done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-27 20:00 |
| NATIVE-TRANSPORT-DECISION-FIX (appended by NATIVE-TRANSPORT-DECISION-REVIEW, 12-24: B1 the page kept on an iPhone is relaxed and single-threaded, its decode cost unowed; B2 noticing weighed without Android's `change` and the client's dial on it) | 12-24 20:40 | — | `claude/native-transport-decision`, `docs/app/decision.md` corrected in place, PR 823 | 12-26 20:00 |
| NATIVE-TRANSPORT-DECISION-FIX-REVIEW (appended by NATIVE-TRANSPORT-DECISION-REVIEW, 12-24) | 12-24 20:40 | NATIVE-TRANSPORT-DECISION-FIX done | blind, §Reviews; not merged | 12-27 20:00 |
| NATIVE-TRANSPORT-DECISION-FIX-2 (appended by NATIVE-TRANSPORT-DECISION-FIX-REVIEW, 12-24: B1 Android's gain past noticing is under a second by the page's own numbers, unstated, and neither outcome of the dial's timing tied to building) | 12-24 21:55 | — | `claude/native-transport-decision`, `docs/app/decision.md` corrected in place, PR 823 | 12-26 20:00 |
| NATIVE-TRANSPORT-DECISION-FIX-2-REVIEW (appended by NATIVE-TRANSPORT-DECISION-FIX-REVIEW, 12-24) | 12-24 21:55 | NATIVE-TRANSPORT-DECISION-FIX-2 done | blind, §Reviews; not merged | 12-27 20:00 |
| ASK-DEPTH-BY-LINK (appended by MESSAGES-BY-METRICS, 12-24: at `askDepth` 4 the link idles on small frames, 0.47 of 20 Mbit/s at 50 kB and 150 ms, derived; the ADR's D_min not built in the browser) | 12-24 21:30 | MESSAGES-BY-METRICS-REVIEW done | `claude/ask-depth-by-link` from `claude/release-v0`; draft PR | 12-28 12:00 |
| ASK-DEPTH-BY-LINK-REVIEW (appended by MESSAGES-BY-METRICS, 12-24) | 12-24 21:30 | ASK-DEPTH-BY-LINK done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-28 20:00 |
| ASK-DEPTH-BY-LINK-FIX (appended by ASK-DEPTH-BY-LINK, 12-24: on 2.1 MB frames the depth reached 16, the server's bound, where the formula gives 4; the idle ask's trip 3.5 s, the arrival gaps 42–1660 ms, measured) | 12-24 23:00 | ASK-DEPTH-BY-LINK done | `claude/ask-depth-by-link`; draft PR's branch | 12-28 20:00 |
| ASK-DEPTH-BY-LINK-FIX-REVIEW (appended by ASK-DEPTH-BY-LINK, 12-24) | 12-24 23:00 | ASK-DEPTH-BY-LINK-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 12:00 |
| MESSAGES-BY-METRICS-FIX (appended by MESSAGES-BY-METRICS-REVIEW, 12-24: B1 the hold-free observable is `stopped()`, already awaited in `link.rs`; B2 the step wait unscored; B3 the cap conflated with the refill threshold, 1 998 entries at 2 000 frames) | 12-24 21:15 | — | `claude/messages-by-metrics`, PR 826 into `claude/ideal-protocol`; a page only, no product code | 12-27 12:00 |
| MESSAGES-BY-METRICS-FIX-REVIEW (appended by MESSAGES-BY-METRICS-REVIEW, 12-24) | 12-24 21:15 | MESSAGES-BY-METRICS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| MESSAGES-BY-METRICS-FIX-2 (appended by MESSAGES-BY-METRICS-FIX-REVIEW, 12-24) | 12-24 22:45 | MESSAGES-BY-METRICS-FIX-REVIEW done | `docs/design/protocol-metrics.md` only, on `claude/messages-by-metrics`; not merged | 12-28 12:00 |
| MESSAGES-BY-METRICS-FIX-2-REVIEW (appended by MESSAGES-BY-METRICS-FIX-REVIEW, 12-24) | 12-24 22:45 | MESSAGES-BY-METRICS-FIX-2 done | blind, §Reviews; not merged | 12-28 20:00 |
| MESSAGES-BY-METRICS-FIX-3 (appended by MESSAGES-BY-METRICS-FIX-2-REVIEW, 12-24: B1 §6's page loop sends no want when a frame is owed again, so a still reader stalls into the WebSocket) | 12-24 23:55 | MESSAGES-BY-METRICS-FIX-2-REVIEW done | `docs/design/protocol-metrics.md` only, on `claude/messages-by-metrics`; not merged | 12-28 20:00 |
| MESSAGES-BY-METRICS-FIX-3-REVIEW (appended by MESSAGES-BY-METRICS-FIX-2-REVIEW, 12-24) | 12-24 23:55 | MESSAGES-BY-METRICS-FIX-3 done | blind, §Reviews; not merged | 12-29 12:00 |
| ZERO-RTT-AT-OPEN (appended by ZERO-RTT-ARM-REVIEW, 12-24: decision §3 omits 0-RTT with an address token at the open, one `R` for any frame, theory) | 12-24 21:24 | NATIVE-TRANSPORT-DECISION-FIX-REVIEW done | `claude/native-transport-decision`, `docs/app/decision.md` §3 and its table row corrected in place, PR 823 updated | 12-28 12:00 |
| ZERO-RTT-AT-OPEN-REVIEW (appended by ZERO-RTT-ARM-REVIEW, 12-24) | 12-24 21:24 | ZERO-RTT-AT-OPEN done | blind, §Reviews; not merged | 12-28 20:00 |
| PACE-IN-FOURS (appended by MESSAGES-LIST-OR-RANGES, 12-24: today's messages unheld land frames in fours on r150; the code read says one by one) | 12-24 22:30 | — | `claude/pace-in-fours` from `claude/messages-by-metrics` `dbcd9ef18`, a dated section of `docs/transport/evidence/want-on-the-wire.md`, a draft PR into `claude/messages-by-metrics`; its fix row and review if the cause is ours | 12-28 12:00 |
| PACE-IN-FOURS-REVIEW (appended by MESSAGES-LIST-OR-RANGES, 12-24) | 12-24 22:30 | PACE-IN-FOURS done | blind, §Reviews; not merged | 12-28 20:00 |
| PACE-IN-FOURS-CONTROLLER (appended by PACE-IN-FOURS, 12-25: the fours fell short of their bound; the reader's frame shares the link under `bbr`'s drops) | 12-25 00:53 | — | `claude/pace-in-fours-controller` from `claude/pace-in-fours` `f626ee558`, a dated section of `docs/transport/evidence/want-on-the-wire.md`, a draft PR into `claude/pace-in-fours` | 12-29 12:00 |
| PACE-IN-FOURS-CONTROLLER-REVIEW (appended by PACE-IN-FOURS, 12-25) | 12-25 00:53 | PACE-IN-FOURS-CONTROLLER done | blind, §Reviews; not merged | 12-29 20:00 |
| IOS-PAGE-THREADS-RUN (appended by IOS-PAGE-THREADS, 12-24: which iOS WebKit isolates the app's page, and whether a loopback page or socket keeps both) | 12-24 23:50 | IOS-PAGE-THREADS-REVIEW done | `claude/ios-page-threads-run` from `claude/ios-page-threads`, a dated section of `docs/native/evidence/ios-shell.md`, a draft PR into `claude/ios-page-threads` | 12-28 20:00 |
| IOS-PAGE-THREADS-RUN-REVIEW (appended by IOS-PAGE-THREADS, 12-24) | 12-24 23:50 | IOS-PAGE-THREADS-RUN done | blind, §Reviews; not merged | 12-29 18:00 |
| ASK-AHEAD-TEST-TIMING (appended by EXACT-OWN-FILE-DIAL-FIX, 12-24: a series-server test fails at its boundary on `5ada02cb4` too) | 12-24 23:20 | — | `claude/ask-ahead-test-timing` from `claude/exact-own-file`, draft PR into it | 12-29 12:00 |
| ASK-AHEAD-TEST-TIMING-REVIEW (appended by EXACT-OWN-FILE-DIAL-FIX, 12-24) | 12-24 23:20 | ASK-AHEAD-TEST-TIMING done | blind, §Reviews; not merged | 12-29 20:00 |
| IOS-PAGE-THREADS-FIX (**held**: LEFTOVERS-CENSUS, 12-25, found no product use of threads on one frame (`docs/lab-only-in-the-product.md` §3 on `claude/leftovers-census`): not run unless the owner asks for a threaded decoder) (appended by IOS-PAGE-THREADS-REVIEW, 12-24: W3 ruled out without a hard constraint; a text carrier exists) | 12-24 23:20 | IOS-PAGE-THREADS-REVIEW done | `claude/ios-page-threads-fix` from `claude/ios-page-threads` `73dbc3542`, a draft PR into `claude/ios-page-threads` | 12-27 12:00 |
| IOS-PAGE-THREADS-FIX-REVIEW (**held**: LEFTOVERS-CENSUS, 12-25, found no product use of threads on one frame (`docs/lab-only-in-the-product.md` §3 on `claude/leftovers-census`): not run unless the owner asks for a threaded decoder) (appended by IOS-PAGE-THREADS-REVIEW, 12-24) | 12-24 23:20 | IOS-PAGE-THREADS-FIX done | blind, §Reviews; not merged | 12-28 12:00 |
| GATE-ON-RELEASE-PRS (the coordinating session, 12-25: the gate runs on every PR into the release branch, so nobody copies a branch to start it) | 12-25 00:45 | — | `claude/gate-on-release-prs` from `claude/release-v0`, a draft PR into it | 12-26 12:00 |
| GATE-ON-RELEASE-PRS-REVIEW | 12-25 00:45 | GATE-ON-RELEASE-PRS done | blind, §Reviews; not merged | 12-29 12:00 |
| LEFTOVERS-CENSUS (the coordinating session, 12-25: threads on one frame, and what else the product carries that only the lab ever used) | 12-25 00:45 | — | `claude/leftovers-census` from `claude/release-v0`, a page and a draft PR into it | 12-26 20:00 |
| LEFTOVERS-CENSUS-REVIEW | 12-25 00:45 | LEFTOVERS-CENSUS done | blind, §Reviews; not merged | 12-29 12:00 |
| LEFTOVERS-CENSUS-FIX (appended by LEFTOVERS-CENSUS-REVIEW, 12-25 01:45: B1, B2, M1; m1-m3) | 12-25 01:45 | — | `claude/leftovers-census`, PR 851 updated; SIMPLIFY-NOW steps 4–5 corrected in this file | 12-27 12:00 |
| LEFTOVERS-CENSUS-FIX-REVIEW (appended by LEFTOVERS-CENSUS-REVIEW, 12-25) | 12-25 01:45 | LEFTOVERS-CENSUS-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-ROUTES-WITHOUT-LINK (the coordinating session, 12-25: the app routes that need no link inside the app, first in priority) | 12-25 00:45 | — | `claude/app-routes-without-link` from `claude/app-options` with `claude/native-transport-decision`, `claude/app-resources-theory` and `claude/app-features-by-route` merged in; `docs/app/evidence/routes-without-a-link.md`, a draft PR into `claude/app-options` | 12-26 20:00 |
| APP-ROUTES-WITHOUT-LINK-REVIEW | 12-25 00:45 | APP-ROUTES-WITHOUT-LINK done | blind, §Reviews; not merged | 12-29 12:00 |
| APP-ROUTES-WITHOUT-LINK-FIX (APP-ROUTES-WITHOUT-LINK-REVIEW, 12-25: B1 to B4, m1 to m3) | 12-25 01:20 | — | `claude/app-routes-without-link`, PR 848 updated | 12-27 12:00 |
| APP-ROUTES-WITHOUT-LINK-FIX-REVIEW | 12-25 01:20 | APP-ROUTES-WITHOUT-LINK-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| WEBVIEW-FETCH-FILL-CELL (appended by APP-ROUTES-WITHOUT-LINK-FIX, 12-25: B2, the sitting's HTTP/3 fetch cell re-specified on the product's lab HTTP/3 path in a WebView) | 12-25 02:45 | — | `claude/webview-fetch-fill-cell` from `claude/fetch-fill-phone-tools` with `claude/app-shell-probe` merged; the cell's section in `docs/transport/evidence/frames-over-http3.md`, one emulator dry run; a draft PR into `claude/fetch-fill-phone-tools` | 12-28 12:00 |
| WEBVIEW-FETCH-FILL-CELL-REVIEW | 12-25 02:45 | WEBVIEW-FETCH-FILL-CELL done | blind, §Reviews; not merged | 12-29 12:00 |
| REDIAL-ON-NETWORK-RETURN (appended by WEBVIEW-FETCH-FILL-CELL, 12-25: the re-dial's sleep deaf to a network's arrival) | 12-25 05:40 | — | `claude/redial-on-network-return` from `claude/release-v0`: the wake, its test, the web view cell's dry run rerun on it; a draft PR into `claude/release-v0` | 12-28 12:00 |
| REDIAL-ON-NETWORK-RETURN-REVIEW | 12-25 05:40 | REDIAL-ON-NETWORK-RETURN done | blind, §Reviews; not merged | 12-29 12:00 |
| ZERO-RTT-SERVER-COST (the coordinating session, 12-25: the three server changes, built once on a branch, so the decision rests on their real size) | 12-25 00:45 | — | `claude/zero-rtt-server-cost` from `claude/release-v0`, never merged by itself; a draft PR into it | 12-27 12:00 |
| ZERO-RTT-SERVER-COST-REVIEW | 12-25 00:45 | ZERO-RTT-SERVER-COST done | blind, §Reviews; not merged | 12-29 12:00 |
| LIST-UNHELD-TRIAL (the coordinating session, 12-25: the ordered list with nothing held back, against today's messages at their best) | 12-25 00:45 | — | `claude/list-unheld-trial` from `claude/messages-by-metrics`, lab code and rows, a draft PR into it | 12-28 12:00 |
| LIST-UNHELD-TRIAL-REVIEW | 12-25 00:45 | LIST-UNHELD-TRIAL done | blind, §Reviews; not merged | 12-29 12:00 |
| LIST-UNHELD-TRIAL-FIX (appended by LIST-UNHELD-TRIAL-REVIEW, 12-25: B1, m1) | 12-25 04:45 | — | `claude/list-unheld-trial`, PR 856 updated | 12-28 12:00 |
| LIST-UNHELD-TRIAL-FIX-REVIEW | 12-25 04:45 | LIST-UNHELD-TRIAL-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| CODE-THE-PRODUCT-RUNS (the coordinating session, 12-25: what the product's code really runs, by coverage and not by search; and every removal already found and never done) | 12-25 01:20 | — | `claude/code-the-product-runs` from `claude/release-v0` with `claude/leftovers-census` merged in; a page, a draft PR into `claude/release-v0` | 12-27 12:00 |
| CODE-THE-PRODUCT-RUNS-REVIEW | 12-25 01:20 | CODE-THE-PRODUCT-RUNS done | blind, §Reviews; not merged | 12-31 12:00 |
| CODE-THE-PRODUCT-RUNS-FIX (appended by CODE-THE-PRODUCT-RUNS-REVIEW, 12-25: B1, B2, M1–M3; m1–m3) | 12-25 03:43 | — | `claude/code-the-product-runs`, PR 858 updated | 12-28 12:00 |
| CODE-THE-PRODUCT-RUNS-FIX-REVIEW | 12-25 03:43 | CODE-THE-PRODUCT-RUNS-FIX done | blind, §Reviews; not merged | 12-29 12:00 |
| LAB-FLAGS-OWNED (**held**: the owner's yes; appended by CODE-THE-PRODUCT-RUNS, 12-25: server flags nobody sets) | 12-25 03:30 | CODE-THE-PRODUCT-RUNS-REVIEW done | `claude/code-the-product-runs`'s tip, a new branch, a draft PR into `claude/release-v0` | 12-31 12:00 |
| LAB-FLAGS-OWNED-REVIEW (**held** with it) | 12-25 03:30 | LAB-FLAGS-OWNED done | blind, §Reviews; not merged | 12-31 20:00 |
| UNCALLED-CODE (**held**: the owner's yes; appended by CODE-THE-PRODUCT-RUNS, 12-25) | 12-25 03:30 | CODE-THE-PRODUCT-RUNS-REVIEW done | a new branch from `claude/release-v0`, a draft PR into it | 12-31 12:00 |
| UNCALLED-CODE-REVIEW (**held** with it) | 12-25 03:30 | UNCALLED-CODE done | blind, §Reviews; not merged | 12-31 20:00 |
| PAGE-NATIVE-CHANNELS (the coordinating session, 12-25: every way our page and a native part can talk, and the form where no picture crosses) | 12-25 01:20 | — | `claude/page-native-channels` from `claude/app-routes-without-link`; a section of its page, a draft PR into it | 12-26 20:00 |
| PAGE-NATIVE-CHANNELS-REVIEW | 12-25 01:20 | PAGE-NATIVE-CHANNELS done | blind, §Reviews; not merged | 12-31 12:00 |
| PAGE-NATIVE-CHANNELS-FIX (PAGE-NATIVE-CHANNELS-REVIEW, 12-25: B1 the iOS order moved under §7.5, B2 channels the table lacks) | 12-25 03:10 | — | `claude/page-native-channels`, PR 853 | 12-28 12:00 |
| PAGE-NATIVE-CHANNELS-FIX-REVIEW | 12-25 03:10 | PAGE-NATIVE-CHANNELS-FIX done | blind, §Reviews; not merged | 12-31 12:00 |
| PAINT-UNDER-PAGE-ANDROID (PAGE-NATIVE-CHANNELS, 12-25: the page's controls over the app's paint on Android, behaviour) | 12-25 01:24 | PAGE-NATIVE-CHANNELS done | `claude/paint-under-page-android` from `claude/app-trial-paint-under-page`; a CI job on the emulator; a draft PR into it | 12-29 20:00 |
| PAINT-UNDER-PAGE-ANDROID-REVIEW | 12-25 01:24 | PAINT-UNDER-PAGE-ANDROID done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 23:00 |
| DOWNLOADER-FINAL-CHECK (the coordinating session, 12-25: one downloader with the lossless frames in their own file, brought to the release as the only way) | 12-25 01:20 | ASK-AHEAD-TEST-TIMING-REVIEW done, EXACT-OWN-FILE-REDIAL-TEST-REVIEW done | `claude/one-downloader` from `claude/release-v0`, a draft PR into it; the owner's word of 12-25: merged if the final check is fine | 12-28 12:00 |
| DOWNLOADER-FINAL-CHECK-REVIEW | 12-25 01:20 | DOWNLOADER-FINAL-CHECK done | blind, §Reviews; not merged | 12-31 12:00 |
| DOWNLOADER-STEP-TIE (appended by DOWNLOADER-FINAL-CHECK, 12-25: the step not shown a tie at 12 rounds) | 12-25 04:40 | — | `claude/one-downloader`, PR 861 updated: the step's verdict on its evidence page, rows | 12-28 12:00 |
| DOWNLOADER-STEP-TIE-REVIEW (appended by DOWNLOADER-FINAL-CHECK, 12-25) | 12-25 04:40 | DOWNLOADER-STEP-TIE done | blind, §Reviews; ends "ready to merge: claude/one-downloader, commit" or fix rows | 12-29 12:00 |
| DOWNLOADER-REMNANTS-FIX (appended by DOWNLOADER-FINAL-CHECK-REVIEW, 12-25: the old way's pieces left on `claude/one-downloader`) | 12-25 05:10 | DOWNLOADER-STEP-TIE done | `claude/one-downloader`, PR 861 updated | 12-29 12:00 |
| DOWNLOADER-REMNANTS-FIX-REVIEW (appended by DOWNLOADER-FINAL-CHECK-REVIEW, 12-25) | 12-25 05:10 | DOWNLOADER-REMNANTS-FIX done | blind, §Reviews; ends "ready to merge: claude/one-downloader, commit" or fix rows | 12-30 12:00 |
| WANTED-LIST-IN-PRODUCT (the coordinating session, 12-25: the ordered list as the product's message, if its trial holds) | 12-25 01:20 | LIST-UNHELD-TRIAL-REVIEW done | `claude/wanted-list` from `claude/release-v0`, a draft PR into it; the owner's word of 12-25: merged if the final check is fine | 12-30 12:00 |
| WANTED-LIST-IN-PRODUCT-REVIEW | 12-25 01:20 | WANTED-LIST-IN-PRODUCT done | blind, §Reviews; not merged | 12-31 12:00 |
| ASK-DEPTH-BELOW-FOUR (appended by WANTED-LIST-IN-PRODUCT-REVIEW, 12-25: the trial's halved jump came at depth 2 on 2.15 MB frames; PR 839 never goes below 4, so builds none of it, read from its code and rows) | 12-25 05:30 | ASK-DEPTH-BY-LINK-FIX-2 done | `claude/ask-depth-below-four` from `claude/ask-depth-by-link`, a draft PR into it | 12-29 12:00 |
| ASK-DEPTH-BELOW-FOUR-REVIEW (appended by WANTED-LIST-IN-PRODUCT-REVIEW, 12-25) | 12-25 05:30 | ASK-DEPTH-BELOW-FOUR done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 20:00 |
| ASK-DEPTH-BELOW-FOUR-FIX (appended by ASK-DEPTH-BELOW-FOUR-REVIEW, 12-25: B1, the floor admitted on margins four rounds do not settle; m1, m2) | 12-25 08:00 | — | `claude/ask-depth-below-four` (rig `claude/ask-depth-below-four-metrics`), PR 874 | 12-29 12:00 |
| ASK-DEPTH-BELOW-FOUR-FIX-REVIEW (appended by ASK-DEPTH-BELOW-FOUR-REVIEW, 12-25) | 12-25 08:00 | ASK-DEPTH-BELOW-FOUR-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 20:00 |
| RELEASE-GATHER-7 (the coordinating session, 12-25: the reviewed changes that wait, on one branch with one gate, for one yes) | 12-25 01:20 | — | `claude/release-gather-7` from `claude/release-v0`, a draft PR into it | 12-26 20:00 |
| RELEASE-GATHER-7-REVIEW | 12-25 01:20 | RELEASE-GATHER-7 done | blind, §Reviews; not merged | 12-31 12:00 |
| RELEASE-GATHER-7-FIX (appended by RELEASE-GATHER-7-REVIEW, 12-25) | 12-25 03:30 | REPORT-ASKS-AGAIN-REVIEW done | `claude/release-gather-7`, PR 854 | 12-29 12:00 |
| RELEASE-GATHER-7-FIX-REVIEW | 12-25 03:30 | RELEASE-GATHER-7-FIX done | blind, §Reviews; not merged | 12-29 20:00 |
| FILL-NOT-ASKED-AGAIN-FLAKE (appended by GATE-ON-RELEASE-PRS, 12-25: `ask-during-fill` red once on the release's code, green on its rerun) | 12-25 01:30 | — | `claude/fill-not-asked-again-flake` from `claude/release-v0`, a draft PR into it | 12-29 12:00 |
| FILL-NOT-ASKED-AGAIN-FLAKE-REVIEW (appended by GATE-ON-RELEASE-PRS, 12-25) | 12-25 01:30 | FILL-NOT-ASKED-AGAIN-FLAKE done | blind, §Reviews; not merged | 12-31 12:00 |
| ASK-DEPTH-BY-LINK-FIX-2 (appended by ASK-DEPTH-BY-LINK-FIX-REVIEW, 12-25: `askDepth()` is `NaN` when the trip and four gaps read 0, and a want then gets no asks, measured on a 1 ms clock) | 12-25 01:50 | ASK-DEPTH-BY-LINK-FIX-REVIEW done | `claude/ask-depth-by-link`; draft PR's branch | 12-28 20:00 |
| ASK-DEPTH-BY-LINK-FIX-2-REVIEW (appended by ASK-DEPTH-BY-LINK-FIX-REVIEW, 12-25) | 12-25 01:50 | ASK-DEPTH-BY-LINK-FIX-2 done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 20:00 |
| RELEASE-REQUIRES-GATE (**the owner's**: a repository setting no session can make; appended by GATE-ON-RELEASE-PRS-REVIEW, 12-25: `claude/release-v0` has no required check, so a PR into it merges with its gate red, pending, skipped by `[skip ci]` or absent) | 12-25 02:40 | PR 793 merged | the owner, in the repository's rules | 12-31 12:00 |
| RELEASE-REQUIRES-GATE-REVIEW (appended by GATE-ON-RELEASE-PRS-REVIEW, 12-25) | 12-25 02:40 | RELEASE-REQUIRES-GATE done | blind, §Reviews; reads the rulesets; not merged | 12-31 20:00 |
| ZERO-RTT-SERVER-COST-FIX (appended by ZERO-RTT-SERVER-COST-REVIEW, 12-25: the early-data gate fails open when the handshake ends uncompleted, and its test gates only the first message; the page's scope, the ticket store's reach, the owed cell) | 12-25 02:45 | — | `claude/zero-rtt-server-cost`, PR 857 updated; never merged by itself | 12-28 12:00 |
| ZERO-RTT-SERVER-COST-FIX-REVIEW (appended by ZERO-RTT-SERVER-COST-REVIEW, 12-25) | 12-25 02:45 | ZERO-RTT-SERVER-COST-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| CHANNELS-NATIVE-CODE (the coordinating session, 12-25: inside a native app, every way between the app's language, our core and the screen) | 12-25 02:50 | — | `claude/channels-native-code` from `claude/page-native-channels`; one evidence page, a draft PR into it | 12-27 12:00 |
| CHANNELS-CROSS-PLATFORM (the coordinating session, 12-25: every channel in the frameworks that write one app for both phones) | 12-25 02:50 | — | `claude/channels-cross-platform` from `claude/page-native-channels`; one evidence page, a draft PR into it | 12-27 12:00 |
| CHANNELS-ENGINE-WITHOUT-WEB (the coordinating session, 12-25: our page's logic in a script engine with no web view) | 12-25 02:50 | — | `claude/channels-engine-without-web` from `claude/page-native-channels`; one evidence page, a draft PR into it | 12-27 12:00 |
| APP-ROUTES-WIDE-SEARCH (the coordinating session, 12-25: the app routes nobody here has listed yet) | 12-25 02:50 | — | `claude/app-routes-wide-search` from `claude/page-native-channels`; one evidence page, a draft PR into it | 12-27 12:00 |
| CHANNELS-PORT-TO-WORKER (the coordinating session, 12-25: does a native part reach our worker without the page's main thread; a run on the emulator and the simulators) | 12-25 02:50 | PAGE-NATIVE-CHANNELS done | `claude/channels-port-to-worker` from `claude/page-native-channels`; a CI job and one evidence page, a draft PR into it | 12-28 12:00 |
| CHANNELS-PORT-TO-WORKER-REVIEW | 12-25 02:50 | CHANNELS-PORT-TO-WORKER done | blind, §Reviews; not merged | 12-30 12:00 |
| CHANNELS-PORT-TO-WORKER-FIX (appended by CHANNELS-PORT-TO-WORKER-REVIEW, 12-25: the iOS way left untried, a loopback WebSocket from our worker; an unreported iOS run) | 12-25 07:08 | — | `claude/channels-port-to-worker`, PR 870; a CI run and the page's iOS half | 12-29 20:00 |
| CHANNELS-PORT-TO-WORKER-FIX-REVIEW (appended by CHANNELS-PORT-TO-WORKER-REVIEW, 12-25) | 12-25 07:08 | CHANNELS-PORT-TO-WORKER-FIX done | blind, §Reviews; not merged | 12-29 23:00 |
| CHANNELS-DESKTOP (the coordinating session, 12-25: the same question for computers) | 12-25 06:20 | WEEK-RESET done | `claude/channels-desktop` from `claude/page-native-channels`; one evidence page, a draft PR into it | 12-31 12:00 |
| CHANNELS-JOINED (the coordinating session, 12-25: one table, every route by every channel, and what it changes in the order of the routes) | 12-25 02:50 | CHANNELS-NATIVE-CODE done, CHANNELS-CROSS-PLATFORM done, CHANNELS-ENGINE-WITHOUT-WEB done, APP-ROUTES-WIDE-SEARCH done | `claude/channels-joined` from `claude/page-native-channels`, the four branches merged in; a draft PR into it | 12-31 12:00 |
| CHANNELS-JOINED-REVIEW | 12-25 02:50 | CHANNELS-JOINED done | blind, §Reviews; it also opens the sources of the four pages, which have no review of their own; not merged | 12-31 12:00 |
| CHANNELS-JOINED-FIX (appended by CHANNELS-JOINED-REVIEW, 12-25: Valdi's and Skip's native-view handover documented, UniFFI's JNA cost misquoted, a UI-thread contract missed) | 12-25 06:37 | — | `claude/channels-joined`, PR 868 | 12-31 12:00 |
| CHANNELS-JOINED-FIX-REVIEW | 12-25 06:37 | CHANNELS-JOINED-FIX done | blind, §Reviews; not merged | 12-31 20:00 |
| WHAT-STAYS-LIST (the coordinating session, 12-25: every place the product keeps more than one way, for the owner to say what stays) | 12-25 02:50 | CODE-THE-PRODUCT-RUNS done | `docs/queue/what-stays-list.md` on this branch | 12-26 12:00 |
| OPEN-PRS-NOTHING-LOST-1 (the coordinating session, 12-25: open PRs from 600 up: is anything important parked and forgotten) | 12-25 02:50 | — | `docs/queue/OPEN-PRS-NOTHING-LOST-1/table.md` on this branch | 12-26 20:00 |
| RELEASE-GATHER-8 (appended by OPEN-PRS-NOTHING-LOST-1, 12-25: three reviewed changes a reader gains from, in no batch) | 12-25 07:10 | — | `claude/release-gather-8` from `claude/release-v0`, a draft PR into it | 12-28 12:00 |
| RELEASE-GATHER-8-REVIEW (appended by OPEN-PRS-NOTHING-LOST-1, 12-25) | 12-25 07:10 | RELEASE-GATHER-8 done | blind, §Reviews; ends "ready to merge: branch, commit"; not merged | 12-29 20:00 |
| OPEN-PRS-NOTHING-LOST-2 (the coordinating session, 12-25: the same, PRs 400 to 599) | 12-25 06:20 | WEEK-RESET done | `docs/queue/OPEN-PRS-NOTHING-LOST-2/table.md` on this branch | 12-31 12:00 |
| OPEN-PRS-NOTHING-LOST-3 (the coordinating session, 12-25: the same, PRs below 400) | 12-25 06:20 | WEEK-RESET done | `docs/queue/OPEN-PRS-NOTHING-LOST-3/table.md` on this branch | 12-31 12:00 |
| CODE-NOT-RUN-IS-TESTED (the coordinating session, 12-25: the product lines no reader's run reached: does a test reach each) | 12-25 06:20 | WEEK-RESET done, CODE-THE-PRODUCT-RUNS-REVIEW done, CODE-THE-PRODUCT-RUNS-FIX done (added by CODE-THE-PRODUCT-RUNS-REVIEW, 12-25: B1) | `claude/code-not-run-is-tested` from `claude/release-v0`, a draft PR into it | 12-31 12:00 |
| CODE-NOT-RUN-IS-TESTED-REVIEW | 12-25 06:20 | CODE-NOT-RUN-IS-TESTED done | blind, §Reviews; not merged | 12-31 12:00 |
| PAGE-FAILURES-SHOWN (appended by CODE-NOT-RUN-IS-TESTED, 12-25: what the page shows when something fails is in no test) | 12-25 13:45 | — | `claude/page-failures-shown` from `claude/release-v0`, a draft PR into it | 12-31 12:00 |
| PAGE-FAILURES-SHOWN-REVIEW | 12-25 13:45 | PAGE-FAILURES-SHOWN done | blind, §Reviews; not merged | 12-31 12:00 |
| APP-DOCS-GATHER (the app-routes session, 12-25: the app's pages have never reached the release) | 12-25 13:30 | — | `claude/app-docs-gather` from `claude/release-v0`: the reviewed app branches in one; a draft PR into it | 12-28 12:00 |
| APP-DOCS-GATHER-REVIEW | 12-25 13:30 | APP-DOCS-GATHER done | blind, §Reviews; ends "ready to merge: branch, commit"; not merged | 12-28 20:00 |
| APP-DOCS-GATHER-FIX (appended by APP-DOCS-GATHER-REVIEW, 12-25: B1 the gate's personal-path step red on the merged tree; m1 PR 877 lists 838 as replaced) | 12-25 14:00 | APP-DOCS-GATHER-REVIEW done | `claude/app-docs-gather`, PR 877 updated | 12-28 12:00 |
| APP-DOCS-GATHER-FIX-REVIEW (appended by APP-DOCS-GATHER-REVIEW, 12-25) | 12-25 14:00 | APP-DOCS-GATHER-FIX done | blind, §Reviews; ends "ready to merge: branch, commit"; not merged | 12-28 20:00 |
| ARM-DECODE-SIMD (the app-routes session, 12-25: exact decoding in an app with no web page, on Arm) | 12-25 13:30 | — | `claude/arm-decode-simd` from `claude/release-v0`; a CI job on Arm Linux and Apple silicon and one evidence page; a draft PR into it | 12-28 20:00 |
| ARM-DECODE-SIMD-REVIEW | 12-25 13:30 | ARM-DECODE-SIMD done | blind, §Reviews; not merged | 12-29 12:00 |
| ARM-DECODE-SIMD-FIX (appended by ARM-DECODE-SIMD-REVIEW, 12-25: B1 the verdict against the pre-registered table on M1; M1, M2; m1 to m3) | 12-25 14:35 | — | `claude/arm-decode-simd-review`, a commit on its draft PR 884 into `claude/arm-decode-simd` | 12-28 20:00 |
| ARM-DECODE-SIMD-FIX-REVIEW | 12-25 14:35 | ARM-DECODE-SIMD-FIX done | blind, §Reviews; ends "ready to merge: branch, commit"; not merged | 12-29 12:00 |
| PLAN-PARITY-RUST (the app-routes session, 12-25: does the Rust client's plan ask and show what the browser's does) | 12-25 13:30 | — | `claude/plan-parity-rust` from `claude/release-v0`; a test rig over both plans and one evidence page; a draft PR into it | 12-28 20:00 |
| PLAN-PARITY-RUST-REVIEW | 12-25 13:30 | PLAN-PARITY-RUST done | blind, §Reviews; not merged | 12-29 12:00 |
| PLAN-PARITY-RUST-FIX (appended by PLAN-PARITY-RUST-REVIEW, 12-25: B1 a loss longer than one dial, T8 wrong; m1 to m4) | 12-25 14:15 | — | `claude/plan-parity-rust-review`, a commit on its draft PR into `claude/plan-parity-rust` | 12-28 20:00 |
| PLAN-PARITY-RUST-FIX-REVIEW | 12-25 14:15 | PLAN-PARITY-RUST-FIX done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 12:00 |
| VIEWER-CELLS-SWITCH-TEST (appended by PLAN-PARITY-RUST-FIX-REVIEW, 12-25: a lab test red 6 of 6 at PR 880's tip, 4 of 6 on the release, by its rounding) | 12-25 14:42 | — | `claude/viewer-cells-switch-test` from `claude/release-v0`; one test line; a draft PR into `claude/release-v0` | 12-28 20:00 |
| VIEWER-CELLS-SWITCH-TEST-REVIEW | 12-25 14:42 | VIEWER-CELLS-SWITCH-TEST done | blind, §Reviews; ends "ready to merge: branch, commit" | 12-29 12:00 |
| VALDI-OUR-VIEW (the app-routes session, 12-25: can a view our GPU painter draws sit in a Valdi screen, and in a Skip one) | 12-25 13:30 | — | `claude/valdi-our-view` from `claude/channels-joined`; a section of `routes-wide-search.md`; a draft PR into it | 12-28 12:00 |
| VALDI-OUR-VIEW-REVIEW | 12-25 13:30 | VALDI-OUR-VIEW done | blind, §Reviews; not merged | 12-28 20:00 |
| VALDI-OUR-VIEW-FIX (appended by VALDI-OUR-VIEW-REVIEW, 12-25: B1, M1, M2) | 12-25 14:05 | — | `claude/valdi-our-view`; PR 878 updated | 12-28 12:00 |
| VALDI-OUR-VIEW-FIX-REVIEW | 12-25 14:05 | VALDI-OUR-VIEW-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| IPHONE-BY-THE-MINUTE (the app-routes session, 12-25: a real iPhone without owning one) | 12-25 13:30 | — | `claude/iphone-by-the-minute` from `claude/channels-joined`; one evidence page; a draft PR into it | 12-27 20:00 |
| IPHONE-BY-THE-MINUTE-REVIEW | 12-25 13:30 | IPHONE-BY-THE-MINUTE done | blind, §Reviews; not merged | 12-28 12:00 |
| IPHONE-BY-THE-MINUTE-FIX (appended by IPHONE-BY-THE-MINUTE-REVIEW, 12-25: B1, B2, B3, M1–M5) | 12-25 14:35 | — | `claude/iphone-by-the-minute`, the page corrected in place; PR 881 updated | 12-28 12:00 |
| IPHONE-BY-THE-MINUTE-FIX-REVIEW | 12-25 14:35 | IPHONE-BY-THE-MINUTE-FIX done | blind, §Reviews; not merged | 12-28 20:00 |
| IPHONE-CELL-KIT (the app-routes session, 12-25: the iPhone cell, ready to run on any iPhone) | 12-25 13:30 | IPHONE-BY-THE-MINUTE-REVIEW done | `claude/iphone-cell-kit` from `claude/app-shell-phone-cell`; the protocol, the app and its reader, run on the simulator; a draft PR into it | 12-29 12:00 |
| IPHONE-CELL-KIT-REVIEW | 12-25 13:30 | IPHONE-CELL-KIT done | blind, §Reviews; not merged | 12-29 20:00 |
| SWIFT-SCREENS-TRIAL (the app-routes session, 12-25: the iPhone's screens in Swift over our core, against the Compose trial) | 12-25 13:30 | — | `claude/swift-screens-trial` from `claude/release-v0`; `lab/swift-app/`, a CI job on the simulators and one evidence page; a draft PR into it | 12-29 12:00 |
| SWIFT-SCREENS-TRIAL-REVIEW | 12-25 13:30 | SWIFT-SCREENS-TRIAL done | blind, §Reviews; not merged | 12-29 20:00 |
| CHANNELS-DESKTOP-REVIEW | 12-25 13:45 | CHANNELS-DESKTOP done | blind, §Reviews; PR 875, not merged | 12-28 12:00 |
| CHANNELS-DESKTOP-FIX (appended by CHANNELS-DESKTOP-REVIEW, 12-25: B1 Electron's no copy needs context isolation off too, B2 "Tauri alone" drops its qualifier; m1-m4) | 12-25 14:15 | — | `claude/channels-desktop`, a commit on PR 875 | 12-28 12:00 |
| CHANNELS-DESKTOP-FIX-REVIEW | 12-25 14:15 | CHANNELS-DESKTOP-FIX done | blind, §Reviews; PR 875, not merged | 12-28 20:00 |
| APP-ORDER-AGAIN (the app-routes session, 12-25: the order of the app routes with everything of the 25th in, one page for the owner) | 12-25 13:30 | APP-DOCS-GATHER-REVIEW done, ARM-DECODE-SIMD-REVIEW done, PLAN-PARITY-RUST-REVIEW done, VALDI-OUR-VIEW-REVIEW done, VALDI-OUR-VIEW-FIX-REVIEW done, IPHONE-BY-THE-MINUTE-REVIEW done, SWIFT-SCREENS-TRIAL-REVIEW done, CHANNELS-DESKTOP-REVIEW done, RUST-ONLY-HOW-FAR-REVIEW done, FEATURES-NATIVE-ROUTES-REVIEW done, UNDER-PAGE-WHOLE-REVIEW done, NATIVE-GAIN-ANDROID-REVIEW done | `claude/app-order-again` from `claude/app-docs-gather`, the branches of those rows merged in; a draft PR into it | 12-29 20:00 |
| APP-ORDER-AGAIN-REVIEW | 12-25 13:30 | APP-ORDER-AGAIN done | blind, §Reviews; not merged | 12-29 23:00 |
| RELEASE-GATHER-7-ON-TIP (the coordinating session, 12-25: PR 854 brought onto the release that now holds PR 873; six files conflict) | 12-25 14:05 | RELEASE-GATHER-7-FIX done | `claude/release-gather-7`, PR 854 | 12-26 20:00 |
| RELEASE-GATHER-7-ON-TIP-REVIEW | 12-25 14:05 | RELEASE-GATHER-7-ON-TIP done | blind, §Reviews; ends "ready to merge: branch, commit"; the coordinating session merges on the owner's standing yes | 12-27 12:00 |
| ZERO-RTT-GATED (the coordinating session, 12-25: PR 857's full gate, which never ran, and what is left to make it correct) | 12-25 14:05 | — | `claude/zero-rtt-server-cost`, PR 857 | 12-26 20:00 |
| ZERO-RTT-GATED-REVIEW | 12-25 14:05 | ZERO-RTT-GATED done | blind, §Reviews; not merged | 12-27 12:00 |
| LIST-BOUNDED-THEORY (the coordinating session, 12-25: why the list lost its trial, what in that trial was the list's and what was not, and the fair one written down) | 12-25 14:05 | — | `claude/list-bounded` from `claude/list-unheld-trial` with `claude/pace-in-fours-controller` and `claude/ask-depth-by-link` merged in; a draft PR into `claude/messages-by-metrics` | 12-27 12:00 |
| LIST-BOUNDED-THEORY-REVIEW | 12-25 14:05 | LIST-BOUNDED-THEORY done | blind, §Reviews; not merged | 12-28 12:00 |
| LIST-BOUNDED-TRIAL (the coordinating session, 12-25: the list with a small bound on what the server has begun, against the messages we ship) | 12-25 14:05 | LIST-BOUNDED-THEORY-REVIEW done | `claude/list-bounded`, lab code and rows | 12-29 20:00 |
| LIST-BOUNDED-TRIAL-REVIEW | 12-25 14:05 | LIST-BOUNDED-TRIAL done | blind, §Reviews; not merged | 12-30 12:00 |
| RELEASE-GATHER-9 (the coordinating session, 12-25: the next batch: PRs 839, 858, 872) | 12-25 14:05 | RELEASE-GATHER-7-ON-TIP-REVIEW done | `claude/release-gather-9`, a draft PR into `claude/release-v0` | 12-28 12:00 |
| RELEASE-GATHER-9-REVIEW | 12-25 14:05 | RELEASE-GATHER-9 done | blind, §Reviews; ends "ready to merge: branch, commit"; not merged | 12-29 12:00 |
| BROWSER-NOTICE (the coordinating session, 12-25: the owner: say on the page that Chromium browsers are the recommended ones) | 12-25 14:05 | — | `claude/browser-notice` from `claude/release-v0`, a draft PR into it | 12-27 12:00 |
| BROWSER-NOTICE-REVIEW | 12-25 14:05 | BROWSER-NOTICE done | blind, §Reviews; not merged | 12-28 12:00 |
| ENGINE-FIXES-FOR-THE-APP (the coordinating session, 12-25: which Safari and WebKit fixes an app on iOS or macOS would need, and which only a browser reader would) | 12-25 14:05 | — | `docs/queue/ENGINE-FIXES-FOR-THE-APP/page.md` on this branch; the one run, if needed, on `claude/engine-fixes-for-the-app` | 12-27 20:00 |
| ENGINE-FIXES-FOR-THE-APP-REVIEW | 12-25 14:05 | ENGINE-FIXES-FOR-THE-APP done | blind, §Reviews; not merged | 12-28 20:00 |
| SHELL-SERVER-AT-LAUNCH (the app-routes session, 12-25: evening A's A5 cannot be built on the laptop) | 12-25 14:00 | — | `claude/app-shell-phone-cell`, PR 844: the fallback form's APK told its server when it starts; the kit rebuilt in CI, its dry run on the emulator | 12-28 12:00 |
| SHELL-SERVER-AT-LAUNCH-REVIEW | 12-25 14:00 | SHELL-SERVER-AT-LAUNCH done | blind, §Reviews; not merged | 12-28 20:00 |
| PAGE-FAILURES-SHOWN-FIX (appended by PAGE-FAILURES-SHOWN, 12-25: five things a reader reads wrong when something fails) | 12-25 15:30 | PAGE-FAILURES-SHOWN done | `claude/page-failures-shown-fix` from `claude/page-failures-shown`, a draft PR into `claude/release-v0` carrying both | 12-31 12:00 |
| PAGE-FAILURES-SHOWN-FIX-REVIEW | 12-25 15:30 | PAGE-FAILURES-SHOWN-FIX done | blind, §Reviews; not merged | 12-31 12:00 |
| RUST-ONLY-HOW-FAR (the app-routes session, 12-25, the owner's question: can the app be Rust completely) | 12-25 14:50 | — | `claude/rust-only-how-far` from `claude/channels-joined`; one evidence page; a draft PR into it | 12-27 20:00 |
| RUST-ONLY-HOW-FAR-REVIEW | 12-25 14:50 | RUST-ONLY-HOW-FAR done | blind, §Reviews; not merged | 12-29 20:00 |
| RUST-APP-TRIAL (the app-routes session, 12-25: our Rust window on both phones, never run there) | 12-25 14:50 | — | `claude/rust-app-trial` from `claude/release-v0`; `lab/rust-app/`, a CI job on the emulator and the simulator, one evidence page; a draft PR into it | 12-28 12:00 |
| RUST-APP-TRIAL-REVIEW | 12-25 14:50 | RUST-APP-TRIAL done | blind, §Reviews; not merged | 12-29 20:00 |
| UNDER-PAGE-WHOLE (the app-routes session, 12-25: the whole route where our page keeps only its controls) | 12-25 14:50 | — | `claude/under-page-whole` from `claude/paint-under-page-android`; a CI job on the emulator and the simulator, one evidence page; a draft PR into it | 12-28 20:00 |
| UNDER-PAGE-WHOLE-REVIEW | 12-25 14:50 | UNDER-PAGE-WHOLE done | blind, §Reviews; not merged | 12-29 20:00 |
| UNDER-PAGE-PHONE-KIT (the app-routes session, 12-25: the paint under our page, made ready for the S23) | 12-25 14:52 | — | `claude/under-page-phone-kit` from `claude/paint-under-page-android`; a CI kit, the page's phone plan; a draft PR into it | 12-27 20:00 |
| UNDER-PAGE-PHONE-KIT-REVIEW | 12-25 14:52 | UNDER-PAGE-PHONE-KIT done | blind, §Reviews; not merged | 12-28 12:00 |
| NATIVE-GAIN-ANDROID (the app-routes session, 12-25: what our own transport still gains on Android over today's page) | 12-25 14:50 | — | `claude/native-gain-android` from `claude/release-v0`; an emulator cell and one evidence page; a draft PR into it | 12-28 20:00 |
| NATIVE-GAIN-ANDROID-REVIEW | 12-25 14:50 | NATIVE-GAIN-ANDROID done | blind, §Reviews; not merged | 12-29 20:00 |
| NATIVE-CHANGE-ON-APPLE (the app-routes session, 12-25: our own transport across a network change on Apple's system, never run) | 12-25 14:50 | — | `claude/native-change-on-apple` from `claude/release-v0`; a CI job on the macOS runners and one evidence page; a draft PR into it | 12-28 20:00 |
| NATIVE-CHANGE-ON-APPLE-REVIEW | 12-25 14:50 | NATIVE-CHANGE-ON-APPLE done | blind, §Reviews; not merged | 12-29 20:00 |
| FEATURES-NATIVE-ROUTES (the app-routes session, 12-25: every feature we have or want, in every route with our own transport) | 12-25 14:50 | — | `claude/features-native-routes` from `claude/app-features-by-route`; one evidence page; a draft PR into it | 12-28 12:00 |
| FEATURES-NATIVE-ROUTES-REVIEW | 12-25 14:50 | FEATURES-NATIVE-ROUTES done | blind, §Reviews; not merged | 12-29 20:00 |
| VALDI-TRIAL (the app-routes session, 12-25: our painter in a Valdi screen, behaviour only) | 12-25 14:50 | VALDI-OUR-VIEW-FIX-REVIEW done | `claude/valdi-trial` from `claude/valdi-our-view`; `lab/valdi-app/`, a CI job, one evidence page; a draft PR into it | 12-29 12:00 |
| VALDI-TRIAL-REVIEW | 12-25 14:50 | VALDI-TRIAL done | blind, §Reviews; not merged | 12-29 20:00 |

## The phone: one sitting

The phone is not used piecemeal: every cell that needs one waits for a single complete sitting, run when all of these are ready.

| cell | ready when |
| --- | --- |
| the browser's switch, `network-change.md` §7, measurements 1 to 4 | SWITCH-DRIVER-FROM-READY-FIX-REVIEW, SWITCH-ARMS-ADVOCATES and SWITCH-ARMS-FIXES-REVIEW done; the build is the commit LAB-TOOLS-GATHER-REVIEW passes, plus the driver's and PR 602's |
| native reconnect against native migration, `native-migration.md` §5.3 | NATIVE-SWITCH-PHONE-HARNESS-FIX-REVIEW done |
| the app-shell probe and the local links (`app-shell-options.md` §9.4 and the restated protocol) | ready at `claude/app-shell-probe` `349dd3fed` |
| the viewer cells on both hosts | ready at `claude/phone-viewer-driver` `a684cfa5a` |
| HTTP/3 fetch across a switch | the owner's decision, after EMULATOR-SWITCH-ORDER: with stock nginx it is expected to read `died` at every switch |
| the fill by HTTP/3 `GET` in the app's web view, K-e against K-f (`frames-over-http3.md` §The phone cell in the app's web view) | reviewed at `claude/webview-fetch-fill-cell` `87936ec45` (WEBVIEW-FETCH-FILL-CELL-REVIEW, 12-25); runs after REDIAL-ON-NETWORK-RETURN-REVIEW done, on its build; needs the host's certificate chaining to a public root |
| the loss mix on a radio (T1), HTJ2K decode per frame, frame memory shared against transferred | PHONE-DECODE-MEMORY-PROTOCOL-FIX-REVIEW done (its review's B1, 12-22); the loss mix rides on the server's rows of the cells above |

*Derived from the protocols, nothing run:* measurements 1 to 3 at least 75 min, the fill about 20, the native arms about 3 h, the local links about 25
min: about 5 h before the viewer cells, checks and reruns. PHONE-SITTING-PLAN fixes the order and where it may be cut in two.

## Briefs

### LAB-TOOLS-GATHER

*Plan.* Decided: one branch holds every reviewed lab tool, so each later run names one build. From the release's tip, merge
`--no-ff`, each at its last reviewed commit: `claude/migration-docs-review` `45954012a` (PR 592), then PR 583
`claude/network-change-split-tools` `41066cd87`, PR 590 `claude/phone-split-driver` `c31d7bc7e`, PR 591 `claude/phone-viewer-driver`
`a684cfa5a`, PR 586 `claude/h3-phone-cell` `8e88798cf`, PR 585 `claude/native-migration-cli` `3687932f5`, PR 584
`claude/app-shell-probe` `349dd3fed`. PR 590 must end with PR 583's re-dial budget (`56f32614f`) in the page it runs. Verify each
commit against its review's status file first; a mismatch is named and the reviewed commit taken.
Both sides kept in every conflict. Push also as `claude/release-lab-tools` for CI's gate and read that run.
*Checked by:* each tool's own tests run here, listed; nothing outside `lab/`, `docs/`, `scripts/gate.sh` and PR 592's files changes.

### SWITCH-DRIVER-FROM-READY

*Plan.* Decided: `network-change.md` §7 (`claude/network-change-theory` `059adb62b`) times each switch from the page's ready and shifts it
per round; `lab/session-survival/switches.py` times from finding the tab, one list for every round. From `claude/lab-tools`: time from
ready, a per-round offset from the seed as §7 fixes it, both written in each row; say in §7 which clock `t_ip` is read from
(SPLIT-RUN-PROTOCOL-FIX-2-REVIEW m2) and name the page's build. §7 also
says nothing of `mobile_data_always_on`, which the native arms flip: fix its value there, read and written before each cell. Nothing else changes. *Checked by:* tests with a fake device where the
page is ready late; mutants (time from the tab; one offset for all rounds) killed; a dry run in headless Chromium.

### SWITCH-DRIVER-FROM-READY-FIX

*Plan.* Appended by SWITCH-DRIVER-FROM-READY-REVIEW (B1, `docs/queue/SWITCH-DRIVER-FROM-READY-REVIEW/findings.md`). Decided: §7's
void re-run ("with the void round's `o_r`") must be runnable by the driver, so the build need not change mid-sitting. Simplest:
`switches.py --offsets MS[,MS...]`, one per round, refused with `--seed`, written as `offset_ms` as now; a void is re-run as its own
invocation `--order <arm> --offsets <o_r>` before round r+1, the command named in the README and §7's void paragraph. Optional,
each its own commit: m1 (drop the unreachable `max(0, ...)`), m2 (`--mobile-data-always-on` required without `--simulate`).
Nothing else changes. *Checked by:* a test that the given offsets reach `one_round` and the rows; a mutant (the list ignored) killed;
the 34 existing tests still pass.

### SWITCH-ARMS-ADVOCATES

*Plan.* `network-change.md` §7 wants an advocate for each of `change=redial`, `change=recycle` and `follow=failure` before any round. Three
readings, one per option, each arguing only for its option from the code at PR 583 `41066cd87`: is it at its best form, what would make
it lose for a reason that is not its idea, the smallest fix. This session wrote none of them. A fix is a page query or a change to that
option alone, on `claude/switch-arms-fixes` from `claude/lab-tools` when that exists, with its test; no fix needed is a valid
result, argued. A code fix appends its own review row.

### SWITCH-ARMS-FIXES-REVIEW

*Plan.* Appended by SWITCH-ARMS-ADVOCATES (2026-12-22): draft PR 602, `claude/switch-arms-fixes` `ecd39bce5` (and its line-doc commit)
into `claude/lab-tools`; the argument is `docs/queue/SWITCH-ARMS-ADVOCATES/page.md`. Decided: each fix changes one option alone
(`change=` acts only when `navigator.connection.type` moves to a type other than `none`, every event where the type is unknown;
`follow=failure`'s read not awaited). Check, blind (§Reviews): the page's three faults read against the code at `41066cd87`; the four
mutants redone; `O` and `follow=always` unchanged; nothing outside `client/transport/downloader.js`, its test and the line doc; the
simpler form looked for; the gate's first step run if the container can build the WASM client, else said. Ends "ready to merge:
`claude/switch-arms-fixes`, commit" (the merge into `claude/lab-tools` is the phone sitting's build) or the fix rows.

### NATIVE-SWITCH-PHONE-HARNESS

*Plan.* `native-migration.md` §5.3 (`claude/native-migration-theory`) cannot run: `lab/switch-client/` has the client and its loopback cells,
and nothing sets or checks `mobile_data_always_on`, sends a Wi-Fi command, binds a socket by `android_setsocknetwork`, runs the four
conditions in seeded blocks, or times the fill's switch at the middle frame's first byte. Build exactly those, on `claude/lab-tools`,
reusing `lab/devices/phone_net.py`; the phone's settings are restored on every exit. If a command-line program under `adb shell`
cannot do one of them, say so with the source and what the protocol loses; do not replace it silently. *Checked by:* a fake adb; the
binary cross-compiled for `aarch64-linux-android`; in an emulator if EMULATOR-PILOT has passed.

### NATIVE-SWITCH-PHONE-HARNESS-FIX

*Plan.* Appended by NATIVE-SWITCH-PHONE-HARNESS-REVIEW (2026-12-22): on `claude/native-switch-harness`, PR 615, from
`docs/queue/NATIVE-SWITCH-PHONE-HARNESS-REVIEW/findings.md`:
* **B1**, simplest first: the client writes a `cpu` row each second, its own user+system time since the last row
  (`getrusage(RUSAGE_SELF)`), on the rows' clock, so §5.3's "claims nothing from a second above 50 % of one core" can be
  applied; a host test holds the rows. Polling `/proc/<pid>/stat` over adb only if the client cannot.
* **m1** `svc wifi enable` after every cycle; **m2** a cycle whose Wi-Fi did not come back is skipped with a row, not run;
  **m3** a fake adb whose cellular lags the setting, and all three bound arms' flags asserted; **m5** `next()`'s choice and
  the mark's mask as pure functions with a host test. m4 is PHONE-SITTING-PLAN's to state; nothing else.
Checked by: each new test fails on `cf055bf29` and on a named mutant; `cargo test -p switch-client` and `phone_test.py`;
the diff touches only those lines, the README and the line doc.

### NATIVE-SWITCH-PHONE-HARNESS-FIX-REVIEW

Blind, §Reviews: B1, m1 to m3 and m5 closed, the mutants redone, nothing else changed; ends "ready to merge: branch,
commit" or fix rows.

### EMULATOR-PILOT

*Question.* Does Chrome (or Chromium, or the WebView, said which) in an Android emulator on a CI runner react to a Wi-Fi to mobile
switch as the phone did? *Decides:* whether EMULATOR-SWITCH-ORDER and LOCAL-LINK-ANDROID-EMULATOR may rest on it.
*Plan.* Pre-registered pass, all of: (1) the emulator has Wi-Fi and mobile data as two networks with two addresses, read from `dumpsys connectivity`; (2) Wi-Fi off by `svc wifi disable` moves the default to mobile, and
back; (3) the lab page's WebTransport session **dies and is re-dialled once at every switch**, as the phone's did in 8 of 8 rounds
on 2026-12-21 (`docs/phone-rows/raw/2026-12-21/phone-network/a-migration/`), in at least 10 switches each way; (4) the browser's
version and the certificate route it needed are recorded. Fail any: say which, stop, and the two rows that need it end "not run".
A server on the runner may see one address for both networks (the emulator's NAT): find out and say what that hides.
*Rules out:* any claim on time.

### EMULATOR-PILOT-FIX

*Appended by EMULATOR-PILOT-REVIEW (B1, m1 to m3: `docs/queue/EMULATOR-PILOT-REVIEW/findings.md`).* *Decides:* whether check 3's
fail is the emulator's or the pilot's build, so EMULATOR-SWITCH-ORDER runs on the emulator or ends "not run".
*Plan.* (1) Correct the page in place: name the three differences from the phone's run (Chrome 133 against the phone's 158; 30 s
rounds against the phone protocol's 60 s, the mobile session watched about 10.7 s after Wi-Fi's return; `mobile_data_always_on`
unread) in its Limits and in "Why the return differs"; the "unchanged, as on the phone" sentence says the pace. (2) Pre-register,
pushed before it runs, one re-check run as a dated section: the phone's pace (`--pace <60000 / frames>`), `settings get global
mobile_data_always_on` and the cellular network's id read before the rounds and after each round, and the newest Chrome or Chromium
that installs on an x86_64 image from a sourced build (name it; none newer than 133: say so and keep 133); 10 rounds, check 3 read
as before; whether to change `mobile_data_always_on` is decided on the page before the run, with its reason. (3) m1 to m3: commit
the masked connectivity dumps, say what `distinct_ipv4` rests on, the job fails on an empty `handover.jsonl`. (4) The verdict
rewritten with its scope; misses reported, not rerun. *Rules out:* any claim on time.

### EMULATOR-SWITCH-ORDER

*Needs a pass.* If EMULATOR-PILOT-REVIEW says the pilot failed, end `done`: "not run, the pilot failed".
*Questions, each with its decision.* (1) Does `change` (or `online`) reach the page before `transport.closed`? Before: dialling on the
event can pay, and the phone measures how much. After or never: `change=redial` cannot win on Wi-Fi lost. (2) When Wi-Fi returns
while mobile lives, does a session dialled on the event leave over Wi-Fi while the old session still answers? Yes: connect first, then
let go, is buildable in the page. (3) Does a page's HTTP/3 `fetch` with a response in progress survive the switch, on a server that
accepts a moved connection (name it; stock nginx is expected to refuse)? No: HTTP/3 `fetch` has no
advantage here and its phone cell is dropped. Yes: it stays a candidate. *Checked by:* 20 switches each way per question; the order of
events per switch, not their times; Chromium's source at that version quoted beside each answer.

### NATIVE-SWITCH-EMULATED

*Plan.* Run `native-migration.md` §5.2 (`claude/native-migration-theory`) as written, with its interventions I1 to I4 first, using
`lab/switch-client/` at PR 585 `3687932f5` in network namespaces. First close what the head-to-head's last review owes
(`docs/queue/`, the last MIGRATING-CLIENT protocol review: one major, two minors) where it touches this run. *Decides:* whether each
arm does what the theory says (moves, re-dials, starts its window again), so the phone's sitting spends its rounds on time and not on
finding a broken arm. The waits are a check of the formulas only.

### NATIVE-SWITCH-EMULATED-FIX

*Plan.* Close B1 and M1 of `docs/queue/NATIVE-SWITCH-EMULATED-REVIEW/findings.md`, and m1 to m5, on
`claude/native-switch-emulated` (PR 613). *Decided*: D1 on Wi-Fi appears is make-before-break, as *NM* §4 times it.
*Options, simplest first*: (a) in `lab/switch-client/`, D1 keeps the old connection until its owed answers are whole
(or it fails), asks new frames on the new one, then closes the old; a test of the order (old answers finish after the
dial, the close after them), mutated; (b) if (a) cannot be built in the client without changing what D1 does on Wi-Fi
lost, the page strikes §5.3's make-before-break decision for the phone and says why. *Rerun*: the four Wi-Fi-appears
cells, all four arms interleaved as written, by the same workflow, captures kept (headers only); the Wi-Fi-lost cells
stand (D1 there is unchanged; show it by the diff). The page corrected in place (§2 of `docs/adr/disk-access.md` is
the model): the arms table, the verdict, M1's scoping (a client with no keep-alive; what the phone run does with C0's
fill), m1 to m5, the plain prose. If the phone harness (`claude/native-switch-harness`) carries the same D1, name it in
the result for its own row. *Checked by*: the new test failing on 45d4b9475's D1; D1's `closed conn=0` after its owed
`last_byte` rows in every rerun Wi-Fi-appears run.

### NATIVE-SWITCH-EMULATED-FIX-REVIEW

*Plan.* Blind, §Reviews: B1, M1 and m1 to m5 closed as the findings ask; the new test rerun and mutated; the
Wi-Fi-appears rows recounted from the raw rows; nothing else changed. End "ready to merge: branch, commit" or blocked
for the owner (second round).

### FILL-CUT-COST

*Decides:* whether to build the continuation of a half-received frame (design candidate F). A cut in a download loses the frame in
flight and asks it again. *Plan.* Existing client and server, no product change; namespaces, 10 and 50 Mbit/s, 40 and 80 ms; frames of
about 30, 260 and 1 000 KB; the link cut at a seeded moment. Measure the bytes received twice and the time from the re-dial to the first
whole frame, against the arithmetic of `network-change.md` §4. *Rule, fixed now:* resuming by offset is worth a design only if it would save a
median of more than 100 ms on a frame size the product really serves; otherwise the candidate is closed.

### PORT-CHANGE-IPV6

*Decides:* whether PR 589 is complete. It keeps a connection's speed when only the client's port changes, tested on one machine over
IPv4. *Plan.* Test the same change, and a true address change (which must reset), on the server's default dual-stack socket with an IPv4
client seen as `::ffff:`, and with an IPv6 client. Cloud containers have no IPv6: check IPv6 inside a namespace first, else a CI
runner. A failure is fixed with its failing test first, on this row's branch.

### LOCAL-LINK-ANDROID-EMULATOR

*Needs a pass* of the pilot's points 1 and 4 only (no switch is used here). *Decides:* whether a page inside an Android app can run the current client
(cross-origin isolation, threads) and which of the three links to the native part work: loopback WebSocket, a scheme the app answers, a
message channel. *Plan.* Build `lab/devices/app-shell-probe/` at `claude/app-shell-probe` `349dd3fed` and run every functional check of
`app-shell-options.md` §9.4 and of the restated local-link protocol; close LOCAL-LINK-PROBE-FIX-REVIEW's m1 (the smoke passes with
shifted or null times) first. Every answer beside its prediction. Speeds stay the phone's.

### LOCAL-LINK-ANDROID-EMULATOR-FIX

*Appended by LOCAL-LINK-ANDROID-EMULATOR-REVIEW (B1; M1, n1 to n3: `docs/queue/LOCAL-LINK-ANDROID-EMULATOR-REVIEW/findings.md`).*
*Decides:* whether PR 618 can merge with a green gate. *Plan.* (1) B1: `scripts/check_personal_paths.sh` exits 1 on
`.github/workflows/android-emulator-app-shell.yml` lines 27 and 28 (`/home/runner/...`). Simplest first: drop both variables if the
runner's defaults find the AVD; else write them from `$HOME` to `$GITHUB_ENV` in a step. Checked: the script exits 0; the push
runs the workflow once more, and that run must reach the stock arm's first row (it shows the AVD found); its rows are a later run,
not the counted one, and are not committed over it. (2) n1 to n3 in the page, in place. M1 is the coordinator's (the phone
sitting's line, a row for the buttons): not here. *Rules out:* any change to a check, a row or the verdict.

### LOCAL-LINK-ANDROID-EMULATOR-FIX-REVIEW

Blind, §Reviews: B1 closed (the script's exit on the new tip and on `40105b1a1`), the extra run's rows not substituted, nothing
else changed; ends "ready to merge: branch, commit" or, a second round past, `blocked` for the owner.

### LOCAL-LINK-IOS-SIMULATOR

*Decides:* whether the same design can exist on iOS. *Plan.* Checks i1, i1b, i1c, i2 to i5 of `app-shell-options.md` §9.4, never built because
they need a Mac: the smallest WKWebView app, on a macOS runner's simulator. Theory first: from Apple's documentation, which of these
answers a simulator can give and which only a device can (say it per check, quoted). *Not claimed:* speed, memory limits, background
behaviour, any network change.

### RELAY-HOP-COST

*Decides:* whether the design "page in an app over a native network part" (candidate A) costs the download anything against the page's own
session. *Theory on file:* `docs/native/evidence/local-link-cost.md` (PR 597): none of the links binds on the measured network.
*Plan.* The simplest relay that could work, in `lab/`: a local process that holds the server session and serves the page over a
loopback WebSocket, copying bytes, no cache. The product's page and the relay's page interleaved in headless Chromium over an
emulated link (50 and 200 Mbit/s, 40 ms, loss 0 and 1 %), a whole series, an ask, and the first frame. *Rule, fixed now:* the relay loses if its
median fill is more than 5 % slower, or an ask more than 10 ms, beyond the pairs' 95 % interval. A phone's CPU is slower: say what this
machine cannot show. No product code changes.

### RELAY-HOP-COST-FIX

*Plan.* Decides: whether PR 611 can carry its result unchanged in verdict but correct in its claims. From
`docs/queue/RELAY-HOP-COST-REVIEW/findings.md`, on `claude/relay-hop-cost`:
* **B1**, simplest first: correct the first-frame claim in place (Results bullet, verdict, plain words, the prediction), as
  `docs/adr/disk-access.md` §2 does: the direct arm ran without the product's opening ask, which `docs/WIRE.md` §The raw QUIC
  mapping's table says removes that round trip; with the product's dial theory predicts a tie; not measured here. A rerun with the
  opening ask in both arms only if a measured first frame is wanted, then pre-registered as a dated section first.
* **B2**: the two unresolved paths `scripts/check_links.py` reports (`lab/loopback-relay/README.md:5`, `docs/lines/native.md:36`).
* **m1 to m4** as the findings word them; nothing else.
Checked by: the gate green on CI at the pushed commit; the diff touches only those lines.

### RELAY-HOP-COST-FIX-REVIEW

Blind, §Reviews: B1, B2 and m1 to m4 closed, nothing else changed, CI's gate green; ends "ready to merge: branch, commit" or fix rows.

### HTJ2K-TRANSPORTS-PROTOCOL

*Read first, and repeat nothing on file:* `docs/transport/evidence/h3-fetch.md` §8.1 and `docs/queue/H3-HOST-RUN-FIX.md` (HTTP/3 `fetch`
against WebTransport on a real link: large fills within a few per cent, short transfers faster on HTTP/3), H3-ASK-FILL-RERUN, `wire.md` §1
*Timed since* (WebSocket on two profiles), `transport/design.md`. *Decides:* whether the WebTransport server earns its place over a standard HTTP server for the exact
frames, and on which links. *Plan.* The codec fixed (HTJ2K, stored bytes); WebTransport, WebSocket, HTTP/2 and HTTP/3 `fetch`, each at its best and argued so;
the cells nobody has: loss of 1 and 3 %, random and in bursts, at mobile round trips, a fill, a jump during a fill, the
wait between frames at p99. The metric, the noise rule, the rounds and the verdict's rule fixed on the page. The same congestion
controller on every arm, or its difference named as the thing measured. State first which published result would make a cell needless.

### HTJ2K-TRANSPORTS-PROTOCOL-FIX

*Plan.* Decides nothing new: the page passes its review. Read `docs/queue/HTJ2K-TRANSPORTS-PROTOCOL-REVIEW/findings.md`; amend
`docs/transport/evidence/exact-frames-under-loss.md` in place for B1 (a TUN-plane drop log owed by the build, or another run-length
check), B2 (relay seeded per visit, or a pilot check with mutant that WT and WT′ drop different packets), B3 (a timed-out visit
counts against its arm, never `VOID`), B4 (outcome B split by arm, each with its conditions), then m1-m8. Docs only; the amended
commit is the one the run cites. By a session that wrote neither the page nor its review.

### HTJ2K-TRANSPORTS-PROTOCOL-FIX-REVIEW

Blind, §Reviews: each of B1-B4 closed and m1-m8 handled, nothing else changed. Ends "ready to run: branch, commit" or fix rows.

### HTJ2K-TRANSPORTS-RUN

Run the reviewed protocol as written, by a session that wrote neither it nor its review. Interventions first; every cell against its
prediction; the saturation point of the machine stated.

### HTJ2K-TRANSPORTS-RUN-FIX

*Plan.* Decides nothing new, no rerun: the run's page passes its review. Read `docs/queue/HTJ2K-TRANSPORTS-RUN-REVIEW/findings.md`
and amend on `claude/htj2k-transports` (PR 603), from the rows as committed:
* **B1**: §11 reports the server→client queue overflow per arm and form (the review's table, recomputed from `relay`'s
  `overflowed`); F, G and J's lines say which cells the two BBRv1 senders' behaviour may explain; *What it does not say*, the
  plain-words paragraph and `design.md`'s line carry it; `design.md` *Open* gains "quinn's `bbr` or the relay", what decides it.
* **m1-m7** as the findings word them (figures, theory labels, the stale head and §10, the row name in the line doc, "WT and H3
  fill fastest", the amendment's readings, the forms run at once).
Checked by: every figure changed recomputed (`docs/queue/HTJ2K-TRANSPORTS-RUN-REVIEW/recompute.py` or the fixer's own); outcome C
unchanged; nothing outside the three files. By a session that wrote neither the run nor its review.

### HTJ2K-TRANSPORTS-RUN-FIX-REVIEW

Blind, §Reviews: B1 and m1-m7 closed, every changed figure recomputed from the rows, nothing else changed; ends "ready to merge:
branch, commit" or, a second round past, `blocked` for the owner.

### SHORT-TRANSFER-GAP

*Question.* On the real link HTTP/3 on nginx delivered transfers under 1 MB one to three round trips sooner than our server (467 KB: 621
to 643 ms against 782 to 784), both starting alike; the cause is untested (H3-HOST-RUN-FIX item 2). *Decides:* whether our server has a
fixable cost on every short transfer. *Plan.* In namespaces at 120 ms and 50 Mbit/s, reproduce the gap first; if it does not appear, say so and stop.
Then remove one candidate at a time in our server (pacing, the slow-start exit, acknowledgement handling) through its own lab
switches or a lab patch, interleaved. *Not in scope:* a product change. The row ends with the cause, measured, or with what it is not.

### SAFARI-SESSION

*Decides:* T9 of `transport/design.md`: does Safari open our session and deliver one exact frame, and what does the page do when it cannot. *Plan.*
Safari itself by `safaridriver` on a macOS runner (its version named), the product's server and page on the same machine, a certificate it trusts
found from Apple's or WebKit's documentation. WebTransport, then the WebSocket fallback; one frame checked by hash; then a series over 16 MB
to see whether the reported stall appears (observed or not, no claim for an iPhone). Playwright's WebKit is not Safari: say so if used.

### SAFARI-SESSION-FIX

*Plan.* Decides: is the macOS 15 stall bound by frames (streams) a session or by bytes, and so what a WebKit recycle should count.
From `docs/queue/SAFARI-SESSION-REVIEW/findings.md`, on `claude/safari-session` (PR 607):
* **B1**, simplest first: correct in place, as `docs/adr/disk-access.md` §2 does, the "one stream" sentence, the P4 verdict, "What
  follows", the plain words, T9 in `transport/design.md` and the line: one uni stream a frame (`server/src/transport/link.rs:132`);
  macOS 15 blocked at `open uni` (stream credit), macOS 26 at `write frame` (byte credit), each labelled measured, derived or theory.
* Then split count from bytes: a dated section pre-registered and pushed before its run, frames of 128 KiB, 40 a session (5 MiB, under
  the 7 MiB seen), `wt` and `ws` alternating, 3 rounds each, both runners. Theory: count-bound, a stall at frame 7 on macOS 15;
  byte-bound, none. Same workflow; the result decides the owner's question's unit (frames or bytes a session).
* **m1 to m3** as the findings word them; nothing else.
Checked by: rows recompute; the page's new section's commit precedes the counted run; the diff touches only those lines and the lab tool.

### SAFARI-SESSION-FIX-REVIEW

Blind, §Reviews: B1 closed, the new section pushed before its run, its rows what it says, nothing else changed.

### ROOTLESS-PUBLISH-DROPS

*Decides:* T7: whether the deploy must use host networking. *Plan.* The check of `docs/transport/network-mode.md` §6 as written, with rootless
podman (its version and its network helper named), host networking against published ports, interleaved, the tap's drops counted. On a CI
runner or a cloud container, whichever has rootless podman without installing a daemon.

### PHONE-DECODE-MEMORY-PROTOCOL

*Decides:* C9 of `docs/paths-inventory.md` §Proposals (shared against transferred frame memory: one of the two paths goes) and which links are bound by the wire or by
the decoder on a phone (`docs/transport/design.md`, *The target links*). *Plan.* One short cell: the exact frame's decode time per frame by size, and the
renderer's peak memory and the fill's time with shared against transferred frames, interleaved, the rule as C9 proposes it with its frame sizes
named. Reuse `lab/devices` and the viewer's own reports; build only what is missing, tested by a dry run on desktop Chromium.

### PHONE-DECODE-MEMORY-PROTOCOL-FIX

*Plan.* Close `docs/queue/PHONE-DECODE-MEMORY-PROTOCOL-REVIEW/findings.md` on `claude/phone-decode-memory` (PR 606), before any
counted run: B1, Chrome's renderers only in the phone's PSS sum (a test with another app's WebView renderer in the listing);
M1, the page's thermal pause in the driver, noted in the rows, tested (or the page says, before the run, that the operator
does it); M2, a test for each surviving mutant the findings list, each mutated; m1 to m3 in `--read` (Q1's refutation tests,
`view.linkFrames`, the achieved sampling interval). The page's predictions and rule are not changed; a change to its text says
what changed and why, dated. Desktop dry run as before.

### PHONE-DECODE-MEMORY-PROTOCOL-FIX-REVIEW

Blind, §Reviews: each finding closed, the mutants redone, the page's predictions and rule unchanged.

### PHONE-SITTING-PLAN

*Plan.* One page a local session follows without deciding anything: every cell of §The phone: one sitting, its command, build, time and
stop rule. Decide and give the reason for: the order (proposed: checks, the browser's switch, the fill, the native arms, the viewer cells
with Wi-Fi off throughout, the app shell and local links, HTTP/3 last if it runs, because Chromium may mark it broken for minutes after a
death), and the one point where the sitting may be cut in two; the lab host's server swaps on its one UDP port under a single
HOST-LOCK; how the lab page, its transport file and `dbts_a1` are served from the host's own HTTPS origin, and the probe's `serve.py` under a trusted name; the phone's
settings saved and restored (`mobile_data_always_on` included), battery temperature at each cell's start. *Gaps to close or name:* no load answers the
probe's I2, M2 is not probed, W1r needs a net log taken outside the probe. *Builds:* the probe's two APKs and the `aarch64`
switch client, built on a CI runner, each with its commit and checksum. *For the owner, in five lines:* the time, the mobile data, what is
installed and removed, what saved data is cleared. No host name, address or serial in the repository.

### PHONE-SITTING-PLAN-FIX

*Plan.* Decides: the sheet's server route on the lab host and the sitting's mobile data. From
`docs/queue/PHONE-SITTING-PLAN-REVIEW/findings.md`, on the run sheet only, corrected in place:
* **B1**: the server of steps 1–3 named by image and commit, simplest first the registry's `-dev` image under docker,
  one `docker run` line doing what `run-env.sh`'s `serve` does (host network, loss and path rows, `--port 4434 --congestion
  bbr`, `--raw-quic` for step 3), where its rows land and how they leave the host. Ruled out: a build on the host (it cannot).
* **B2**: data per step in the order table and the total, derived from the series' sizes; the owner's line 2 corrected;
  where a smaller allowance cuts.
* **m1–m6, n1** as the findings word them; nothing else.
Checked by: each command's flags read at the cited commit; the data recomputed by the review.

### PHONE-SITTING-PLAN-FIX-REVIEW

Blind, §Reviews: B1 and B2 closed, the minors as worded, nothing else changed.

### PHONE-SITTING-PLAN-FIX-2

*Plan.* Decides: which server image steps 1–3 run, one whose path rows carry `remote`. From
`docs/queue/PHONE-SITTING-PLAN-FIX-REVIEW/findings.md`, on the run sheet only, corrected in place:
* **B1**: options simplest first: (a) the registry's dev image of the `claude/release-v0` commit that holds `9d1c98fe4`,
  named with its image run, a precondition of steps 1–3 in the table until that merge exists; (b) the dev image of P1's
  server built on `claude/phone-sitting-builds`'s CI under this file's CI rules, saved as an artifact with its SHA-256,
  `docker load`ed on the host. The "adds only server tests" sentence corrected. Ruled out: `aa8e4958e-dev` (no `remote`).
* **m1, m2, n1** as the findings word them; nothing else.
Checked by: the chosen image's server commit has `pub remote` in `lab/server-telemetry/src/path.rs`; the `up` line names it.

### PHONE-SITTING-PLAN-FIX-2-REVIEW

Blind, §Reviews: B1 closed, the minors as worded, nothing else changed; a second round past, `blocked` for the owner.

### TELEMETRY-INTO-PRODUCT

*Decided by the owner, 2026-12-22:* the server's telemetry is product code, not an experiment. *Plan.* From the release's tip, merge
`claude/migration-docs-review` `45954012a` in. (1) `lab/server-telemetry` moves to `server/telemetry/` by `git mv`; the feature stays **off by default** and `check_telemetry_absent.sh` still holds
the product build to it. (2) The client's recorder, `lab/client-telemetry`, moves to `client/telemetry/` the same way; its absence check
stays. (3) **No client address in a row**: each distinct address becomes a number in order of first sight in that process, the port and the address
family kept, so a reader still tells a port change, an address change and a re-dial from another network apart; `handover.py`
follows. (4) Paths updated everywhere (Containerfile, its dockerignore, `gate.sh`, `Cargo.toml` files, READMEs, the ADR, lab tools).
(5) The crate read once as product code, by `CLAUDE.md`: what only a closed experiment used (the controller trace included) listed with its last
user and a proposal; nothing removed here. *Checked by:* the tests with and without the feature, both absence checks, the dev image's
build in CI, a mutant that writes the raw address killed, a grep that no lab tool names the old path.

### PRODUCT-LAB-BOUNDARY-FIX

Close PRODUCT-LAB-BOUNDARY-REVIEW's M1 and M2 and its minors on `claude/product-lab-boundary` (PR 598); mark B1 decided (see
TELEMETRY-INTO-PRODUCT). The gate check proposed must catch B13's import, built as "lab" / "host", or say that it cannot.

### COMPLEXITY-SERVER

`server/`, `common/`, `patched/`, `patches/` at the release's tip, by §The skeptic's brief below.

### COMPLEXITY-CLIENT

`client/viewer`, `client/view`, `client/transport`, `client/contract` at the release's tip, by §The skeptic's brief below.

### COMPLEXITY-DECODE

`client/decode`, `client/paint`, the workers and the frame memory at the release's tip, by §The skeptic's brief below.

### COMPLEXITY-INGEST

`ingest/`, `carrier/`, `tools/` and the study database at the release's tip, by §The skeptic's brief below.

### COMPLEXITY-BUILD

`deploy/`, `scripts/`, `.github/`, the gate and the image builds at the release's tip, by §The skeptic's brief below.

### The skeptic's brief

*You are the skeptic.* For each mechanism in the area (a cache, thread, buffer, option, fallback, patch, protocol message, retry, state
machine, check), ask: if it were gone, what would a reader or an operator notice? Assume it does not pay until its evidence says so.
*Start from what is on file and repeat none of it:* `docs/paths-inventory.md` (PR 595), the product and lab page (PR 598),
`docs/queue/COMPLEXITY-AUDIT-report.md`, `docs/reviews/`. These list places; this asks what each **earns**.
*One row per mechanism:* what it does, in plain words; its cost: lines with tests, states, options, and the defects it has caused, from
`git log`; its benefit: the number, its label (measured, derived, theory, source) and the condition it was measured on, against the product's
real case (a phone on wireless, breast ultrasound and tomosynthesis); the simplest replacement and what is lost; the cheapest
experiment that would settle it when the evidence is missing. *Order* by cost over benefit. At most 15 rows in full; the rest in one line each.
*Do not* decide what is significant, delete, or edit code. A mechanism that guards correctness, data loss or security is judged by the failure it stops, never by speed. "It pays, here is the
proof" is as good a finding as "it does not".

### COMPLEXITY-DEFENCE

Blind to the skeptics' authors' reasons beyond their pages. For each mechanism a skeptic says does not pay, argue the other side at its strongest: read the commit that
added it and the row that measured it; the case the skeptic missed; what broke before it existed. Mark each: the skeptic holds, the
defence holds, or only an experiment tells (and which). Correct wrong numbers in both.

### COMPLEXITY-SUMMARY

One page for the owner, plain words, no file read needed: at most 12 candidates where the skeptic held or an experiment decides, each with
what it is, what it costs, what a reader would lose, and the proposal. Then the ones worth keeping whose worth was in doubt, one
line each. *The owner sets what "significant" means*; the page shows where each candidate falls under this draft and which move if the
numbers move: keep when it prevents a wrong picture, lost data, a security hole or a dead session; or when it saves a reader at least 100
ms or 10 % of a wait on the target links, measured; or when a cost it saves elsewhere is larger than its own.

### TEST-GAPS

*Decides:* which product behaviour can break with the gate still green. *Plan.* Break the product on purpose, one small change at a time, in the parts where a silent error reaches the
reader or the data: frame identity and integrity, order and re-asks, cancel, session loss and re-dial, cache keys, ingest's
verification. About 60 seeded mutants, shared between server, client and ingest, each run against its own suite. Report every survivor, sorted by what a reader would suffer; write
tests for the worst ones only (at most 10), each shown failing on its mutant. Equivalent mutants said so.

### DEFECT-HUNT

*Plan.* Read the product at the release's tip for real defects, not style: races and lost wake-ups, unbounded growth, an error swallowed, a frame
painted for the wrong place, a session that never ends, arithmetic at the limits of a series. A finding counts only with a
failing test or a reproduced run; the rest is listed apart as suspicion. No fix here: each confirmed defect says its smallest fix, and the review
appends the fix rows for the serious ones. *Read first:* `docs/reviews/` and the known open defects in the line docs, to repeat none.

### SHORT-TRANSFER-GAP-FIX

*Plan.* Decides: how much of the short-transfer gap is our server's against a cold nginx. From
`docs/queue/SHORT-TRANSFER-GAP-REVIEW/findings.md`, on `claude/short-transfer-gap`:
* **B1**: nginx 1.29.8 starts at 12 000 B, as W does (source quoted there); S's 16 kB first flight is its page-warmed
  connection. Simplest first: a dated, pre-registered section adding **S0**, the MP4 as the first request of a fresh
  connection (its page from another origin), interleaved with W, S, WP, WIP by the page's rule, on the page's rig rebuilt.
  Predictions written before the first counted row. Then correct in place the verdict, the plain words, the frame-0
  sentence, `docs/transport/design.md`'s line and `docs/lines/transport.md` on its result.
* **m1, m2** as the findings word them; nothing else.
Checked by: rows recompute with `read.py`; the diff touches only the page, its rows and those lines.

### SHORT-TRANSFER-GAP-FIX-REVIEW

Blind, §Reviews: B1, m1 and m2 closed, the new section pushed before its rows, nothing else changed; ends "ready to merge:
branch, commit" or fix rows.

### INGEST-DEFECTS-FIX

*Plan.* Decides nothing new: closes I4, I2, I1, I3 of `docs/queue/DEFECT-HUNT/page.md` (reviewed in
`docs/queue/DEFECT-HUNT-REVIEW/findings.md`). Start at `claude/release-v0`'s tip; cherry-pick the four tests from `claude/defect-hunt`
`034c09b5d`; for each, the page's smallest fix, then drop its `#[ignore]` and rename it to the claim it now makes:
* **I4**: refuse an update whose instance group changes Number of Frames (and Instance Number, the page's suspicion it covers).
* **I2**: compare the addition's metadata over the union of both key sets.
* **I1**: in the no-op branch of `study_db::record`, verify the rows as stored, not the package's.
* **I3**: `sender::next` builds nothing while the series has no new instance, whatever its revisions.
Checked by: each test fails on the tip and passes with its fix; each fix reverted alone fails its test (mutated); the receiver's
ADR (`docs/adr/pacs-receiver.md`) and `docs/lines/metadata.md`'s defects entry corrected in place; nothing else changed.

### INGEST-DEFECTS-FIX-REVIEW

Blind, §Reviews: I4, I2, I1, I3 closed, each test shown failing on its reverted fix, nothing else changed; ends "ready to merge:
branch, commit" or fix rows.

### CLIENT-DEFECTS-FIX

*Plan.* Closes C2 and C3 of `docs/queue/DEFECT-HUNT/page.md`, in the forms of `docs/queue/DEFECT-HUNT-REVIEW/findings.md` m1, m2.
Start at `claude/release-v0`'s tip; bring the two tests from `claude/defect-hunt` `6719c6f9c` without the `DEFECTS=1` gate:
* **C2**: `toWire` fails a frame whose re-dial failed as lost (`err instanceof DialError`, as the command path does).
* **C3**: `#failedCheck` on a level series' whole also drops slice `k % n`'s level picture, withholds it and marks it failed-checked.
Checked by: each test fails on the tip and on its reverted fix, the client suites green; `docs/client/design.md` unchanged unless
a line it states moves; nothing else changed.

### CLIENT-DEFECTS-FIX-REVIEW

Blind, §Reviews: C2 and C3 closed, each test shown failing on its reverted fix, nothing else changed; ends "ready to merge:
branch, commit" or fix rows.

### CLIENT-DEFECTS-FIX-2

*Plan.* Decides nothing new: closes B1 and m1 of `docs/queue/CLIENT-DEFECTS-FIX-REVIEW/findings.md`, on `claude/client-defects-fix` (PR 621):
* **B1**: a level picture of a slice whose whole checked false is not put: in `take`, `if (this.#failedChecks.has(k)) return void
  (this.#count(f.info), f.ack?.());` (tried in the review), with a test "a late level picture of a whole checked false is not painted"
  that takes the whole first, then the level picture.
* **m1**: C3's test also holds the controller's own repaint (the `i === current` mutant fails it).
Checked by: the new test fails on `29f66f1fc` and on its reverted fix; the client suites green; nothing else changed.

### CLIENT-DEFECTS-FIX-2-REVIEW

Blind, §Reviews: B1 and m1 closed, each test shown failing on its reverted fix, nothing else changed; ends "ready to merge:
branch, commit" or, a second round past, `blocked` for the owner.

### JUMP-WAIT

*Found:* `docs/transport/evidence/exact-frames-under-loss.md` §11 (PR 603, *measured*): a jump to a far frame during a download shows in 1.8 to
3.9 s on our client and in 0.95 to 1.35 s on HTTP/2 and HTTP/3, clean links included. *Lead (theory):* on a jump the HTTP arms abort
the old requests; our client leaves up to `askDepth` and the fill's frames being sent, and the ask waits behind them. The server already ends one frame
when its stream is stopped (`docs/WIRE.md`, *A stop on a media stream ends that stream only*, 2026-12-12); the client never does it for a frame no longer
wanted. `docs/adr/reject-server-cancel.md` refused another thing, a cancel message, on a sweep its own note calls weak.
*Plan.* (1) Where the wait goes, from the net log, on the same rig, `dbts_b1` at 20 Mbit/s, 40 and 150 ms: frames being sent, the send window, the queue, the
ask's rank. (2) The simplest change first: on a jump the client stops the media streams of frames outside the new want; then others only if
it does not close the gap. (3) Interleaved: today, the change, H2, H3; a jump, a jump back to a stopped frame (it is asked again: count
the bytes sent twice), a steady scroll and a plain fill, which must tie. *Rule, fixed now:* it is proposed for the product if the jump is at least 100 ms
sooner on every form, and neither the fill nor the scroll worsens beyond the noise. The TypeScript and WASM clients alike or
the difference named; the ADR corrected in place. No server change without saying why the client's is not enough.

### JUMP-WAIT-FIX

*Plan.* Decides whether the scroll costs the stop anything, so outcome P stands or turns W (`a-jump-during-a-fill.md` §1).
From `docs/queue/JUMP-WAIT-REVIEW/findings.md`, on `claude/jump-wait` (PR 632):
* **B2 first**: the page amended and pushed before any counted row: a scroll-only run, kind `scroll`, arms `WT0`, `WT0'`, `WT1`, `WT`,
  `c40` and `c150`, two runs, 20 rounds a run (mdl 4.4 % at the A/A's sd), Williams order, the same rig and timeouts; the
  verdict by `aa_rule.py --confirm --bar 0.05` as §1 has it; the rows committed, §6 gains a dated section.
* **B1**: wherever the scroll is claimed unchanged (design T3, the page's rule paragraph and plain words, the line doc), the
  words follow the new verdict; §4's refuted S cell (`c150` run 2, ×1.038) stated as refuted. If S is worse: outcome W, the cost
  named, the stop narrowed (the brief's W row), nothing proposed as is.
* **m1 to m3** as the findings word them, each new test mutated; nothing else.
Checked by: the page commit on the remote before the run; the summary recomputed from the rows; the diff touches only these.

### JUMP-WAIT-FIX-REVIEW

Blind, §Reviews: B1, B2 and m1–m3 closed, the page pushed before the scroll rows, the verdict recomputed, the new tests
mutated, nothing else changed. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### JUMP-WAIT-SCROLL-COST

*Plan.* From `docs/queue/JUMP-WAIT-FIX-REVIEW/findings.md` m1. *Decides:* whether `WT1` (the proposed stop, `4bb4789f9`)
costs a scroll at 40 ms for a cause the client can remove, and what the owner is told when choosing between `WT1` and
`WT` (`d6959ad1c`). *Found (measured, `a-jump-during-a-fill.md` §6 and its rerun):* `WT1` ends a `c40` scroll 0.28–0.29 s
after `WT0` in all four runs; A/A 3 / −7 ms; `WT` 21 / 36 ms; inside the 5 % bar, so P stands. Simplest first: (1) read
the rows already held (per visit: does `WT1` stop a frame during a scroll; which frame; its `switches`, `lastByte`);
(2) if they do not say, the page amended and pushed first, then `--netlog` scroll visits at `c40`, `WT0`, `WT1`, `WT`
interleaved, a few rounds, behaviour only: which stop fires and what is asked again. Outcomes: a stop that fires on a
frame the scroll still wants (fixed behind its test, mutated, and the scroll rerun as §6's rerun ran, against `WT0`);
a cost inherent to the stop (named, and the owner's choice line carries it); not found (said so, with what was ruled
out). In every outcome the page's plain words and PR 632's owner line say the 0.28 s plainly rather than "noise".
Checked by: the stops counted from rows or net logs, the page commit on the remote before any counted row.

### JUMP-WAIT-SCROLL-COST-REVIEW

Blind, §Reviews: the cause traced from the rows or logs cited, any fix's test mutated, any rerun's page pushed first and
its verdict recomputed, the owner's words match the numbers. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### JUMP-WAIT-SCROLL-COST-FIX

*Plan.* From `docs/queue/JUMP-WAIT-SCROLL-COST-REVIEW/findings.md`, on `claude/jump-wait-scroll-cost` (PR 654); words
only, nothing rerun. *Decides:* what §7 and the owner may say about why `WT1` costs a 40 ms scroll and `WT` does not.
* **B1**: §7's table gains frame 2's two copies for every arm (rounds and streams from `streams.tsv`); the verdict says
  what the logs separate (frame 1's ask copy whole in `WT1`, 0.35–1.5 MB in `WT`; frame 2's ask copy after the fill's in
  both) and what they do not; the outcome restated with its scope. The owner's words in the page's plain words, PR 632's
  owner line, design T3 and the line doc keep the measured scroll tie of `WT` and drop "removes that" as a mechanism,
  unless a new behaviour-only run (page amended and pushed first) shows one.
* **m1 to m3** as the findings word them.
Checked by: each number recomputed from `streams.tsv` (the review's `after_held.py` or the branch's own); the diff touches
only these.

### JUMP-WAIT-SCROLL-COST-FIX-REVIEW

Blind, §Reviews: B1 and m1–m3 closed, every number recomputed from the rows, any new run's page pushed first, the owner's
words match the numbers, nothing else changed. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### KEEP-AHEAD-DEPTH

*The owner's question, 2026-12-22:* is K = 0, *nearby*'s, the best default; downloading everything is not, for a large series. *Decides:* the default
preset's K, and whether it depends on the series. *Start from:* `client/view/presets.js`, `docs/client/evidence/ask-model.md` §12 to §15; the swap to
K > 0 was refused on 12-02 because a jump waited ×3.5 to ×4.6, before asks were ranked and before JUMP-WAIT: take its change as an arm.
*Theory first, one table:* per series kind (a cine that fits the memory window: K moves nothing, say it; a tomosynthesis volume of about 27
frames held; a series of several GB) and per reader's pace (reading, scroll, cine): how long a silence D alone hides, how
long until D is full at 5, 20 and 100 Mbit/s, what each K adds, in seconds hidden and in MB. *Candidates:* K = 0; a fixed number of seconds of link; a
fixed number of frames or MB; the rest of the series when the rest is under a size; K only while the reader moves in one
direction. *Then run,* viewer against viewer, interleaved, at most three survivors: a scroll past the memory window, a silence of 1.7 and 3 s (the phone's, cut at the relay), a jump
while keeping, a return to a seen frame. Reported: waits the reader sees, bytes fetched and never shown. *Rule:* a new default must remove a wait of
100 ms or more in a case a reader meets, cost no jump more than 50 ms, and its extra MB are shown beside it for the owner to
judge, because a phone pays for them. No product change here.

### JUMP-SLOW-MODE

*Plan.* *Found:* `claude/keep-ahead-depth:docs/client/evidence/keep-ahead-depth.md` §6 and §7.1 (*measured*): on the product's
viewer, `dbts_b1-q8-g8`, 20 Mbit/s and 40 ms, a jump to frame 49 0.5 s after the decode part is held shows near 0.6 s or near
1.1 to 1.9 s, in every preset, today's default 5 of 16 times; the slow jumps follow slower fills (3.97 against 3.67 s). *Decided:*
the rig, `lab/keep-ahead-depth/run.mjs` cell JUMP, arms N and N2. *Options, simplest first:* (1) where the slow jump's time goes,
from a net log and the view worker's events (the link, the decoders' queue, the ask's rank, the paint); (2) the smallest change
that removes it, behind a test that fails without it, mutated. *Rule:* proposed if the slow mode's share falls and no
median of the keep-ahead page's five cells worsens beyond its N2 gap, arms interleaved, page pushed before counted rows.
A host cause (the decoders on three cores) is a valid finding: then the page says so and nothing is changed.

### JUMP-SLOW-MODE-REVIEW

Blind, §Reviews: the diagnosis from the logs, the page before the rows, the summary recomputed, the test mutated. Ends
"ready to merge: branch, commit" (not merged) or fix rows.

### STOP-KEEP-REACH

*Plan.* *Found:* `claude/keep-ahead-depth:docs/client/evidence/keep-ahead-depth.md` §7 (*derived*): the stop in `serveWant`
spares every frame of `keepOrder`, which under any K > 0 is the whole want past the decode part, so under *wider* it stops no
keep frame; and on the product's viewer the jump went to its slow mode with the stop 29 of 48 times against 15 of 40
without (§7.1, Fisher one-sided p 0.03). *Options, simplest first:* (1) the stop spares only the decode part, the whole groups
of the keep reach and what an ask waits on (`claude/keep-ahead-depth:lab/keep-ahead-depth/cap-arm.patch`, `keepReach()`), behind
a test that fails without it, mutated; (2) whether the stop belongs in the product at all on the viewer: JUMP and SCROLL on
`lab/keep-ahead-depth/run.mjs`, arms the branch without the stop, with it, with (1), 16 rounds, page pushed first. *Rule:* (1)
lands if its test holds; the stop stays proposed only if, on the viewer, JUMP's slow-mode share and median are no worse
than without it beyond the A/A gap. Coordinate with JUMP-SLOW-MODE: a shared cause is named once.

### STOP-KEEP-REACH-REVIEW

Blind, §Reviews: the test fails on the parent and on a mutant, the page before the rows, the verdict recomputed. Ends
"ready to merge: branch, commit" (not merged) or fix rows.

### STOP-KEEP-REACH-FIX

*Plan.* From `claude/work-ledger:docs/queue/STOP-KEEP-REACH-REVIEW/findings.md` (read it whole), on `claude/stop-keep-reach`
(PR 664); nothing rerun. *Decided:* §8's outcome is DROP (recomputed by the review). *Simplest first:*
* **B1**: §8's DROP as its protocol says: the `stopFrames` call removed from `serveWant` (as `lab/jump-stop-viewer/no-stop.patch`),
  `keepReach()` inlined back into `serveKeep` unless that is less simple; the downloader tests that test only the stop
  removed, each named in the commit; the transport's `stopFrames` (session, contract clauses) left, and named on the page as
  having no caller in the downloader. The page's *What lands* paragraph corrected in place (the cap landed at `1c52edcab`,
  then the call went by the rule), design T3 and the line doc follow; PR 632's owner line says the stop is not proposed.
* **m2** as the findings word it; m1 closes with B1.
*Checked by:* `downloader.test.mjs` and the client tests green; `git diff c795c2248 -- client/transport/downloader.js`
equal to `no-stop.patch` but for the inlining; gate `--brief` log to the ledger.

### STOP-KEEP-REACH-FIX-REVIEW

Blind, §Reviews: B1 and m2 closed, the downloader without the call, nothing else changed, the page's correction in place.
Ends "ready to merge: branch, commit" (not merged) or fix rows.

### KEEP-AHEAD-DEPTH-FIX

*Plan.* From `claude/work-ledger:docs/queue/KEEP-AHEAD-DEPTH-REVIEW/page.md`. *Decided:* the rig, rows and verdict of
`keep-ahead-depth.md` §6 and §7.1 stand; no product change. (1) The page corrected in place: §3's one-way line (the JUMP
cell's reader is still until the jump, B1); the jump's fast-mode cost named as the relay's standing queue (170 packets,
100 ms at 20 Mbit/s) under BBR's overflow and scoped as the link's queue, not K's (m1); §7.1's fast-mode medians as
medians with the 900 ms split named (m2); the pooled Fisher with and without K2C (m3); §4's amendment "pushed as round 1
began" (n1). (2) The one-way K run once, as §7 was: a lab preset on the `cap` tree that keeps only after two steps the
same way and drops the keep on a turn or a jump (the advocate's best form; simplest first, no new product preset), arms
N, N2, K2C and it; cells JUMP, SIL17, SCROLL as written, and a new cell JUMPMOVE (frames 1 to 12 at 300 ms, then to 49);
decision, outcomes and predictions pushed before its first counted visit; Williams order, 8 rounds. *Rule:* §1's, on all
four cells. The verdict's line in `design.md` moves only if the outcome does. Fixtures and limits as §8.

### KEEP-AHEAD-DEPTH-FIX-REVIEW

Blind, §Reviews: each of B1, m1-m3, n1 closed or answered; the new arm's page before its rows, its summary recomputed,
the arm below its best looked for. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### KEEP-AHEAD-ONE-WAY-RERUN

*Plan.* *Found:* `claude/keep-ahead-depth:docs/client/evidence/keep-ahead-depth.md` §9.1 (*measured*): the one-way K (K2O)
removes 723 ms (SCROLL) and 966 ms (SIL17), is N's in the jump's fast mode on JUMP and JUMPMOVE (+17, +23 ms, 2 visits
each), and fails §1's median on JUMP by one more slow-mode visit than N (+97 ms over a 76 ms floor); every slow jump came
with the relay's queue overflowing. *Decided:* §9's rig, arms, cells and rule unchanged, run once more with the slow mode's
fix (JUMP-SLOW-MODE, as its review leaves it) applied under every arm; if that row ends with no change (a host cause),
this row ends saying so and runs nothing. *Options:* none beyond §9's protocol, pushed as §9.2 before its counted
visits, rounds 31 to 38. *Rule:* §1's, by the median; outcome K for K2O moves `design.md`'s line, else Z stands, no
longer provisional if the slow mode is gone from N.
*Added by KEEP-AHEAD-DEPTH-FIX-REVIEW, 12-22 (`docs/queue/KEEP-AHEAD-DEPTH-FIX-REVIEW/page.md` §4 to §6):* K2O and K2C
carry the stop STOP-KEEP-REACH leaves (none if it removes it), since on JUMP the stop is all that separates K2O from N;
and §9.2's commit corrects §7.1 and §9.1 in place for that page's m1, n1 and n2 and updates `docs/lines/client.md`.

### KEEP-AHEAD-ONE-WAY-RERUN-REVIEW

Blind, §Reviews: the page before the rows, the summary recomputed, the fix applied to every arm, K2O below its best
looked for. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### RETURN-SEEN-WAIT

*Plan.* *Found:* `claude/keep-ahead-depth:docs/client/evidence/keep-ahead-depth.md` §6 (*measured*): on the product's
viewer, `dbts_b1-q8-g8`, 20 Mbit/s and 40 ms, after frames 1 to 30 at 100 ms a step, a return to frame 3 waits 888 ms
(median of 8) on today's default against 544 to 558 ms with any K; frame 3's coded bytes are in the device's cache in
every arm (§5, *derived*). *Decided:* the rig, `lab/keep-ahead-depth/run.mjs` cell RETURN, arms N and N2. *Options,
simplest first:* (1) where the 0.9 s goes, from the view worker's events and a net log (a fetch again, the cache's read,
the decoders' queue still busy with frames ahead, the group's earlier frames decoded first, the paint); (2) the smallest
change that removes it, behind a test that fails without it, mutated. *Rule:* proposed if RETURN's median falls by more
than N2's gap and no median of the page's five cells worsens beyond its N2 gap, arms interleaved, page pushed before
counted rows. A host cause (software decode on three cores) is a valid finding: the page says so and nothing is changed.
Coordinate with JUMP-SLOW-MODE: a shared cause is named once.

### RETURN-SEEN-WAIT-REVIEW

Blind, §Reviews: the diagnosis from the logs, the page before the rows, the summary recomputed, the test mutated. Ends
"ready to merge: branch, commit" (not merged) or fix rows.

### RETURN-SEEN-WAIT-FIX

*Plan.* From `docs/queue/RETURN-SEEN-WAIT-REVIEW/findings.md`. *Decided:* the change `278ec340b` and its rig stand; no
code changes. (1) `docs/client/evidence/return-seen-wait.md` corrected in place (`docs/adr/disk-access.md` §2's
model): m1 (§4, round 2's three old-run frames in 429 ms of its 559 ms return), m2 (paint 30 to 94), m3 (§6's "the same
in all three arms" labelled *theory*). (2) The deciding run the page names (§7): a dated section pre-registering it,
pushed before its first counted visit; cells SCROLL, SIL30, RETURN; arms N, N2, F; 16 rounds in `lab/order.mjs`'s
order; each cell's slow mode defined from the earlier rows before the run (RETURN over 600 ms; SIL30's step-15 mode;
SCROLL's tail over 3.3 s, or the page says why another); the rule stated first: F proposed if RETURN's slow-mode count
falls and neither SIL30's nor SCROLL's rises beyond what N against N2 shows, by a named test. *Options, simplest
first:* the counts alone; if F's SIL30 or SCROLL slow mode rises, a few stamped visits of F on that cell (`stamps.patch`
applied to F's tree) to tell chance from the change's predicted risk (§5, a waiting group holding a decoder from a
keyframe of the want); a cause found there appends its fix row. *Checked by:* the section's push before the rows;
`summary.py` (or its sibling) reproducing the table; the verdict and `docs/client/design.md`'s paragraph moved in the
same commit; PR 663's body updated. Fixtures and limits as the page's §3.

### RETURN-SEEN-WAIT-FIX-REVIEW

Blind, §Reviews: m1 to m3 closed and nothing else in the page changed; the pre-registration pushed before the first
counted visit; the counts and the test recomputed from the rows; a stamped diagnosis, if run, read from its logs. Ends
"ready to merge: branch, commit" (not merged) or fix rows.


### RETURN-SEEN-WAIT-FIX-2

*Plan.* From `docs/queue/RETURN-SEEN-WAIT-FIX-REVIEW/findings.md`. *Decided:* rig, trees (`524e57ed0` for N and N2,
`278ec340b` for F) and fixtures as the page's §3 and §8; no code change but the revert below. (1) m4 corrected in place
in §8 (the 600 ms line sits 1 ms under §6's 601 ms visit; RETURN not cleanly bimodal on §6's rows either). (2) A dated
§11 pre-registering the deciding run, pushed before its first counted visit, by this row's session: cells RETURN and
JUMP; arms N, N2, F; 32 rounds in `lab/order.mjs`'s order, round 0 a smoke not counted; the rule stated first: F
proposed if F's RETURN waits are lower than N's and N2's pooled by a one-sided Mann-Whitney (exact or permutation, named)
at p < 0.05, and JUMP's are not higher by the same test the other way at p < 0.10; N against N2 by the same test
reported as the noise. *Options, simplest first:* the rank test alone; `modes.py`'s sibling computing it, pushed with §11.
(3) The verdict in §12, `design.md`'s paragraph moved in the same commit. If F is proposed, the branch stays as is; if
not, `278ec340b` reverted on the branch (a revert commit, its test with it) so the evidence merges alone, and the page
says so. *Checked by:* §11's push before the rows; the script reproducing the table; PR 663's body updated (and its
"Generated by" footer removed, `CLAUDE.md` §Agents). Fixtures and limits as §3.

### RETURN-SEEN-WAIT-FIX-2-REVIEW

Blind, §Reviews: m4 closed and nothing else in the page changed; §11 pushed before the first counted visit; the rank
test recomputed from the rows; the revert, if made, leaves `client/` as `claude/release-v0` has it. Ends "ready to
merge: branch, commit" (not merged) or fix rows.

### GATHER-PRODUCT

*Plan.* What changes product code, merged `--no-ff` at each reviewed commit, so the owner reads one PR: PR 609 `517c43bc9` (it
holds PR 589), PR 604 `401704b4d` (it holds PR 592 with its fixes), PR 620 `b5f351dd9`, PR 621 `a2efac65e`, PR 619 `1a0b0fecf`. Verify each against its
review's status file. Leave out workflow files that ran once on a branch of their own, and point their document at the commit. The body lists, per PR, one plain line: what a reader or an operator
gains. *Checked by:* CI's gate green on the tip; every new test run, not ignored; the dev image's build tried by hand (PR 604 owes it).

### GATHER-STUDIES

*Plan.* Over GATHER-PRODUCT, documents and lab tools at their reviewed commits: PR 601 `0e3174c89` with 614 `5b917b0dc`, 602, 615, 617; 606; 600 `ce543bdca`; 599; 597 `f491dead8`;
595 `720399b03`; 598; 603 `3f1c108eb`; 607 `f9b459403`; 608; 610 `112f620d0`; 611 `d487a748b`; 612 `df3eadc59`; 613 `176e71c2c`; 616; 618 `4818f8abb`. A commit not given is read from
its last review; one that did not pass is left out, named. Not PR 605 (its tests came with the fixes). Both sides kept in documents; line docs under their size
limit; the same rule for one-run workflows. The build of the phone's page is this branch's tip. *Checked by:* CI's gate; no file of `server/src`, `client/` or `ingest/` changes
over GATHER-PRODUCT but PR 583's and 602's lab options, named.

### PHONE-SHORT-SITTING

*Decided by the owner, 2026-12-22, corrected 14:40:* no artificial limit on time. What is truly important, and only what a phone alone can answer, over
several short sittings (the owner cannot give 5 h a day); **at most 25 GB of mobile data for everything**, page loads and reruns counted. Native, decode and
memory, and HTTP/3 are important: not dropped, made as small as their decision allows.
*Theory first:* each cell states what theory predicts, what the emulator or a cloud run already showed, and which result would change a decision. A cell whose
every outcome leads to the same decision is dropped; one that an emulator with `mobile_data_always_on` at 0 can answer goes there, and the phone only confirms it.
*Plan.* From `docs/queue/PHONE-SITTING-PLAN/page.md`, re-cut into sittings of 60 to 120 minutes, each complete by itself, ordered by what it decides. The
first: checks (`mobile_data_always_on` as the phone has it; whether mobile stays up when Wi-Fi returns, and for how long), then **the product's own viewer** on
*nearby* against *on demand*, at reading pace, Wi-Fi lost and back: does the reader see a wait, how many frames were held. Then, in the order the page argues for:
the browser's switch, native reconnect against migration, decode and memory, the local links, the viewer cells, HTTP/3 (after HTTP3-SWITCH-EMULATED).
For native, use the binding theory of `native-migration.md` and NATIVE-SWITCH-EMULATED to say the fewest rounds that still decide. One table: sitting, minutes, GB, the decision.
*Build what is missing:* the viewer's driver; the HTTPS origin of the page (PHONE-SITTING-PLAN's G1), simplest form, tried on a machine that is not the phone.
A local session must be able to follow the page without deciding anything.

### EMULATOR-DATA-OFF

*Decides:* whether the emulator can stand in for the phone after all. The pilot kept its session when Wi-Fi came back where the phone's died; its mobile
network was never torn down (`mobile_data_always_on` read 1). *Plan.* The pilot's re-check once more with the setting at 0, read before and after, everything else unchanged, 10
rounds, pre-registered. If every session dies on the return, as on the phone, the emulator is usable **with that setting** and EMULATOR-SWITCH-ORDER's three
questions run at once on the same branch, by its brief; if not, the emulator is closed for switches.

### EMULATOR-DATA-OFF-FIX

*Appended by EMULATOR-DATA-OFF-REVIEW (B1, m1 to m4: `docs/queue/EMULATOR-DATA-OFF-REVIEW/findings.md`).* *Decides:* what question
(2) of `docs/transport/evidence/switch-event-order.md` may say from the counted run's rows. *Plan.* (1) B1: correct in place, a
dated correction as `docs/adr/disk-access.md` §2 does: every return dial in the recycle arm (24) came after a `change` naming
`cellular`; the "derived 20 of 20 on the `change` naming `wifi`" and "wait for the notice that names Wi-Fi" withdrawn in the
results table, Answer (2), §For the owner and the line doc; (2) stays "not shown, 17 of 20", the 3 misses named as the earliest
dials, no trigger claimed; a Chromium source quote beside Answer (2). Recount from `handover.jsonl` with a script committed
beside the rows or in `emulator_networks.py` (tested, mutated). (2) m1, m2, m4 on `emulator-network-switch.md`'s data-off
section; m3's two tests, each failing on its mutant. No run: a trigger for "connect first" is a new question for the owner.
*Rules out:* any claim on time; any change to the counted rows.

### WEBSOCKET-FALLBACK-DESIGN

*Why now:* three findings meet. On macOS 15 Safari's WebTransport stops after 7 frames a session (PR 607, *measured*, one Safari version); a network that
swallows UDP leaves the viewer blank for 4 s and then failing; the client's race of both transports is unused (COMPLEXITY-SUMMARY item 8).
*Plan.* First, what the product does today in each case, by running or reading it. Then the options, simplest first: a fixed rule by browser; the WebSocket after a failed or late dial,
remembered for the host; after a stalled session; the race. Per option: what a reader waits, what is lost (independent
streams), who is sent to the WebSocket for no reason, code added and removed. One recommendation. Nothing is built: the owner chooses.

### SENT-BYTES

*The owner, 2026-12-22:* a metric for how efficient the server-to-client transport is: the bytes the server sends, to be brought down while the time stays or improves.
*Seen already* (*measured*, plain visits of `exact-frames-under-loss.md`'s counted rows, medians of (sent + lost + overflowed) ÷ sent at the relay): at `c150`, a link with no loss set, our QUIC
sender offers 2.0 packets for each one that crosses, HTTP/3 on the same sender 2.1, TCP with the kernel's `bbr` 1.03; at `c40` all 1.00. `session-cost.md` counted delivered bytes only, so it could not show this.
*Decides:* (a) the metric's definition; (b) whether the excess is our sender's or the relay's, and its fix. *Plan.* (1) Define, with its floor in theory: UDP bytes sent ÷ frame bytes the
reader needed, split into headers, resent after loss, and frames nobody showed; server CPU beside it, because fewer bytes is not always less work (packets, crypto, reads). In
`docs/glossary.md` once. (2) The numbers from quinn's own counters (`udp_tx`, lost bytes), in the telemetry build and in the transport rig, checked against
the relay's count. (3) The cause at 150 ms: quinn's `bbr` start-up and its bursts against the kernel's, theory from both sources first; then the same visit
through `netem` or a second shaper, at queues of 100 and 400 ms, and with the send window and pacing varied one at a time. *Rule:* a change is proposed if it
brings the bytes down by 10 % or more with F, J and G tied or better. No change of default here.

### FAST-LINK-DESIGN

*The owner, 2026-12-22:* why not a host with more bandwidth. *Decides:* which open transport claims a link above 100 Mbit/s would change, and the smallest run that settles them. *Theory
first:* per arm at 100, 300 and 1 000 Mbit/s and at 5, 40 and 150 ms: what binds (link, windows: `STREAM_RWND`, the send window, Chrome's; the controller; Chrome's receive path, `rig-limits.md` §1; decode), and
the floor in time for a fill, a jump and the gap. Then the rig: arms, order, checks that the host and the client are not the limit, bytes sent (SENT-BYTES's definition), a real path's own queue against the relay's. The host is one with 1 Gbit/s or more
that the owner names at the run: nothing here names, reaches or changes a host. If theory says every arm ties, say so and propose no run.

### FAST-LINK-DESIGN-FIX

*Plan.* Close `docs/queue/FAST-LINK-DESIGN-REVIEW/findings.md` on `claude/fast-link-design` (PR 625), in place, theory only, nothing on a host:
* **B1**, simplest first: P2 and P3 restated so the theory makes them. The run reads the browser's receive cost per MB (check 2) and
  predicts each arm's F per cell from that measured rate through `floors.py`; refuted on F outside a stated band of that prediction;
  the outcomes keyed to the measured rate, not to a fixed ratio. P3 with WT's round trips to the first byte as a range, or reported only.
* **M1** (which machine each receive rate is from), **M2** (the exact series' decode, `link-profiles.md` §2, in §2 and §6's scope),
  **M3** (tests that kill the five surviving mutants; the page lists its mutants), **m1 to m4** as the findings word them; nothing else.
Checked by: `floors.py` regenerates `floors.txt` and every number on the page; the findings' 15 mutants and the new ones killed; the
diff touches only those lines, the tests and the model.

### FAST-LINK-DESIGN-FIX-REVIEW

Blind, §Reviews: each finding closed or argued, the mutants redone, nothing else changed; "ready to merge: branch, commit" or the fix rows.

### HTTP3-SWITCH-EMULATED

*Owed by* `switch-event-order.md` question (3): does a page's HTTP/3 `fetch` in progress survive a switch, on a server that accepts a moved connection.
*Plan.* Chromium's source first (which sessions migrate, on which signal, behind which flags and defaults), then the emulator with `mobile_data_always_on` at 0: the rig's HTTP/3 `GET` path
in our server, 20 switches each way, WebTransport beside it. *No* closes HTTP/3's phone cell; *yes* keeps it, with its smallest form.

### HTTP3-SWITCH-EMULATED-FIX

*Decides:* whether a page's HTTP/3 `fetch` survives a Wi-Fi drop that finds **no** cellular network up, the phone's case
(`docs/queue/HTTP3-SWITCH-EMULATED-REVIEW/findings.md` M1). *Plan.* The cell of `http3-switch.md` unchanged but one step: before round 0, every
package holding a `REQUEST` for `CELLULAR` in `dumpsys connectivity` disabled (`pm disable-user --user 0`; the first run's was the search
app), listed in the rows; cellular read down while Wi-Fi is default before each drop, a round whose drop finds it up is void and
reported. Pre-registered as a dated section of `http3-switch.md` pushed before the first counted run, its predictions from
`OnNoNewNetwork`'s 10 s wait (*carried* when cellular is up within it, *failed* past it), 20 rounds. *Then* m1 of the findings (label
or read the one inference), the verdict and the design line by the result. A workflow push refused ends the row `blocked`.

### HTTP3-SWITCH-EMULATED-FIX-REVIEW

Blind, §Reviews: M1 and m1 closed or argued, the rows recomputed, nothing else changed; "ready to merge: branch, commit" or the fix rows.

### NATIVE-HARNESS-CLOSE-FIX

`claude/native-switch-harness` `run.rs:267` closes the old connection before it dials the new one: the fault NATIVE-SWITCH-EMULATED fixed on its own branch. The same fix, a test that fails without it, the
client rebuilt in CI with its checksum.

### STAND-IN-AUDIT

*The owner, 2026-12-22:* use the real thing whenever the question is about it. *Plan.* Over the decisions still open and those the release rests on (`docs/defaults.md`, `docs/transport/design.md`, `docs/client/design.md`,
the last three queues): which rest on a stand-in (a lab page, a lab client, a relay's link) for a claim about the product's viewer or a real network. Per case: what the stand-in lacks, whether theory says it changes
the verdict, the cheapest run on the real one. Ranked; at most ten; no new run here.

### STAND-IN-AUDIT-FIX

*Plan.* Close B1 of `docs/queue/STAND-IN-AUDIT-REVIEW/findings.md`: the page's ranking rule and its order disagree (shipped
defaults 5 and 6 sit below open decisions 2 to 4). Simplest first: reorder by the stated rule; or, if the order as given is
the better one, restate the rule as applied with its reason. Renumber the table and sections; the plain-words section
follows the new top three. m1 to m5 in the same edit where each is a line. Checked by the review reading the rule against
every row's *decision* column. No new case beyond m3's, no run.

### STAND-IN-AUDIT-FIX-REVIEW

Blind: B1 closed (the rule and the order agree, row by row), m1 to m5 each closed or said why not, nothing else changed
(`git diff` of the page against `e071ad929`).

### FINDINGS-WITHOUT-ACTION

*The owner, 2026-12-22:* a problem is found and nothing follows. *Example:* `transport-conclusions.md` already said quinn's pacer makes any BBR window-limited; the doubled packets at
150 ms may be that. *Plan.* Sweep `docs/` at `claude/release-v0`, the studies on `claude/release-gather-studies` and the Results of `docs/queue/`: each measured or sourced finding that says the
product wastes or loses something (time, bytes, CPU, memory, a failure) and has no fix, no row and no decision against. Checked in today's code that it still holds. Ranked by what a reader gains. Append the fix rows, with reviews, of
those whose fix is clear, at most eight; the rest one line each with what decides them.

### The waste brief

*The owner, 2026-12-22:* the server sending twice the packets that arrive was found by chance; look for others on purpose, project-wide and inside each part. *Method.* For the area, **theory first**: the least work a
reading session can need (bytes, packets, requests, round trips, reads, copies, wake-ups, allocations, CPU, memory held, idle time while the next stage waits). Then what the product does, **counted, not timed**, on the real product
with its own telemetry, `strace`, `perf` or the browser's trace, over the same session: open, scroll, jump, fill, stop. One table: resource, floor, counted, ratio. Every ratio above 1.2 is explained from the code: needed (why), or waste (its fix, what it
gives a reader or the server, its risk). Go down to the module: name the function. What an earlier study already explains is cited, not redone. A waste with a clear fix gets a fix row and its review (at most three an area); a
fix is adopted only by an interleaved run. *Areas:* **TRANSPORT** `server/src/transport`, quinn's settings, CPU a MB against a stock HTTP/2 server (`session-cost.md`: 5 to 7 times; why), buffers held a session; not the sender's excess (SENT-BYTES).
**DISK** `server/src/media`, `common/`: reads, read-ahead never used, copies, threads, each reader the product can pick. **CLIENT** `client/transport`, `client/view`, `client/viewer`: asks,
messages between workers, copies of a frame, frames fetched and never shown, the persistent cache. **DECODE** `client/decode`, `client/paint`, frame memory: decodes thrown away, idle decoders, copies to the GPU. **OPEN** from the link to the first
picture: requests, round trips, bytes of scripts and WASM, what is fetched and not used; the images' size and start. Ingest is left out (the owner: not now).

### WASTE-TRANSPORT

By §The waste brief of this file (read it whole); area TRANSPORT.

### WASTE-DISK

By §The waste brief of this file (read it whole); area DISK.

### GOODBYE-ENDS-FILL

*Plan.* Appended by WASTE-DISK (`docs/queue/WASTE-DISK/page.md` §Result): a fill reads and sends on after a
WebSocket reader's Close, up to 66 frames (10.8 MB) in its stop cells, because `forward` in `server/src/transport/server.rs`
turns the goodbye into no ask and `steps` polls with `asks.try_recv().ok()`, which reads a closed channel as "no ask".
Decides: whether the goodbye ends the session at the next frame. Options, simplest first: (a) `Ok(None) =>
Command::EndSession` in `forward`; (b) `steps` ends when `try_recv` says `Disconnected` (also covers a reader that
stopped any other way). Ruled out by: a client that finishes its control stream while still wanting a fill
(`docs/WIRE.md` *A goodbye is not an error* says that is a goodbye; grep both clients for a FIN or a Close sent before
leaving). Checked by: a server test that a goodbye mid-fill ends it within one frame, on the WebSocket and on QUIC's
control-stream FIN, mutated (revert the line: it fails); `scripts/perf_counts.baseline` unchanged; then
`lab/waste-disk/count.mjs --only <fixture>/<cache>/stop` on the parent and on the fix, interleaved in `lab/order.mjs`
order, s164k and s2500k, warm and miss, 6 rounds each, its page pushed before the first counted row with the
prediction (frames read after the close ≤ 1 on the fix). Correct in place the comment on `forward` and
`docs/WIRE.md`'s line if either changes. The QUIC path's behaviour on a browser `close()` is counted if a browser
harness reaches it here (`lab/harness/cellcheck.sh`), else named as theory.

### GOODBYE-ENDS-FILL-REVIEW

Blind, §Reviews: the test mutated again, the stop counts recomputed from the rows, the page pushed before its rows,
nothing outside the brief changed; ends "ready to merge: branch, commit" or fix rows.

### WASTE-CLIENT

By §The waste brief of this file (read it whole); area CLIENT.

### WASTE-DECODE

By §The waste brief of this file (read it whole); area DECODE.

### PAINT-REUSE-FIX

*Plan.* Decided: whether a paint of a new frame of the same size, format and window keeps the window table and the three
textures instead of making them again. Evidence: `docs/queue/WASTE-DECODE/page.md` §Results (on this branch): each switch
re-allocates the frame's and the picture's textures and builds and uploads a 65 536-entry table whose key has not changed,
34–42 times a session where once is the floor. Options, simplest first: (1) in `client/paint/paint-worker.js`, the table
built and uploaded only when its key changes, the key extended by what `tableShape` and `windowTable` read of the frame
(bits, sign, components, depth cut), and the frame's and picture's textures made only when the size or format changes,
`texSubImage2D` into the kept ones; (2) nothing, if (1) changes no paint's time beyond noise. Checked by: `client/paint`
checks and `voi.test.mjs` pass; a new test that a frame of other bits, sign or components after another paints with its
own table, mutated (the key without bits must fail it); `lab/waste-decode/count.mjs` (on `claude/waste-decode`) on
`dbts_a1` counting one table and three textures a session; the paint's time a switch, before and after, interleaved on
one machine and quoted only between its arms. A bug with no trade-off: built.

### PAINT-REUSE-FIX-REVIEW

By §Reviews: the claims rerun, the mutants redone, the counts recomputed, nothing outside the paint module changed.

### IDLE-DECODERS-FIX

*Plan.* Decided: whether decoders with nothing owed are ended and started again on need. Evidence:
`docs/queue/WASTE-DECODE/page.md` §Results: after the fill, 3 decoders hold 38.7 MB (`dbts_a1`) to 95.2 MB (`dbts_b1`)
of WASM heap that never shrinks, and the exact series' downloader starts its decoder at the dial though no exact frame may
be asked (4.3 MB). The pool's resizing was measured for pace and not adopted (`docs/ARCHITECTURE.md` §The decoders,
*Follow the queue, measured*); memory after the fill was not counted there. Options, simplest first: (1) the exact
series' decoder started on its first ask; (2) a downloader's decoders ended once nothing has been owed for T seconds,
started on the next want; (3) nothing. What rules each out: the wait of the first exact frame (1) and of a jump after
the idle (2), measured on the product's viewer interleaved against today, and the memory held after the fill counted by
`lab/waste-decode/count.mjs`; a longer wait beyond noise rules an option out unless the owner takes the trade. Built as a
setting, the default unchanged; the page is pushed before its first counted run; a change of default is proposed, not
made.
*WASTE-DECODE-REVIEW M1 (12-22):* `count.mjs`'s waits pass at once on `dbts_b1` (they read the last progress event), so its
counts were read before the fill ended in 4 of 6 runs; count memory after the fill on `dbts_a1`, or on `dbts_b1` with
FILL-STOPS-SHORT's waits once pushed.

### IDLE-DECODERS-FIX-REVIEW

By §Reviews: the page before the run, the rows against the page, the claim inside its fixtures, each arm at its best.

### EXACT-DECODER-ON-ASK

*Plan.* Appended by IDLE-DECODERS-FIX (`docs/client/evidence/idle-decoders.md` §Not run, on `claude/idle-decoders`).
Decided: whether the exact series' decoder starts on its first ask (`decodersAtStart: false`, built, off) instead of at
the dial. Options, simplest first: (1) a lab `?exactOpts` read by `lab/viewer/levers.js` and spread into
`connectExact`'s options in `client/viewer/viewer.js`, one line each, refused for any key outside `LAB_KEYS`; (2) nothing,
the 4.3 MB left, if the first exact frame waits longer beyond noise. Checked by: the AV1 view pair of `dbts_a1` built by
`scripts/demo-series.sh`; a session of `lab/idle-decoders/session.mjs`'s shape (open, fill, idle, the lossless ask of
the slice shown, its wait to the exact frame shown, the exact downloader's decoders and heap before the ask) in both arms,
6 rounds interleaved, its predictions added to the page and pushed before the first counted row; the page's noise rule.
Fixtures and limits as the page's. Default unchanged; a change proposed, not made.

### EXACT-DECODER-ON-ASK-REVIEW

By §Reviews: the page's addition before its rows, the rows recomputed, the lever refused outside `LAB_KEYS`, the claim inside its fixtures.

### IDLE-DECODERS-FIX-2

*Plan.* Decides nothing new: closes B1, m1 and m2 of `docs/queue/IDLE-DECODERS-FIX-REVIEW/findings.md`, on `claude/idle-decoders` (PR 646):
* **B1**: a decoder owed the next frame of its group is not idle: `&& !holdsAGroup(d)` in `idle()`'s `decoders.every(...)`
  (tried in the review), with a test "a group's next frame on the wire past `idleDecoderMs` is decoded, not failed"
  (`groupLength: 4`, frame 0 decoded and acknowledged, frame 1 held on the wire past T; the review's `group-probe.mjs`).
* **m1**: a test that a frame queued inside T keeps the pool and is decoded; then one of the two guards (`dispatch`'s
  `clearTimeout`, the timer's `idle()` recheck) dropped if the test still kills the other's removal.
* **m2**: one check that `startOnNeed: true` restarts one decoder, or the clause dropped.
* The page's §The settings and its scope name the group case; no rerun (nothing changes at `groupLength` 1).
Checked by: each new test fails on its reverted fix; the client suites and the gate green; nothing else changed.

### IDLE-DECODERS-FIX-2-REVIEW

Blind, §Reviews: B1, m1, m2 closed, each test shown failing on its reverted fix, nothing else changed; ends "ready to merge:
branch, commit" or, a second round past, `blocked` for the owner.

### EXACT-DECODER-ON-ASK-FIX

*Plan.* Decides nothing new: closes m1 and m2 of `docs/queue/EXACT-DECODER-ON-ASK-REVIEW/findings.md`, on
`claude/idle-decoders` (PR 646), after IDLE-DECODERS-FIX-2 (the same branch):
* **m1**: `Object.hasOwn(LAB_KEYS, k)` (and `PRODUCT_KEYS`) in place of `in`, in `lab/viewer/levers.js` and
  `client/transport/consumer.js`'s unknown-key check; a test each that `toString` is refused.
* **m2**: one check that `viewer.js` spreads `levers.exactOpts` into `connectExact`'s options, or one line in the page's
  §Option 1 saying why none is cheap and that the rows at `172ffda4b` are its evidence.
Checked by: each new test fails on its reverted fix; the client suites green; nothing else changed; no rerun.

### EXACT-DECODER-ON-ASK-FIX-REVIEW

Blind, §Reviews: m1, m2 closed, each test shown failing on its reverted fix, nothing else changed; ends "ready to merge:
branch, commit" or fix rows.

### WASTE-OPEN

By §The waste brief of this file (read it whole); area OPEN.

### SENT-BYTES-FIX

*Plan.* What SENT-BYTES's result says, by its rule: the smallest change that passes it, behind a test that fails without it; if the excess is the relay's, the relay is corrected and the transport pages' verdicts that rested on it are named and
re-run. `bbr-bound` is an arm there: COMPLEXITY-SUMMARY item 6's removal waits for this. A change of default is proposed, not made.
*Added 12-22 16:35, from SENT-BYTES's result:* the excess is ours (2.11 through the relay, 2.05 through a kernel qdisc, the kernel's `bbr` 1.07). Arms: today; `bbr-bound` (half the bytes and CPU, jump and gap better, the whole fill 1.5 to 1.8 % slower on the kernel link); and **the cause itself**, the pacer
following BBR's own rate and not 1.25 × window ÷ round trip. `transport-conclusions.md` set "a pacer patch alone" aside before this was measured: say from its text whether that reason still holds, before building. Theory first on 40 and 150 ms, shallow and deep queues, random loss. The trade between a slower whole fill and half the bytes is shown to the owner, not decided.
Also here: a jump makes the server write about 29 % more frame bytes, because frames asked again are written twice; with JUMP-WAIT-FIX's change in, count it again, and fix what is left.

### SENT-BYTES-PAGE-FIX

*Plan.* From `docs/queue/SENT-BYTES-REVIEW/findings.md` B1, M1, m1 to m6. Decided: the page and `design.md` only, on
`claude/sent-bytes` (PR 633), no new run. Simplest first: (1) B1: `docs/transport/design.md`'s `bbr` option states the
40 ms overflow as measured (share of QUIC visits, their ratio, `exact-frames-under-loss.md` §11 and its `c40` rows) in
place of "none at 40 ms"; `sent-bytes.md` §9 gets a dated correction of §1's, §3's and the scope's 40 ms reading
(measured, from those rows), saying §3's 2 × BDP theory misses those visits; §1–§8 stay as pre-registered. (2) M1: P7
reads refuted (favourably). (3) m1 to m5 in the page's words; m6 a test that fails when the relay's `lost` term is
dropped, mutated. Checked by: the review recomputing the 40 ms counts from the rows; `checks.test.mjs`; nothing else
changed.

### SENT-BYTES-PAGE-FIX-REVIEW

Blind, §Reviews: B1, M1 and m1 to m6 closed as the findings ask, the 40 ms counts recomputed from the rows, the new test
mutated, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### PHONE-CONTROLLER-CELL

*From* STAND-IN-AUDIT case 1: `bbr` is the default from simulated links with random loss, while the one real phone link favoured `cubic-restart` in 9 of 10. *Plan.* The smallest cell that settles the default on the phone, with ranked streams:
`bbr`, `cubic-restart` and what SENT-BYTES's result proposes, on Wi-Fi first (no mobile data), then mobile inside the 25 GB; fill, jump, bytes sent. Theory first. Added to the sittings' page by importance; also there, the minor
findings m1 to m3 of PHONE-SHORT-SITTING-REVIEW.

### PHONE-CONTROLLER-CELL-FIX

*From* PHONE-CONTROLLER-CELL-REVIEW's B1, B2 and m1–m4 (`docs/queue/PHONE-CONTROLLER-CELL-REVIEW/findings.md`). *Plan.* Decided: the page's
rule and the tools only; the cell, its arms and predictions stay. B1: §Sitting C's rule bounds the times as well as testing them, simplest first
(a) median F and J ratios against `bbr` at most 1 + δ on each link, δ named with its reason, (b) also refused when slower in more than half the
pairs; the page says what each does on a true tie; `controllers.py` reports what the rule reads; §Sitting C re-pushed, its commit cited. B2:
`across_switch()` splits at `issued`, as README §Cell S and the page say, with a test whose step falls between `issued` and `s`. m1 tests for
`EARLY_S` both ways and the earliest row not first; m2 the header from `client_family` (48 B IPv6); m3 a clock-offset check at the sitting's
start or `--offset`; m4 which of `--most-mb` and the derived 3.5 GB binds. Checked by: each new test broken once; the three test files and
the comment budget pass; nothing outside the findings changed.

### PHONE-CONTROLLER-CELL-FIX-REVIEW

Blind, §Reviews: B1's rule re-read against the owner's "not slower on any of the times" and pushed before any row; B2's test mutated; m1–m4
each traced. Ends "ready to merge: branch, commit" or fix rows.

### NATIVE-PARTS-SURVEY

*The owner, 2026-12-22:* the list of app routes is short; how can the page's code keep working while the transport, or any other module, is native, **without building a bridge**. *Start from*
`candidate-discovery.md` and `local-link-cost.md` on `claude/release-gather-studies`; do not redo them. *Plan.* Organised by where the boundary sits, not by framework: (a) the page unchanged and a link on the device; (b) native functions called from the page's own JavaScript, memory shared or copied (each WebView's
own means, and engines whose native modules share memory with JavaScript); (c) an engine we ship (GeckoView, a Chromium build, others) whose own WebTransport is made to move, the page unchanged; (d) one source for both: the client's modules in Rust, to WASM for the browser and native for
the app, with the page's or a shared UI; (e) the browser and a helper app; (f) all native. These are leads, not facts: official sources verbatim. Per option: what is built and by whom it is maintained, copies and CPU a frame, what may move to
native later without redoing the boundary, Android and iOS each, app store rules, size, what is lost, how it falls back to the browser. Eliminate only on a sourced hard constraint. End: the two or three worth a trial, the smallest trial of each on an emulator, and one plain page that teaches how each works.

### The removals brief

*Decided by the owner, 2026-12-22:* COMPLEXITY-SUMMARY's items 3, 4 and 12, as recommended there. **LAB-OUT-OF-PRODUCT**: item 3's list behind `lab-levers` or into `lab/`, the stall arm kept in the lab build; what JUMP-WAIT and
SENT-BYTES run on keeps working. **AV1-UNUSED-OUT**: only what item 4 says goes now, 4:2:0 grey and the spatial-layer walk. **UNUSED-CODE-OUT**: item 12's list; first check again that nothing reaches each piece; what the Rust ingest will need (it becomes the
product's one, later) stays and is named. Each: lines removed, the tests that covered it, the absence shown, CI's gate green; no behaviour of the product changes.

### LAB-OUT-OF-PRODUCT

By §The removals brief of this file.

### AV1-UNUSED-OUT

By §The removals brief of this file.

### UNUSED-CODE-OUT

By §The removals brief of this file.

### MINOR-DEFECTS-FIX

*Plan.* The defects DEFECT-HUNT found and no row fixed (its page, the five minor ones): each still true in the release's code, a test that fails first, the fix, or the reason to leave it.

### The findings' fixes

*From* FINDINGS-WITHOUT-ACTION (`docs/queue/FINDINGS-WITHOUT-ACTION/page.md`, read it first: the finding, its source and the code lines are its row there). Each: the smallest change, behind a
test that fails without it (mutated); a fix that claims a reader's time is adopted only by an interleaved run on the product, its page pushed before the first counted run; no change of default made, only proposed;
fixtures and limits named. Rows touching `client/transport/downloader.js` (the first three) say in their PR what they share with JUMP-WAIT and MINOR-DEFECTS-FIX.

### STALL-FROM-OLDEST-ASK

*Plan.* Page row 1. (a) The stall measures silence from the oldest work still owed, not the last ask: `issuedAt` set only when nothing was owed; (b) `quietMs` back to `deadlines.stallMs` once a new session delivers a byte,
as the dial's deadline already returns. Tests: at a reading pace (an ask every 250 ms, no byte) the stall fires by 3 s; after a re-dial that delivers, the next dead path is found at 3 s. Then the handover tool's dry run
(`connection-migration.md` §its cell, loopback) re-run, both arms interleaved: the re-dial at ≈3 s, not 6.45 s. Risk named: a slow frame on a slow link wrongly called dead (`ARCHITECTURE.md` §Detection by the bytes).
*Corrected (FINDINGS-WITHOUT-ACTION-REVIEW M1, 12-22)*: (b) changes the documented rule "each re-dial that silence causes doubles the wait for the next"
(`ARCHITECTURE.md:1665-1666` at `claude/release-v0` `55da266aa`). What it removes is measured there: "three stalls, each waiting out `stallMs`, and the wait
doubles after each re-dial it caused … so the third costs 12.8 s", +22.5 to +25.4 s on a ~25 s, 61 MB fill (`:1753`, `:1757-1760`). The risk it adds, first left
unnamed: the `radio` cell's false re-dials ("a false re-dial in 3 of 7, all completed", `:1683`) recur at 3 s instead of backing off. So the interleaved run
also runs the `radio` and `slow` cells of `lab/session-survival/cells.sh`, both arms; rule, written before any row: (b) is kept only if false re-dials and
completions are not worse in either cell (count and completed of 7, each round paired), else (a) ships alone and (b) goes to the owner with its cells.
*WASTE-CLIENT-REVIEW M2 (12-22):* also clear `watch`'s timer when nothing is owed: it fires once ≈3 s after a fill
(`docs/queue/WASTE-CLIENT/page.md` R11); `lab/waste-client/count.mjs` counts R11 = 0 cold on the fix.

### EXACT-PAUSES-FILL

*Plan.* Page row 2; EXACT-BEHIND-FILL's §5 is the protocol's start, the owner's Amendment 12 the decision. The view's downloader pauses its fill while an exact frame is owed and resumes when it lands or fails; a jump's ask
is never held. Options simplest first: P (pause the fill's asks), P′ (pause only the keep part), B (bound the fill's bytes in flight) as the second arm. Interleaved against the release on the relay's LOSS, DEEP18, LTE and
CLEAN forms: the lossless picture's wait and the view's refill, rule written before any row. Adopted only if the wait falls and the refill's cost is named for the owner.
*Corrected (FINDINGS-WITHOUT-ACTION-REVIEW B1, 12-22)*: the plan above left out R, the owner's route, and rewrote an existing protocol. This row runs
`docs/design/exact-behind-fill.md` §5 (`claude/exact-behind-fill` `050087d5b`) as written: **arms** the release; P; B; P with B; P with R; and, in the
read-ahead cells only, P′ (P pauses the whole fill, P′ the keep part only). R is built on the client by the owner's call of 2026-12-12 (that file's §8): at
the pause each fill stream's reader is cancelled, a stream stop that ends that stream only; the server's half is in (`600b96832`, `docs/WIRE.md:31`).
**Cells** X during the fill (window preset) and during the keep part (read-ahead) on the relay's LOSS, DEEP18, LTE, CLEAN; the host cell is left out, as
this file runs nothing on the lab host, and the page says so as a limit. Williams order, 10 rounds a cell; §5's readings; **§5's rule unchanged** (P adopted
if the press improves beyond its interval on at least two of LOSS, DEEP18, LTE under window, no cell's J1 or first picture slower beyond its interval, the
refill cost reported; B and R each only if it adds to P on the same terms; P′ against P in the read-ahead cells). §4 is why R and B are run: "P alone may
gain little of the excess". The per-cell predictions are EXACT-PAUSES-PREDICT's, written by a session that runs nothing:
`docs/queue/EXACT-PAUSES-FILL/predictions.md` on `claude/work-ledger` at `ecc286040` (*corrected (EXACT-PAUSES-PREDICT-FIX, 12-22)*: first written at `0a45b742e`, before the review's B1, B2); the page cites them at that commit and writes none of its own,
and its §5 press under read-ahead is one of the two readings they cover. *Corrected (EXACT-PAUSES-PREDICT, 12-22)*: first written "The per-cell
predictions are on the page, pushed before the first counted run (§5 asks them of a session that does not run the row: a worker that writes them
itself says so as a limit)." §5's fixtures and limits are named in the result.

### REPLACED-DECODER-GROUP

*Plan.* Page row 3. In `replace`, a frame of the dead decoder that is not a keyframe is dispatched again from its group's keyframe (from the cache or its copy, else asked of the wire), so the new decoder decodes the group
through. Test first: G > 1, frame 0 decoded, the decoder lost holding frame 1; frame 1 must arrive, not be withheld. The contract rig's pin changes (`hidden-page-decode.md:71-73` names it): the PR names the changed
expectation for the owner.
*Corrected (FINDINGS-WITHOUT-ACTION-REVIEW M2, 12-22)*: a second way the same group is lost, first left out. `docs/av1/README.md:1722-1726`: "At G > 1 a
fixed bound loses whole groups on any CPU slow enough for one frame to take 2 s … Re-asking the group from its keyframe after a mid-group flush also
works" (proposed, not built); at 4× CPU "six slices stayed on their previews for the rest of the visit" (`:1729-1730`). Still holds: `client/decode/av1-webcodecs.js:47`
`STALL_MS = 2000`, the race at `:100`. The row covers both with one mechanism, the group asked again from its keyframe on the decoder that decodes next,
and one test each that fails first: (i) a decoder replaced mid-group, as above; (ii) a group flushed mid-way by the stall bound: its later frames arrive,
not withheld. Neither path is allowed to re-ask a group more than once a failure (no loop on a frame that never decodes).

### REPLACED-DECODER-GROUP-FIX (appended by REPLACED-DECODER-GROUP-REVIEW, 12-22: blocker B1; m1-m5)

*Plan.* From `docs/queue/REPLACED-DECODER-GROUP-REVIEW/findings.md`, on `claude/replaced-decoder-group` (PR 659), pulled first.
* **B1** first, test first: a group whose keyframe alone was on a lost decoder is not marked decoded-again, so a later mid-group
  failure in it is still decoded again from the keyframe. The test is `b1-probe.test.mjs`'s probe turned into a check (fails on
  `574f52385`); the fix the findings checked is `if (isKey(index)) return;` first in `fromKeyframe`. Mutate it.
* **m1**: a test pinning `isReference`'s two side conditions, or the simpler form; **m2**: the doc lines say once a group a visit;
  **m3**: `design.md`'s rule one line, the invariant only; **m4**: the retracted sentence marked in place, "a draft" dropped;
  **m5**: one line where the exact counters are defined.
Checked by: the node suite and the dispatch rig (ts) green, the new test failing on `574f52385`; nothing else changed; PR 659's body updated.

### REPLACED-DECODER-GROUP-FIX-REVIEW

Blind, §Reviews: B1 closed by a test that fails first and its mutant killed, m1 to m5 as worded, nothing else changed.
Ends "ready to merge: branch, commit" or fix rows.

### DAV1D-ON-NEED

*Plan.* Page row 4; the evidence page's form (c), about 13 lines over `av1.js`, `head.js`, `viewer.js`: no preload, each decoder probes WebCodecs with the layouts the metadata names while the session dials, dav1d
fetched only on a refusal, no `VideoDecoder`, or depth over 10 bits. Its owed rule (3) is re-read against an A/A pair of the reference arm; interleaved run, both routes (accepted, refused): first picture and bytes.
What it gives a phone whose WebCodecs refuses AV1: nil, said.

### DAV1D-ON-NEED-FIX (appended by DAV1D-ON-NEED-REVIEW, 12-22)

*Plan.* `docs/queue/DAV1D-ON-NEED-REVIEW/findings.md`. B1: `client/viewer/list.js` `DECODER_CODE.av1` gets dav1d's three files back
(`av1-dav1d.js`, `wasm/built/dav1d/dav1d.js`, `.wasm`), as on `55da266aa`, and `list.test.mjs`'s exception for `av1-dav1d.js` goes;
`head.js` and `av1.js` stay as built. The evidence page's scope sentence says an exact series and a view opened from the list keep
dav1d fetched as before (the list's warm-up); README unchanged then. m1: drop `viewer.js`'s `<= 10` guard (equivalent, shown) or a
test that holds it, the simpler. m2: one clause in the page's scope (a `--grey8 420` series is hinted `g8`), no code. Checked: the
list test fails with the files removed (mutant); `av1.test.mjs` and `list.test.mjs`; the gate's runnable steps. No rerun: the
view's cold path is unchanged by the fix.

### DAV1D-ON-NEED-FIX-REVIEW

By §Reviews: B1, m1, m2 closed as the findings file states them, the mutant redone, nothing else changed. Ends "ready to merge:
branch, commit" (not merged: this file's rows do not merge).

### DAV1D-ON-NEED-FIX-2 (appended by DAV1D-ON-NEED-FIX-REVIEW, 12-22)

*Plan.* `docs/queue/DAV1D-ON-NEED-FIX-REVIEW/findings.md` B1: `client/viewer/list.test.mjs` gets one line after the `dav1d` constant,
`assert.deepEqual(dav1d.filter((f) => !codeOf([view(8)]).includes(f)), [])`, with a one-line doc comment (the list warms dav1d's three
files for an AV1 view); no product code changes. n1, optional: one clause in the evidence page's 12-22 section (a depth with no probe
fetches dav1d once `av1-webcodecs.js` has loaded). Checked: the test passes; it fails with the list's glue and WASM removed, the WASM
alone, and the module alone (mutants); the gate's runnable steps. Second round: a blocker found by its review ends `blocked` for the owner.

### DAV1D-ON-NEED-FIX-2-REVIEW

By §Reviews: B1 closed as the findings file states it, the three mutants redone, nothing else changed. Ends "ready to merge: branch,
commit" or, a second round past, `blocked` for the owner.

### DECODER-REPIN

*Plan.* Page row 5. Re-pin emscripten to the 6.0.x of the measured `em6` glue with `wasmBinary` restored (the codecs page's recipe fix); a test that the glue asks one `.wasm`. Interleaved against today's build with an
A/A arm on one GitHub runner (§CI machines): decode time a frame on the projections and `ffdm_d`; adopted only where A/A spread is under the effect. The decoders' rebuild is in the gate (docker): CI's run read after the push.
*Corrected (FINDINGS-WITHOUT-ACTION-REVIEW B2, 12-22)*: "adopted only where A/A spread is under the effect" adopts per cell, and a pin is one build for every
set; it also replaced the written rule. The row runs P-EMSDK's rule as written, `docs/decode/README.md:3055-3056` (at `claude/release-v0` `55da266aa`; the review
cited `:3046-3048` at `822bfd511`): "adopt when ≤ ×0.97 on every set at 1× and 4× in ≥ 8 of 10 rounds and no fill over ×1.01", over P-EMSDK's sets, a frame,
a cold ask and a fill. The A/A arm only names the cells the runner can resolve; it adopts nothing. The page also names the owner's pending call: EMSDKNET's
verdict "the cells, for the owner" (`:3281`), not adopted on the codecs page "by its every-set rule" (`docs/codecs/README.md:163`). Where the rule fails, the
pin stays and the cells go to the owner.

### DECODER-REPIN-FIX

*Plan.* Appended by DECODER-REPIN-REVIEW (`docs/queue/DECODER-REPIN-REVIEW/findings.md` M1, m1, n1 to n3, n5). Decided: the
verdict stands (not adopted, the pin stays at 3.1.74); only the page's words change, in place, the first wording kept where
it was a claim (`docs/adr/disk-access.md` §2). M1: the owner paragraph says three 1× frame cells are faster beyond A/A
(931×2124 ×0.982, synthesized 2D ×0.977, full-field ×0.940), short of 8 of 10 rounds, none slower beyond it. m1: the
resolved cold-ask cell's direction (above delA's band) and that its band excludes 1.00. n1 the stray last line; n2 the
`VOID` rule that drops `g512`'s fills, both readings; n3 run 51140787368; n5 no queue row name on the page. The line
doc's sentence and the codecs row follow M1 if they repeat it. No run, no code. Checked: `scripts/check_links.py`, each
number re-read against the findings' recomputation.

### DECODER-REPIN-FIX-REVIEW

Blind, §Reviews: each finding closed as the findings file states it, nothing else changed. Ends "ready to merge: branch,
commit" (not merged: the branch is not the pin) or fix rows.

### LIST-CONNECT-WORKER

*Plan.* Page row 6. A failed connect on a page opened from the series list ends that view's downloaders, as a failed dial already does (IDLE-WORKER-FIX). Test first: a connect that rejects leaves no downloader worker.

### EXACT-CONNECT-WORKER

*Plan.* Appended by LIST-CONNECT-WORKER-REVIEW (`docs/queue/LIST-CONNECT-WORKER-REVIEW/findings.md` m1, n1). Decided: a failed
`View.connectExact` stops its downloader, as a failed `connect` does. Simplest first: the `terminate()` moves from `connect`'s
`catch` into `#join`'s rejection, one place for both; ruled out only if a joined downloader must outlive a failed join (then say
which). Test first: a lossless connect that rejects leaves only the view's own downloader (by `lab/page-open/stale-port.mjs`'s
counting, or a unit test with a stub worker), failing before the fix; and a join that succeeds keeps its downloader (n1). Mutants:
the move undone; `.finally` for `.catch`. Checked: `stale-port.mjs`'s three cases still ok, the client unit tests, the comment budget.
What it gives a reader: nil on screen; no idle worker left on a page whose lossless series failed to connect.

### EXACT-CONNECT-WORKER-REVIEW

Blind, §Reviews: the test fails before and passes after, both mutants killed, nothing else changed. Ends "ready to merge:
branch, commit" or fix rows.

### FINDINGS-WITHOUT-ACTION-FIX

*Plan.* Each finding of `docs/queue/FINDINGS-WITHOUT-ACTION-REVIEW/findings.md`, in place, first wording kept where it was a claim
(the model `docs/adr/disk-access.md` §2). B1: EXACT-PAUSES-FILL's brief runs `docs/design/exact-behind-fill.md` §5 as written
(`claude/exact-behind-fill`): the release, P, B, P with B, P with R (R's client route: each fill stream's reader cancelled at the
pause), P′ in the read-ahead cells; §5's rule; the host cell left out as this file's limit, said. B2: DECODER-REPIN's brief runs
P-EMSDK's rule as written (`docs/decode/README.md:3046-3048`), the A/A arm only to name the cells the runner resolves; the page
names the owner's call on the EMSDKNET cells. M1: STALL-FROM-OLDEST-ASK's brief cites `ARCHITECTURE.md:1753-1760` and adds the
`radio` and `slow` cells, rule: false re-dials and completions not worse. M2: REPLACED-DECODER-GROUP covers a group flushed
mid-way (`av1-webcodecs.js` `STALL_MS`), one test each. m1 to m3 on the page; m4: read the integrity check's six findings at
today's code and keep, row or exclude each with its reason. The three stale doc lines (m2) on `claude/findings-docs-fix`. Checked:
`scripts/check_links.py` on the branch; each brief re-read against its source.

### FINDINGS-WITHOUT-ACTION-FIX-REVIEW

By §Reviews: each finding closed as the findings file states it, the four briefs against their sources, nothing else changed.

### MENDED-FRAME-TEST

*Plan.* `docs/queue/FINDINGS-WITHOUT-ACTION/page.md` §The integrity check's six findings, row 2. `client/decode/decoder.js` `checked` decodes a
mismatched frame once more on another route and keeps that picture; no test holds it: the mutant returning the first route's samples as exact
(`return { ...r, exact: true }` on the second match) passes every client test (12-22). Smallest change: one test in `decoder.test.mjs` with a stub codec
whose first route gives wrong samples and whose second gives the right ones: the consumer gets the second picture, `exact: true`, `mismatchOn` the first
route; and one where both are wrong: `exact: false`, both routes named. Mutate: the first-route mutant, `exact` flipped, `mismatchOn` dropped, the avoided
route not passed; each fails. No product change. Gate `--brief`; CI read after the push.

### MENDED-FRAME-TEST-REVIEW

By §Reviews: each mutant re-run fails the new test; the test's claim as its doc comment states it; nothing but tests changed.

### The client's wastes (appended by WASTE-CLIENT, 12-22 15:50)

The counts, the functions and the harness: `docs/queue/WASTE-CLIENT/page.md` (R6, R8, R9) and `lab/waste-client/` on
`claude/waste-client` at `8a5abc31b`. Each row: the change behind tests that fail on its parent (mutated); the page's
harness re-run on parent and change, interleaved in a seeded order, 5 rounds or more, the resource's count and the
thread's busy samples; first picture and fill timed interleaved against the parent on the same host, and a slowdown
blocks it (the standing rules); `docs/client/design.md` and the evidence it moves updated in the same commit.

### WANT-ORDER-ONCE

*Plan.* `client/view/controller.js`: `#arrived` computes the want order (`#have` → `want()` → `#parts` → `wantOrder`, and
`#fillSize` → `#parts`) two to three times a frame landed: 1 792 sorts a session where 33 do, 57 % of the view
worker's busy samples. Simplest first: (a) `want()` keeps the order and its decoded count it computed, and `#have` and
`#fillSize` read them; `#have` stops calling `want()`, whose `#heldGroups` side effect then happens only on a want;
(b) only if (a) leaves `#have`'s filter visible, a held count kept as frames are put and let go. Checks: a test that the
store's want sequence and the progress events are unchanged over a scripted session (groups of 1 and of g > 1, a turn,
a lost frame's rewant, an exact slice failed); a test that `wantOrder` runs once a want, failing on the parent.
Expected: `wantOrder` ≈ shows + 2; the view worker's busy samples about halved.

### KEPT-PASS-ON-NEED

*Plan.* `client/transport/downloader.js` `serveKept` runs from every `pump` and `serveWant` (1 803 passes a session,
3 a frame) and each filters the whole decode order (`owed`, 810 776 callbacks), 26 % of the downloader's busy samples
cold, 38 % reopen. Simplest first: (a) no pass when no frame of the decode order is kept and not in hand, and none was
read for a want (cold: none ever); (b) a pass only when the want changes, a cache write or read ends, or a decoder
frees: the set of the order's kept, unheld frames kept beside `decodeOrder`. Rules kept: cache-plan.md §11.16 (the
want's next frames read in its order, at most as many as the decoders take). Checks: the downloader's cache tests,
the order of reads unchanged on a scripted reopen and a jump; a test counting passes, failing on the parent.
*WASTE-CLIENT-REVIEW M1 (12-22):* `serveKept` is also the only re-rank of the queued frames by a new want
(`downloader.js` `queued.sort`): (a) keeps it on a want change, and a test checks the decode queue's order after a cold jump.

### KEEP-SET-BESIDE-ORDER

Appended by KEPT-PASS-ON-NEED (12-22 17:40): its (a) removed the cold pass (`owed` 810 776 → 600, `serveKept` 16.6 % → 0 %
of the downloader's busy samples) and left the reopen's unchanged, 22.7 % (`claude/work-ledger:docs/queue/KEPT-PASS-ON-NEED/read.txt`;
`docs/client/evidence/cache-plan.md` §11.17 on `claude/kept-pass-on-need`). *Plan.* On a reopen every frame of the want is kept
until read, so `keptForWant` stays set and each event filters the whole decode order. Simplest first: (a) the pass walks
`order` (the want's frames not in hand, in its order once `unqueue` re-inserts at its place, not at the end) plus the queued
and reading frames, not `decodeAt`; (b) only if (a) still shows: the want's kept, unread frames kept as a set beside the
order, updated where `order`, a read and a cache write change it. Rules kept: cache-plan.md §11.16 and §11.17. Checks: the
downloader's tests (S1–S14 unchanged); a test counting `owed` on a reopen of 200 kept frames, failing on the parent; the read
order on a scripted reopen and a jump unchanged. Expected: reopen `serveKept` below 5 % of the downloader's busy samples.

### KEEP-SET-BESIDE-ORDER-FIX

Appended by KEEP-SET-BESIDE-ORDER (12-22 20:46): its (a) cut the reopen's `owed` looks 808 216 → 115 495 but `serveKept` only
22.4 % → 15.4 % of the downloader's busy samples, short of its 5 % (`claude/work-ledger:docs/queue/KEEP-SET-BESIDE-ORDER/read.txt`;
cache-plan.md §11.18 on `claude/keep-set-beside-order`). A diagnostic variant at 6 looks a pass still showed 14.4 %
(`.../KEEP-SET-BESIDE-ORDER/diagnostic/`): the looks are no longer the cost, so §11.17's option (b), a set of kept, unread
frames, would not remove what is left. *Plan.* First locate it: one reopen of the waste count's harness with a line-level
CPU profile of `serveKept` (its own scans over every record and both queues, the queues' sort and rebuild, `keptForWant`'s
scan of the records) against what it starts (`fromCache`, the cache read's synchronous part), pushed as the row's first
finding. Then, simplest first: (a) if the scans dominate, bound each to the frames in hand the want names (the queues and
the reads in flight, not every record); (b) if the reads it starts dominate, that is the read's cost, not the pass's: say so
in cache-plan.md and end with nothing to cut. Rules kept: cache-plan.md §11.16 to §11.18. Checks: S1–S15 unchanged; a test
failing on the parent for whatever is bounded; the protocol of `KEEP-SET-BESIDE-ORDER/page.md` with its own decision, pushed
before the counted run. Expected under (a): reopen `serveKept` below 5 %.

### CACHE-WRITE-NO-COPY

*Plan.* `client/transport/cache.js` `store` allocates the file (bytes + 8) and copies every frame's coded bytes into it
to append the digest: one whole copy, 158 MB a cold visit of the page's series. Simplest: two `write` calls on the one
writable, the bytes then the 8-byte big-endian digest; `close` still commits the file whole (the writable's swap file),
so a crash between them leaves no listed frame. Checks: the stored file byte-identical to the parent's; a refused
or full store still falls back to memory; the copy counter (`lab/waste-client/probe.js`) shows `cache.js` gone.


### CACHE-WRITE-NO-COPY-FIX

Appended by CACHE-WRITE-NO-COPY-REVIEW (`claude/work-ledger:docs/queue/CACHE-WRITE-NO-COPY-REVIEW/findings.md`, read it
whole). *Plan.* B1 only: CI's gate on `196204a61` (run 51160301651, branch `claude/release-cache-write-no-copy`) fails at
"every line doc in docs/lines/ is at most 12 288 bytes": the row's entry takes `docs/lines/client.md` from 12 282 to
12 527 bytes, and no later gate step ran. Simplest: say the entry in one short line, or fold it into the file's PR list,
so the file is at most 12 288 bytes; the code and test untouched. Checked by: `wc -c`; the commit pushed to both
`claude/cache-write-no-copy` and `claude/release-cache-write-no-copy`, and CI's gate there read green on that commit.

### CACHE-WRITE-NO-COPY-FIX-REVIEW

Blind, §Reviews: B1 closed, CI's gate green on the new tip, nothing else changed. Ends "ready to merge: branch, commit" or
fix rows.

### WASTE-TRANSPORT-FIX

Appended by WASTE-TRANSPORT-REVIEW (`claude/work-ledger:docs/queue/WASTE-TRANSPORT-REVIEW/findings.md`, read it whole).
*Plan.* Decides nothing new: the page says only what its rows show. Simplest first, no new run: correct in place on
`claude/waste-transport`, each correction a dated note where the text was (`docs/adr/disk-access.md` §2 the model).
B1: the memory rise against a fresh server's first loopback session (15.3–16.3 MB exact, 8.8–10.9 view, from
`counted.jsonl` and `split.jsonl`), so the held memory is not shown to be the slow link's; rescope the floor, the
ratios, the 5 000-session products, the plain words, the `design.md` line and the line doc; the lever's effect on a fast
link unmeasured. B2: the relay's loss (46–77 % view, 58–64 % exact, of datagrams sent) and MTU 1 200 (33 of 36 visits)
named as the fixture. B3: the `send_window` quote verbatim from quinn-proto 0.11.19, with its "Slices of larger
allocations" sentence. m1–m6 as listed. A new run only if a correction cannot be stated from the rows; then its page
first. Checked by: `summary.py` reproducing every number quoted; `scripts/comment_budget.sh`; the gate where the
container can run it, else named.

### WASTE-TRANSPORT-FIX-REVIEW

By §Reviews.

### WASTE-TRANSPORT-UNITS

Appended by WASTE-TRANSPORT-FIX-REVIEW (`claude/work-ledger:docs/queue/WASTE-TRANSPORT-FIX-REVIEW/findings.md`, read it
whole; n1–n4). *Plan.* Decides nothing new; no new run. Correct in place on `claude/waste-transport`, each a dated note
where the text was (`docs/adr/disk-access.md` §2 the model), in `transport-waste.md`, and `design.md` and the line doc
where they quote the same numbers. n1: `hwm_rise_kb` is KiB (`/proc` `VmHWM`); quote the memory in MB (×1.048576) or
label it MiB, and recompute the ratios and the 5 000-session products. n2: the loopback ratio on its own floor (the
frame plus under 0.1 MB), apart from the relay's. n3: the plain words say "memory", not "frames", and "a fresh
server's session". n4: ACKs 350–354. Simplest first: label MiB where a number is quoted and convert only where it is set
against a decimal MB. Checked by: every changed number recomputed from `lab/transport-waste/rows`; no other text moved.

### WASTE-TRANSPORT-UNITS-REVIEW

By §Reviews.

### WASTE-TRANSPORT-ROUNDING

Appended by WASTE-TRANSPORT-UNITS-REVIEW (`claude/work-ledger:docs/queue/WASTE-TRANSPORT-UNITS-REVIEW/findings.md` m1,
m2). *Plan.* Decides nothing; no run. On `claude/waste-transport`, in `docs/transport/evidence/transport-waste.md` only,
each a dated note where the text was: m1, L-on's exact median in MB is 16.9 (16 552 KiB = 16.949 MB), not 17.0, at the
two places it is quoted; m2, WT's exact range on the relay is 15.9–16.4 MiB (smallest row 16 328 KiB), not 16.0–16.4.
Checked by: both recomputed from `lab/transport-waste/rows/memory.jsonl`; no other text moved.

### WASTE-TRANSPORT-ROUNDING-REVIEW

By §Reviews.

### WASTE-TRANSPORT-LINE-DOC-TRIM

Appended by WASTE-TRANSPORT-ROUNDING-REVIEW (`claude/work-ledger:docs/queue/WASTE-TRANSPORT-ROUNDING-REVIEW/findings.md`
B1). *Plan.* Decides nothing; no run. `docs/lines/transport.md` on `claude/waste-transport` is 12 643 bytes, over the
gate's 12 288 (`docs/lines/README.md`); it crossed at `3574a5314`. Simplest first: finished entries leave the file (git
keeps them, the README's rule), the oldest finished first, until it is under 12 288 with room for the line's next
entries; ruled out only if every entry left is unfinished: then shorten the longest entries' clauses, no fact dropped
that is not in git or a linked doc. Checked by: the gate's line-doc step passes (`wc -c`); `check_links.py` resolves as
before; every entry removed is finished and findable in git (its commit named in the file's head); no other file moved.

### WASTE-TRANSPORT-LINE-DOC-TRIM-REVIEW

By §Reviews.

### WINDOW-FOLLOWS-CWND-FIX

Appended by WASTE-TRANSPORT (`claude/waste-transport:docs/transport/evidence/transport-waste.md` §6): by default a
session holds up to quinn's 10 MB `send_window` of frames on any link slower than the server (11.3 MB measured at
20 Mbit/s, 40 ms, view series), where its floor is the bandwidth-delay product plus a frame; the lab lever
`--send-window-follows-cwnd` held 3.7 MB with the fill no slower there.
*Plan.* Decides: whether the window that follows cwnd becomes the product's default for the memory a session holds.
Options, simplest first: (1) a smaller fixed `send_window`: ruled out unless it keeps the fill at the loaded round trips
of `link-conditions.md` (a 100 Mbit/s link at 0.7–0.8 s holds about 9 MB in flight); (2) the lever as the default
(cwnd plus the series' two largest frames before each frame). Checked by: a page pushed before the first counted run
(decision, outcomes, predictions); `lab/transport-waste/run.mjs` (`FRESH=1`, `RELAY=`) on three forms at least
(20 Mbit/s 40 ms; 100 Mbit/s with a deep queue at a loaded round trip; 5 Mbit/s with 1 % loss), arms default and
lever interleaved, counting peak memory a session, the fill's time and each ask's wait; adopted only if memory falls and
neither the fill nor an ask is worse beyond the arms' spread on any form. If adopted: the default flipped in
`server/src/transport/`, a test that fails without it (mutated), the gate green; the merge waits on the owner's word on
T3 (`docs/transport/design.md`). Not adopted: the page says why, and nothing changes.

*Added by WASTE-TRANSPORT-REVIEW (12-22 16:17):* the default's rise is the same on a fresh server's first loopback session (15.3–16.3 MB exact, 8.8–10.9 view) as through the relay, and that relay dropped 46–77 % of what was sent at MTU 1 200; so add a fast form (loopback, or 1 Gbit/s at 1 ms, no loss) to the three, and name each form's loss and MTU.

### WINDOW-FOLLOWS-CWND-FIX-REVIEW

By §Reviews.

### WINDOW-HELD-CAUSE

Appended by WINDOW-FOLLOWS-CWND-FIX (`claude/window-follows-cwnd:docs/transport/evidence/send-window-held.md`
§Results, PR 651): the window that follows cwnd was not adopted. It cut a session's memory 3–9 MB on seven of eight
cells, but a far ask during the fill waited +58 % on 20M exact (cwnd 0.42–0.48 MB in both arms), the fill took +13 % on
5M-loss view, and on 100M-deep view it saved nothing (W's cwnd at the end 1.2–23.5 MB; the lever has no upper bound).
*Plan.* Decides: whether a bounded, finer-grained window that follows cwnd is worth a rerun of that page's protocol, or
the memory stays quinn's default with the reason written. Options, simplest first: (1) the causes are the lever's build
(a window above 10 MB; a window re-set once a 2.1 MB frame, four cwnds): a variant `min(cwnd + ahead, 10 MB)` re-set
as quinn takes each chunk, rerun on the same four forms by the same page's §1 rule; (2) the cause is the far ask itself
(it waits behind the frames the re-asked fill puts first, not the window): then no window fixes it, and the page says
so. Checked by: the server's `ask written` debug line (cwnd, rtt a frame) and per-frame write and arrival times on
20M exact, 5M-loss view and 100M-deep view, D and W interleaved, 3 rounds each, a cause section pushed before its
rows with what each option predicts; no product default changes here.

### WINDOW-HELD-CAUSE-REVIEW

By §Reviews.

### WINDOW-HELD-CAUSE-FIX

*Plan.* Decides nothing new: closes B1, B2 and m1–m4 of `docs/queue/WINDOW-HELD-CAUSE-REVIEW/findings.md` on
`claude/window-held-cause` (PR 655), on the rows already pushed; no new run, the verdict's scope unchanged unless a
corrected number moves it. Options, simplest first:
* **B1**: `cause_summary.py` matches each `ask written` line to the row of its frame nearest it on the wall clock, the
  offset taken from asks with one row (the review's `cause_summary_nearest.py` is one way); `cause-summary.txt`
  regenerated; §Alignment's sentence restated from the corrected wire segments.
* **B2**: the 20M paragraph, the verdict and the plain words say what each segment shows: admit +390 ms is the ask
  waiting for room in W's window (smaller than the frame; its size, not its re-set), wire is fill bytes beside the ask;
  and, labelled *theory*, whether the bounded variant changes the admit.
* **m1–m4**: 5M-loss's summed fill `write_us` and loss ÷ sent reported against (1)'s prediction; the fill's measured
  rate (4.96–4.98 Mbit/s) for "4.4"; derived numbers labelled or added to the summary; the path bytes' join named as not
  reproducible from the branch.
Ruled out by: a corrected number that moves the verdict, which then says so in place. Checked by: the summary rerun
from the rows matches the committed one; every number on the page found in it or labelled *derived*; nothing outside
the page, the script, its output and the line doc changed.

### WINDOW-HELD-CAUSE-FIX-REVIEW

By §Reviews.

### WEBSOCKET-CLOSE-LAG

*Plan.* Appended by GOODBYE-ENDS-FILL (`docs/queue/GOODBYE-ENDS-FILL/page.md` §Result): over the WebSocket the server
reads and sends 0–61 frames (s164k) after the reader's `close()`, on the parent and on the goodbye fix alike; one traced
session shows the fill running at the link's pace for 19 ms after the `close()`, then stopping at once. Decides: where
those milliseconds go, and the fix. Options, simplest first: (a) the client's Close leaves late (undici's `close()`
behind its own receive work: a client-side `ss`/`strace` of the Close's write against the server's socket read shows
it); (b) the server's reader starves on the split stream's lock (`futures_util` `BiLock` in `websocket.rs`'s
`split`) while the writer never pauses: shown by the reader's own receipt time (a lab-only trace line or `strace -e
recvfrom,read` on the socket fd) landing well after the Close's arrival on the socket; fix candidates then: the
writer yields between messages, or reads the socket itself between frames. Ruled out by: the lag gone once timed at
the server's socket (then the client owns it; a page and no server change). Checked by: the cause shown on traced
sessions; the fix behind a test that fails first (a Close mid-fill read within one frame's write, server side);
then `lab/waste-disk/count.mjs --only <fixture>/<cache>/stop` (`claude/waste-disk`) parent against fix, interleaved
as GOODBYE-ENDS-FILL's `run.mjs` does, s164k and s2500k, warm and miss, 6 rounds, page pushed first with the
prediction (frames read after the close at the median ≤ 2 on the fix).

### WEBSOCKET-CLOSE-LAG-REVIEW

Blind, §Reviews: the cause's trace reread, the test mutated again, the counts recomputed from the rows, the page pushed
before its rows; ends "ready to merge: branch, commit" or fix rows.

### NATIVE-PARTS-SURVEY-FIX

*Plan.* Decides nothing new: corrects the survey in place. From `docs/queue/NATIVE-PARTS-SURVEY-REVIEW/findings.md`, on `claude/native-parts-survey` (PR 630):
* **B1**: add the app's scheme (`WKURLSchemeHandler`, Android's `shouldInterceptRequest`) as a WebView's own binary route, from `local-link-cost.md` §2.2 and §2.1 (copies, times, the main-thread hop), in §2 (or in §1 beside the loopback socket, saying which); correct §7's iOS cells and the plain-words "iOS sends only text" sentence, in place (`docs/adr/disk-access.md` §2's model). The Android-only copy-free claim stays.
* **m1 to m4** as the findings word them; nothing else.
Checked by: the diff touches only those lines; each new number equals `local-link-cost.md`'s; the N36 quote matches the page.

### NATIVE-PARTS-SURVEY-FIX-REVIEW

Blind, §Reviews: B1 and m1–m4 closed, nothing else changed. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### Reviews

Blind: the reviewer wrote none of the work. For a measurement: was the page pushed before the first counted run; are the rows what the page says; can the numbers be recomputed from them; does the claim stay inside the fixtures; is any arm below its best. For code: the claims rerun, the mutants
redone, nothing outside the brief changed, the simpler form looked for. End with "ready to merge: branch, commit" or the fix rows.

### WEB-IMAGE-SLIM

*Plan.* From `docs/queue/WASTE-OPEN/page.md` fix A. Decided: the web stage's base only. Simplest first: `deploy/Containerfile`
`web` stage `FROM ${REGISTRY}/nginx:1.29-alpine-slim@sha256:c9366b8c560169b101ca0e5422ed063b20779e6454c2326b9c9704225c9b0c08`
(1.29.8, the same release as today's pin); nothing else changes. Ruled out if the image's `RUN`, `entrypoint.sh` or
`deploy/check_equivalence.sh` needs a tool the slim base lacks: then name the tool, add it with `apk add --no-cache` and
the size it costs, or end with why not. Checked by: CI's image job and the gate's deploy-image check green on the branch
(no daemon is started here); the amd64 and arm64 compressed sizes read from the registry's manifests, parent against fix;
the container's start to the first `200` on `/`, parent and fix interleaved, 10 each, in a new workflow on the row's branch
(§Rules of this file, *CI machines*), as behaviour and relative order only. What it gives a reader: nil; a host 20 MB less
on its first pull and less unused code in the web container.

### WEB-IMAGE-SLIM-REVIEW

Blind, §Reviews: the base's digest is the index of 1.29.8-alpine-slim, the CI runs read, the sizes recomputed from the
manifests, nothing else in `deploy/` changed. Ends "ready to merge: branch, commit" or fix rows.

### OPENJPH-C-ABI

*Plan.* From `docs/queue/WASTE-OPEN/page.md` fix B, after DECODER-REPIN (the same build). Decided: the HTJ2K decoder's
binding only. Simplest first: `htj2k_decoder.cpp`'s `EMSCRIPTEN_BINDINGS` replaced by `extern "C"` exports in
`dav1d_wrap.c`'s form, `--bind` dropped from `inside.sh`, `htj2k.js` calling them, the manifest repinned from CI's
rebuild. Ruled out if `-fexceptions` or the C++ runtime keeps the glue above ~6 KB gz: then report the size and stop.
Checked by: the frame check bit-exact on the contract frames and the gate's decoder steps; the page pushed with its
prediction before the run (`openjph.js` ≤ 6 KB gz; a cold HTJ2K open's bytes −8 KB gz or more by
`lab/page-open/open-counts.mjs` at `claude/waste-open`); parent and fix interleaved on one cloud host, the decode time a
frame by `lab/decode-bench` not slower beyond its A/A spread. What it gives a reader: ~11 KB less on a first visit (theory),
a lighter decoder start.

### OPENJPH-C-ABI-REVIEW

Blind, §Reviews: the bit-exactness rerun, a mutant of the new exports killed by a test, the sizes recomputed, the page
pushed before its rows. Ends "ready to merge: branch, commit" or fix rows.


### OPENJPH-C-ABI-FIX (appended by OPENJPH-C-ABI-REVIEW, 2026-12-22: blocker B1; m1, n1-n3)

*Plan.* From `docs/queue/OPENJPH-C-ABI-REVIEW/findings.md`. Decided: the page's text and the owner's choice, not the code's
verdict ("not adopted as is" stands). On `claude/openjph-c-abi`, simplest first: (1) B1: the Verdict's *derived* chance
sentence corrected in place, as `docs/adr/disk-access.md` §2 corrects (the claim, what refutes it, the corrected claim):
the rule's null rate computed from `frame.json` by a script committed beside the rows (the review's `chance.py` is one;
expected resolved cells of 12 about 0.45, slow side about 0.27; two slow cells about 0.03), the compiled-body difference
(`readHeader` and `decodeLevel` inlined into one `decode`) named as theory, the owner paragraph restated (13.9 KB gz on
every first HTJ2K open against a probable 1-2.5 % slower decode on two of six sets); (2) m1: a node check that an empty
codestream throws and `grey-16.j2c`'s range equals `finish()`'s through the product's build, mutated (the review's
mutants A and D in `mutants.diff`); (3) n1-n3 if each stays one line; (4) `docs/lines/codecs.md`. Ruled out: a new
timing run (that is the owner's choice, pre-registered first). Checked by: the script reproduces the review's numbers;
the new check fails on mutants A and D; `comment_budget.sh`; CI's run on the branch read.

### OPENJPH-C-ABI-FIX-REVIEW (appended by OPENJPH-C-ABI-REVIEW, 2026-12-22)

Blind, §Reviews: B1's correction recomputed from the rows, m1's check mutated (A and D), nothing else changed. Ends
"ready to merge: branch, commit" or fix rows.
### FILL-STOPS-SHORT

*Plan.* Appended by WASTE-DECODE-REVIEW (`docs/queue/WASTE-DECODE-REVIEW/findings.md` F1, M1). Decided: whether the
view's fill stops short of its window after the reader scrolls back on a series larger than the memory window, and if
so why and its fix. Evidence so far (rows, not reproduced): on `dbts_b1` (50 frames, window 15), 4 of 6 sessions of
`lab/waste-decode/count.mjs` (open, 20 forward, `End`, 20 back, 5 s idle) end with the last progress at 11 (10) of 15,
no decode in the last 4.3–4.7 s, the view worker holding its 15-frame budget, and 19–22 wanted, cached and not decoded;
1 of 6 reaches 15 of 15. Steps, simplest first: (1) on `claude/fill-stops-short`, `count.mjs`'s waits read the view's
own state (`?strip=1`'s states or the controller's `have` asked at the time), not the last progress event, and wait
for the jump's slice to be shown; the page (decision, outcomes, prediction: "the fill completes in every round")
pushed before its first counted row; `dbts_b1` 6 rounds, the window's states read 5 s and 30 s after the scroll back.
(2) It completes every time: the finding was the stale figure; correct `docs/queue/WASTE-DECODE/page.md` in place and
end. (3) It stops short: name the function from the code and the view's and downloader's states (`store.js` `want`'s
`same` short-cut, `downloader.js` `serveKept`'s `unqueue`, the store's eviction on `put` are the first suspects, not
conclusions); the smallest fix behind a test that fails without it, mutated; `dbts_b1` re-run on the fix, interleaved
with its parent, 6 rounds each. Fixtures and limits as WASTE-DECODE's page; behaviour, not time. Check by: the rows
recomputed by the review; `scripts/perf_counts.baseline` unchanged unless the fix changes a count, and then named.
IDLE-DECODERS-FIX reads `dbts_b1`'s memory after the fill with these waits if they exist by then, else on `dbts_a1` only.

### FILL-STOPS-SHORT-REVIEW

Blind, §Reviews: the page before its rows, the rows recomputed, the test mutated again, nothing outside the brief
changed; ends "ready to merge: branch, commit" or fix rows.

### ISOLATION-NEED

*Found* by LAB-OUT-OF-PRODUCT (PR 637): `client/transport/consumer.js` `connect` refuses a page that is not cross-origin
isolated, saying "the cine's clock waits on a SharedArrayBuffer"; that clock (`wait`) is a lab's since PR 637
(`lab/frame-clock/sources.js`), and `docs/ARCHITECTURE.md` now says so and that nothing else is checked. *Plan.* (1) From the
code and the sources, quoted: what in the product still needs isolation (a threaded WASM build, `SharedArrayBuffer`,
`Atomics.wait`, the timer's resolution, the lab's `pixels: "shared"`), each with where it is reached. (2) What isolation costs
the deployment and a reader (the headers the deploy sets, what they refuse), from `deploy/`. (3) Then either the refusal's
reason corrected to the true one, or dropping the refusal and its headers proposed, behind a test that fails first; no
change of default made without the owner's word. Nothing run on a phone or the lab host.

### ISOLATION-NEED-REVIEW

Blind, §Reviews: each need traced to the code and its source, the test mutated, nothing outside the brief changed; ends
"ready to merge: branch, commit" or fix rows.

### WEBSOCKET-FALLBACK

*The owner, 2026-12-22:* the automatic fallback in place of the race. *Plan.* `websocket-fallback.md`'s recommendation (`claude/websocket-fallback`): **B**, the WebSocket after a failed WebTransport dial, remembered for that host for a day; then **C**, the WebSocket after a stalled
session; the race and its checks removed. The review's m1 to m5 closed (the memory kept where the downloader's worker can reach it, not `localStorage`). Smallest form; B and C in separate commits, so C can be dropped alone. A refused series and a server that is down never count as a failed
dial, and nothing is remembered then. The product's own viewer shows each case: UDP swallowed, no `WebTransport`, a session gone silent, both down, a network change (it must not move a healthy reader to the WebSocket for a day). Tests fail first and are mutated. Report lines added and removed.

### WEBSOCKET-FALLBACK-REVIEW

By §Reviews; look for a reader who is moved to the WebSocket for no reason, and for how they come back.

### WEBSOCKET-FALLBACK-FIX

*Plan.* Decides nothing new: closes B1, m1 and m2 of `docs/queue/WEBSOCKET-FALLBACK-REVIEW/findings.md` on
`claude/websocket-fallback-build` (PR 650). B1: a network down for 3 s or more as a page opens is remembered for a day
(20 of 20 rows, `blip-at-open-3c3a66c82.txt`). Options, simplest first:
* **A probe before the memory**: once a page's first dial has fallen back and the WebSocket session is up, dial
  WebTransport once in the background and close it; remember the host only if that dial is also `unreached`. The same
  probe on a page opened over the WebSocket from memory forgets the host when it succeeds (the way back, sooner than a
  day), if that costs no more than a few lines; otherwise say so and leave it out.
* **Two failures before the memory** (two pages' first dials in a day): ruled out if the probe works, as it costs a
  blocked reader a second 4 s wait.
m1: the `!idle` guard gets an assertion that fails without it. m2: `docs/transport/evidence/websocket-fallback.md`
§Built no longer cites the refused-TCP outage as a network change kept on WebTransport.
Checked by: the review's `blip-check.mjs` (both paths held 0–8 s from navigation) shows no remembered host for any
outage while UDP swallowed still remembers; `fallback-check.mjs`'s TCP relay holds instead of refusing while down, and
its checks pass; the new tests fail first and are mutated; lines added and removed reported.

### WEBSOCKET-FALLBACK-FIX-REVIEW

Blind, §Reviews: B1, m1 and m2 closed, the blip rows rerun, the mutants redone, nothing else changed; ends "ready to
merge: branch, commit" or fix rows.

### AV1-LOSSLESS-TO-LAB

*The owner, 2026-12-22:* no phone run for lossless AV1; its code goes to the lab. *Plan.* COMPLEXITY-SUMMARY item 4, what AV1-UNUSED-OUT left: the ingest's lossless AV1 options and the decoder's paths only they need, into `lab/`. First list each path and who uses it: **the lossy AV1 view stays whole**,
and any path it shares (the split high and low payload, the colour transforms, the 12-bit decode) stays and is named. A lossless AV1 payload then fails by name in the product. The lab can still encode and decode one. Lines removed, the absence shown, CI's gate green. Any phone plan that still lists the run drops it.
*From AV1-UNUSED-OUT-REVIEW* (`docs/queue/AV1-UNUSED-OUT-REVIEW/findings.md` m1–m3), inputs here: dav1d's refusal of a 4:2:0 stream gets a test (a mutant survives today); the native client's 4:2:0 grey read through `decode.cpp`'s `neutral()` is named and moved or tested; `lab/av1/decode/grey-path/products.mjs` no longer finds its line.

### AV1-LOSSLESS-TO-LAB-REVIEW

By §Reviews; show that every lossy AV1 series still decodes to the same bytes.

### AV1-LOSSLESS-TO-LAB-FIX (appended by AV1-LOSSLESS-TO-LAB-REVIEW, 2026-12-22: m1)

*Plan.* From `docs/queue/AV1-LOSSLESS-TO-LAB-REVIEW/findings.md` m1: the native client's sample − offset (`decode.rs`
`payload`, `wrapping_sub(p.offset)`) lost its only test with the lossless `s11`/`s13`. Decided: a test, no product change.
Simplest first: (1) one committed signed grey payload of the view's own form (4:0:0, 8 or 10 bits, offset ≠ 0, no split),
made by `lab/av1/tools/make_golden.py` or the ingest's `--lossy` on a small signed set, with its digest, added to
`every_committed_frame_decodes_to_its_digest` or a test of its own; (2) the review's mutant (`wrapping_sub(p.offset)` →
`wrapping_sub(0)`) fails it, and the browser client's `av1.test.mjs` still fails under its own offset mutant; (3)
`docs/FIXTURES.md` names the fixture; `docs/lines/codecs.md`. Ruled out: re-adding a lossless payload to test a lossy
path. Checked by: the mutant killed, CI's run on the branch read.

### AV1-LOSSLESS-TO-LAB-FIX-REVIEW (appended by AV1-LOSSLESS-TO-LAB-REVIEW, 2026-12-22)

Blind, §Reviews: the mutant redone, the fixture's form the lossy view's, nothing else changed. Ends "ready to merge:
branch, commit" or fix rows.

### DISK-READERS-PLAN

*The owner, 2026-12-22:* more data on the disk readers, on more machines, against simpler ones; perhaps the reader of asked frames can be simpler, or the fill's better. *Decides:* COMPLEXITY-SUMMARY items 2 (io_uring) and 9 (four reads at once), and with them the planner's list of coming frames.
*Start from* `docs/adr/disk-access.md` (§2, §6 P0, §11, *Proposed: disk reading at scale*) and `docs/queue/WASTE-DISK/page.md`; repeat nothing settled there. *Plan.* Theory first, then a protocol, then the arms ready to run; **no verdict from a cloud container**.
Arms, simplest first: (1) one reader for both uses: the inline probe, then the pool, one read at a time; (2) the same with the kernel told of the coming asked frames (`WILLNEED`) and no slots, whether that alone fills the device's queue without a ring or a thread each (row 259's advice was past the slots, another question);
(3) the pool with four slots; (4) the ring with one slot; (5) today. For the fill: today's, and only what theory says can beat it. Two questions kept apart, since today's design mixes them: *how many reads at once*, and *ring or pool*.
*Scale, in theory first:* when do blocked reads reach the pool's 512 threads, by device (its queue, its IOPS, a network volume's latency), miss share and sessions, against where the device itself is full; what raising or bounding the pool costs. Say at which session count a run could tell the arms apart.
*Measured for each arm:* the reader's wait at the client (p50, p99), server CPU a frame, threads, memory a session, at 1, 16, 64 and 256 cold sessions; interleaved, the miss forced as `CLAUDE.md` §Measurement says or on a series larger than memory. One command a host, a time and disk budget printed first, `nice` and pinned, safe on a machine in use;
for a workstation with NVMe, the lab host, and an ARM cloud host. The runs are not this row's: the coordinator schedules them. *Also:* the planner and the ask channel each hold up to 8 asks; say whether one is enough under each arm, and what breaks with a channel of one.
*Names:* `tile` in `TileReader` and `TILE_SLOTS` is a word HTJ2K and AV1 use for something else (`CLAUDE.md` §Names). Propose one name from the glossary's own words (an *asked frame* beside a *fill*); the rename waits for the decision, which may delete the type.

### DISK-READERS-PLAN-REVIEW

By §Reviews, an advocate for each arm: is any arm below its best, can the protocol tell the arms apart on each host, does the page keep the two questions apart.

### DISK-READERS-PLAN-FIX (appended by DISK-READERS-PLAN-REVIEW, 12-22)

*Plan.* `docs/queue/DISK-READERS-PLAN-REVIEW/findings.md`; on `claude/disk-readers`, PR 648; nothing timed, no run but `--quick`.
B1: `summary.py` applies the cold floor only to A1, A3, A4, A5 and the A/As; an A2 row counts only where its cell's A1 row passed;
miss share printed as a result column for A2 and the fill; prediction 4 read from it. M1: a pool A/A `A1aa`, each contrast's
resolution from its own path's A/A (the larger where they differ), pool contrasts judged on a host with no ring. M2: server and
client utilisation per cell (client from its rusage in `server_ab`), `SATURATED` at ≥ 0.9 of the pinned cores, no wait contrast
judged there, the rule on the page. M3: asks scaled to ≥ 256 waits a cell (256 at 1 session, 16 at 16), 6 rounds past RAM, budget
updated. M4: the NVMe threads column restated by Little's law at Q, the 840 MB/s row's read size named. M5: a mutated test on
`LabLevers::onto` for `ask_slots`; `run.sh` takes the session's peak `named=`; `checks` leaves out a row whose named passes its
arm's slots. m1–m3 as the file says, the simpler option. Checked: each new test mutated; `summary.py` on synthetic rows that would
have failed B1, M1 and M5; `run.sh --plan` and one `--quick` smoke (untimed); the gate's runnable steps. `docs/lines/codecs.md` gains the review's verdict and this fix.

### DISK-READERS-PLAN-FIX-REVIEW

By §Reviews, an advocate for each arm: B1, M1–M5 and m1–m3 closed as the findings file states them, the mutants redone, nothing
else changed. Ends "ready to merge: branch, commit" (not merged: this file's rows do not merge).

### DISK-READERS-PLAN-FIX-2 (appended by DISK-READERS-PLAN-FIX-REVIEW, 12-22)

*Plan.* `docs/queue/DISK-READERS-PLAN-FIX-REVIEW/findings.md`; on `claude/disk-readers`, PR 648; nothing timed, no run but `--quick`.
M6: prediction 4 made decidable at 16-frame fill sessions, simplest first: (a) the page says they cannot test the ADR's 1.1 % and
`summary.py` prints the fill's miss share without a verdict; or (b) it judges misses past each session's opening two, the assumption
labelled (D). m4: synthetic cases that fail without `A2`'s gate on its cell's `A1` and without the larger of two resolutions.
m5: "a fill's N" on the plan past RAM only. Checked: each new case fails with its rule reverted; `--plan` both regimes; the gate's
runnable steps. `docs/lines/codecs.md` within its 12 288 bytes.

### DISK-READERS-PLAN-FIX-2-REVIEW

By §Reviews: M6, m4, m5 closed as the findings file states them, the reverts redone, nothing else changed. Ends "ready to merge:
branch, commit" (not merged: this file's rows do not merge).

### IMAGE-PUSH-RETRY

*From* the coordinator: `image.yml` failed at `822bfd511` and `55da266aa` at the step that pushes the prod images. The images built; the registry took some and not others (at `55da266aa` the amd64 server's went, the amd64 web's did not; at `822bfd511` the amd64 server's did not), and the other platform was cancelled each time, so the dev images were never built. *A third time at `524e57ed0` (17:19), on arm64.* No image of the release's tip is published until this is fixed, so it comes before the rest.
*Plan.* The cause first, from the run's log if it can be read, else from what the registry holds: a registry error that passes, or ours. If it passes: each push tried again a few times with a pause, one platform's failure not cancelling the other, nothing else. No new permission or secret. Then say whether the dev images build after the telemetry move; if a worker cannot run them, build the dev set by its recipe and say what was not run.

### IMAGE-PUSH-RETRY-REVIEW

By §Reviews; a push that always fails must still end red.

### IMAGE-PUSH-RETRY-FIX (appended by IMAGE-PUSH-RETRY-REVIEW, 2026-12-22: m1)

*Plan.* From `docs/queue/IMAGE-PUSH-RETRY-REVIEW/findings.md`. The code is ready to merge at `5a67c7180` and this row does
not hold it. On `claude/image-push-retry`: m1, `deploy/README.md` §Dev and prod images' counts corrected in place to what
the Actions API gives (53 runs from 2026-12-16 02:55 to 12-22 17:19 UTC, 8 ended failed at a push on `unknown blob`; two
runs tried again by hand, 49796100354 and 49898471930, each passing at its commit), and the line doc. Nothing else.
Checked by: the counts recomputed from the API; `comment_budget.sh`.

### IMAGE-PUSH-RETRY-FIX-REVIEW (appended by IMAGE-PUSH-RETRY-REVIEW, 2026-12-22)

Blind, §Reviews: m1's counts recomputed from the API, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### EXACT-PAUSES-PREDICT

*Plan.* `docs/queue/FINDINGS-WITHOUT-ACTION-FIX-REVIEW/findings.md` B1. A session that builds and runs nothing writes the per-cell predictions
`docs/design/exact-behind-fill.md` §5 (`claude/exact-behind-fill` `050087d5b`) asks of "the protocol row", as `docs/queue/EXACT-PAUSES-FILL/predictions.md`:
for each of §5's cells (LOSS, DEEP18, LTE, CLEAN; window and read-ahead; no host cell) and arms (the release, P, B, P with B, P with R, P′ in read-ahead),
the predicted Δ against the release for the press to *✓ Lossless*, J1, the first picture and the refill, each labelled theory or derived from §2 and §4
with its source line, and what result refutes it. Then EXACT-PAUSES-FILL's sentence "(§5 asks them of a session that does not run the row: a worker
that writes them itself says so as a limit)" corrected in place: its page cites these predictions at their commit and writes none of its own.
Checked: each number traced to its source line; no prediction written after a counted run exists (none does today).

### EXACT-PAUSES-PREDICT-REVIEW

By §Reviews: every cell and arm of §5 has a prediction and a refutation, each traced to its source; the brief's sentence corrected; nothing else changed.

### EXACT-PAUSES-PREDICT-FIX

*Plan.* Appended by EXACT-PAUSES-PREDICT-REVIEW (`docs/queue/EXACT-PAUSES-PREDICT-REVIEW/findings.md`, B1, B2, m1 to m3). A session that
will not run EXACT-PAUSES-FILL; nothing built or run. Decided, each corrected in place in `predictions.md` with its first wording quoted:
(B1) DEEP18's bytes sent twice under P with R by the page's own formula, 0.33-4.2 MB plus at most one frame in progress (derived; recompute);
(B2) one refill-end row for P with B, labelled, sourced (D:95, D:41-42 as the other rows) and with what refutes it; (m1) E called the page's
derived bound, tighter than D:113's; (m2) W's cap by one rule, the arithmetic shown, any moved number recomputed; (m3) "about 1.9 MB".
Then EXACT-PAUSES-FILL's brief cites the fix's commit in place of `0a45b742e`. Checked by: each changed number recomputed from its cited line;
no EXACT-PAUSES-FILL run, status file or branch exists at the push (else the fix says so and the run's page names it as a limit).

### EXACT-PAUSES-PREDICT-FIX-REVIEW

By §Reviews: B1 and B2 closed, m1 to m3 taken or declined with a reason, every changed number recomputed, nothing else changed.

### LAB-OUT-OF-PRODUCT-FIX

*Plan.* Appended by LAB-OUT-OF-PRODUCT-REVIEW (`docs/queue/LAB-OUT-OF-PRODUCT-REVIEW/findings.md`, m1 to m5; no blocker).
Decided: the lab clock sources no one runs go. (1) m1: `git grep` again that nothing but its test reaches `lab/frame-clock/sources.js`;
if so delete it, its test and its gate step, and point `clock.js`'s line and `docs/client/evidence/frame-clock-in-a-worker.md` at the
commit that last held them; if a caller is found, keep it and do m2 (a test that `raf` stops, its mutant killed). Tell ISOLATION-NEED's
status file that its `wait` reason is gone. (2) m3: `client/paint/README.md`'s correction says the mutant survives most runs, not always.
(3) m4: `docs/paths-inventory.md` C8 follows. (4) m5, optional: `Fill::new` as one literal with the `cfg`'d field. Each its own commit;
no behaviour of the product changes. *Checked by:* `cargo test` both builds, the node steps the gate runs, `check_lab_absent.sh`,
comment budget; what the container cannot run named.

### LAB-OUT-OF-PRODUCT-FIX-REVIEW

By §Reviews: m1's absence of callers checked again, nothing outside m1 to m5 changed; ends "ready to merge: branch, commit" or fix rows.

### FILL-WRITTEN-ONCE

Appended by SENT-BYTES-FIX (`docs/transport/evidence/the-window-from-the-delivered-rate.md` §9 on `claude/sent-bytes-fix`, its
jump count). *The defect (measured there):* on a jump during a fill the server writes the frames in flight at the ask twice,
24–29 % of the frame bytes needed, on every QUIC arm and every form, clean `c40` included; WS writes them once; the stop of
JUMP-WAIT-FIX does not touch it (those frames stay in the want). *The cause (read, theory):* the downloader forgets an ended
run's frames when the ask lands (`forgetEnded`, "what the run wrote is here by then", `client/transport/downloader.js`), an
invariant of the shared stream; since ranked streams (12-11) the ask's frame overtakes the run's, so the re-ask names frames the
run already wrote, and their late copies are dropped on arrival. *Plan.* Decided: the defect and its count. Simplest first:
(1) client only — keep an ended run's frames owed until each lands, re-ask only what the run cannot have written; rule it out if
the client cannot tell which those are without the server; (2) the fill skips frames the session already wrote and was not asked
to stop (the server finishes every stream it wrote, `docs/adr/stream-shape.md`), an ask is always served, and the client keeps a
late frame of an ended run: a wire change, so `docs/WIRE.md` §An ask during a fill is rewritten as a proposal first and pushed
before building. Checked by: a planner test and a downloader test that fail without the change (mutated); the contract suites;
the sent-bytes rig's jump kind, today against the change, interleaved, `c40` and `c150`: BJ's unshown share 0.24–0.29 to under
0.02, J and F `tie` or `better` by `aa_rule.py --bar 0.05`. A page that opens with the decision, pushed before the counted run.

### FILL-WRITTEN-ONCE-REVIEW

By §Reviews: the proposal against WIRE.md's other clauses (a refusal, a resumed session, a stopped stream), the tests mutated,
the run's rows recomputed; ends "ready to merge: branch, commit" or fix rows.

### FILL-WRITTEN-ONCE-FIX

*Plan.* From `claude/work-ledger:docs/queue/FILL-WRITTEN-ONCE-REVIEW/findings.md` (read it whole), on `claude/fill-written-once`
(PR 667); nothing rerun on the runners. *Decided:* B1 and M1 as the findings word them. *Simplest first:*
* **B1**: in `fillHandlers`, `onEnded` passes whether the message names this run (`to` is the run's `to`, `next` within
  `from..=to`); `unwritten` clears the wanted set and `filling` only then, and forgets the ended frames it names either way.
  The review's probe (`late-fill-ended.patch` there) kept as a downloader test, failing on `de4f1f7bc`; the guard mutated.
  WIRE.md's *A late `fill_ended`* clause rewritten in place to what the client now does.
* **M1**: WIRE.md's *A client that does not read it* says what each client before the change does (TS ignores it; WASM's
  control reader stops at it, so later refusals go unread; native ends its session); corrected in place, not dropped.
* **m1**: a native-client test that a `fill_ended` on control leaves the session up, mutated. m2, m3 named in the PR.
*Checked by:* `downloader.test.mjs`, the TS tests and `cargo test -p native-client` green; gate `--brief` log to the ledger,
the step its container cannot run named.

### FILL-WRITTEN-ONCE-FIX-REVIEW

Blind, §Reviews: B1, M1 and m1 closed, each test failing without its change, nothing else changed; ends "ready to merge:
branch, commit" (not merged) or fix rows.

### SENT-BYTES-FIX-TEST

Appended by SENT-BYTES-FIX-REVIEW (`docs/queue/SENT-BYTES-FIX-REVIEW/findings.md`). *Plan.* Decided: the code stays; only
its tests and three wordings change, on `claude/sent-bytes-fix` (PR 658). **B1:** in `server/src/transport/delivered_window.rs`'s
tests, a round delivering fewer packets than an earlier one within the last ten leaves the window at the earlier round's
2 × BDP (extend `the_best_of_ten_rounds_not_app_limited` or add one test); **m1:** a round delivering one packet gives the
4-packet floor, or the Result says why not. **m3–m5:** the wording the findings name, in `docs/transport/design.md`'s bbr
item and the page's §9, corrected in place. Nothing else. Checked by: the new assertions fail under the two surviving
mutants (`f64::max` → `f64::min`; the last round instead of the best) and under the floor's removal, each named in the
Result; `cargo test -p series-server` green; `comment_budget.sh` ok.

### SENT-BYTES-FIX-TEST-REVIEW

Blind, §Reviews: B1 and m1, m3–m5 closed, the mutants redone, nothing else changed; ends "ready to merge: branch, commit" or fix rows.


### STALL-FROM-OLDEST-ASK-FIX

Appended by STALL-FROM-OLDEST-ASK-REVIEW (`docs/queue/STALL-FROM-OLDEST-ASK-REVIEW/findings.md`). *Plan.* Decided: the code
stays; one test and two wordings change on `claude/stall-from-oldest-ask` (PR 668). **B1:** `docs/transport/evidence/stall-at-a-reading-pace.md`'s
owner paragraph and the verdict's `dark` line stop giving the release arm's start failures as the release's: both runs
together, `release` hung silently at the start in 5 of 11 starts and `built` in 0 of 11 (with 1 of 11 failing outright,
"Opening handshake failed."), cause not found, the `release` arm's hand-made `worker.js` uncommitted; the 66 s against
155–198 s stays, scoped to completed fills; corrected in place, not dropped. **m1:** the findings' probe clause
`aPauseWithNothingOwedIsNotSilence` added to `client/contract/dispatch-rig.ts`, shown failing with `owedSince` never cleared
and passing on the branch. Nothing else. Checked by: the dispatch rig green on the TS client (and the WASM one where built);
the mutant named in the Result; `comment_budget.sh` ok.

### STALL-FROM-OLDEST-ASK-FIX-REVIEW

Blind, §Reviews: B1's wording against the rows of `dark-first.txt` and `dark.txt`, m1's clause and its mutant redone, nothing
else changed; ends "ready to merge: branch, commit" or fix rows.

### START-UNDER-BLACKOUT

Appended by STALL-FROM-OLDEST-ASK-REVIEW (findings, *A problem found*). *Plan.* Decided: why a viewer opened while its path
is dark either never loads and reports nothing (`release` arm, 5 of 11 starts in `lab/session-survival` `dark`, 600 s with
0 frames, 0 resumes, no error: `lab/session-survival/rows/stall-pace-2026-12-22/dark*.txt` on `claude/stall-from-oldest-ask`)
or fails at once without a retry (`built` arm, 1 of 11, "the downloader failed to start: Opening handshake failed."), and its
fix. Simplest first: (1) reproduce on the branch's tip and on `524e57ed0` with a blackout placed over the first dial (a
`--blink-at` at 0 rather than a free-running cycle), the arms' `worker.js` written by a script, not by hand; (2) trace from
the downloader's `start`/`openSession`/`resume` which wait never ends or which failure is not retried; (3) the smallest change
behind a rig clause that fails first (mutated). Ruled out: a cause in the rig (then the rig is fixed and the Result says the
product is not at fault, with the rows). Checked by: the reproduction's rows, interleaved, before and after; fixtures named
(loopback, the userspace relay, headless Chromium; behaviour and order only, no reader's time).

### START-UNDER-BLACKOUT-REVIEW

Blind, §Reviews: the reproduction rerun, the clause and its mutant redone, nothing outside the start path changed; ends
"ready to merge: branch, commit" or fix rows.

### GATHER-FIXES

*Plan.* Every PR of this file whose last review says "ready to merge" and that proposes a change to keep, merged at its reviewed commit into one branch over `claude/release-v0`, in an order that keeps stacks whole; CI's gate green on the result. A list first: PR, commit, what it changes for a reader, for the
server or for the code, in or out and why. **Out:** what its own page did not adopt; a change of default the owner has not chosen (`bbr-delivered` stays opt-in; which stop on a jump, the isolation headers, `idleDecoderMs`, the C ABI decoder); studies that need nothing from the release go in as documents only. A conflict is resolved and named.
IMAGE-PUSH-RETRY goes first in the branch. The PR's body says each change in one plain line, for one reading.

### GATHER-FIXES-REVIEW

By §Reviews: every merge is at its reviewed commit, nothing left out silently, nothing in that the owner has still to choose.

### GATHER-FIXES-FIX

Appended by GATHER-FIXES-REVIEW (`docs/queue/GATHER-FIXES-REVIEW/findings.md`). *Plan.* On `claude/release-gather-fixes`
`0131c725e` (PR 679), pulled first; nothing earlier redone. (B1) `claude/stall-from-oldest-ask` `944864579` merged
`--no-ff` (docs only; the line doc's conflict resolved and named). (B2) A cut time written at the list's head; every PR of
this file whose last review ended "ready to merge" before it and not yet in: merged at its reviewed commit, or in the
list's Out with why. At least #673 `fd0798a64` (with its review's m1 two lines), #672 `e5015c2c8`, #681 `b8436ca0f`, #682
`8eeea3e50` (Out while DEPLOY-EXACT-WEBSOCKET-FIX-REVIEW is not done). (m1) Open PR 502 and the handover cell's "3 800, not
4 000" restored in the line docs. (m2) `an_ask_finishes_ahead_of_the_fill_queued_before_it` 20 runs on `524e57ed0` and on
the tip, interleaved, failures counted; worse on the tip: the merge that makes it so named, and a fix row appended.
(n1) PR 679's body: the new lines, no "Generated by" line. Checked by: CI's gate on the pushed tip; the list and the body.

### GATHER-FIXES-FIX-REVIEW

By §Reviews: B1, B2, m1, m2, n1 closed; every merge since `0131c725e` at its reviewed commit; nothing else changed.

### FLAKY-CHECKS-FIX

Appended by GATHER-FIXES-FIX (`docs/queue/GATHER-FIXES-FIX/m2/README.md`). *Plan.* (1) `an_ask_finishes_ahead_of_the_fill_queued_before_it`
fails 1 of 40 full-suite runs on `524e57ed0` and 11 of 40 on the gather, the rise from #629's merge (`01d713a9f`);
#629's `a_goodbye_right_after_the_asks_still_gets_every_frame` failed 2 of 100. First the cause, simplest first: the
base's test binary run beside #629's two new wire tests alone (load), against the gather's server under the base's
tests (behaviour); then the smallest fix: the test waits on an event, not on its two 300 ms sleeps, or the server's
change if the behaviour moved. Never a skip, an ignore or a retry. (2) `client/viewer/telemetry-check.mjs`'s
`pictured()` reads `#status` on the list page when its predicate runs before the click's navigation (CI run
51202852143, deploy, passed on re-run): wait for the viewer's URL first. Checked by: 40 interleaved full-suite runs
before and after on one container, failures counted; each fix mutated; CI's gate and deploy on the pushed tip.

### FLAKY-CHECKS-FIX-REVIEW

By §Reviews: the cause shown, not assumed; no test weakened; the counts redone.

### GATE-LAB-ASIDE

*The owner, 2026-12-22.* COMPLEXITY-SUMMARY item 5. *Plan.* Lab tools' own tests run when `lab/` or what they use changes, in their own job; the native client's when `client/native/` or its dependencies change; the nightly timing job's schedule goes, its script and manual trigger stay. **What guards the product stays in every gate**: the search for lab code in the product
(`check_lab_absent.sh` and its like), the four deploy tests, the host-name guards. Before and after: what runs when, the minutes, and a mutant of each guard still caught. `scripts/gate.sh` run by hand still runs everything unless told otherwise.

### GATE-LAB-ASIDE-REVIEW

By §Reviews; look for a product change that no longer runs a check it needs.

### GATE-LAB-ASIDE-FIX

*Plan.* From `docs/queue/GATE-LAB-ASIDE-REVIEW/findings.md`. B1: add to `scripts/gate-parts.sh`'s native set the data its
tests read (`client/contract/`, `fixtures/`, `lab/fixtures/window_grey16/`, `lab/scripts/gen_frame_pnm.py`,
`lab/av1/requirements.txt`), one test line each in `gate-parts_test.sh`, failing first. B2, simplest first: in gate.yml
`cancel-in-progress: ${{ github.event_name == 'pull_request' }}`; ruled out only if a sourced GitHub rule says the
expression is not allowed there, then option (b) of the findings. m1 to m3 as worded. Checked by: the test failing on
3e1ccc0fc and passing after, mutated; the page updated with what B2 costs in runs.

### GATE-LAB-ASIDE-FIX-REVIEW

Blind, §Reviews: B1, B2 and m1 to m3 closed, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### QUIC-PATCH-OUT

*The owner, 2026-12-22.* COMPLEXITY-SUMMARY item 7. *Plan.* `quinn-proto-0.11.19-reply-repeated-initial.patch`, its setting, flag and tests out; the other patches untouched, `a_lost_first_flight_is_repeated_whole` still green; its evidence kept in `docs/`. The default build's handshake shown unchanged.

### QUIC-PATCH-OUT-REVIEW

By §Reviews.

### ONE-DOWNLOADER

*The owner, 2026-12-22:* can there be one downloader instead of two, and what would it cost? *Start from* `client/view/view.js` (`dial`, `connectExact`), `docs/client/design.md`, `docs/WIRE.md` §Naming the series, `docs/ARCHITECTURE.md` on the exact series. *Plan.* First, why two exist: which reasons still hold (one series a session, two server addresses, a decoder and a cache each, an exact ask not waiting behind a fill), each traced to its document or shown to have none.
Then the options at their best, simplest first: (a) one worker holding two sessions; (b) one session that names the series on each ask, a wire and server change; (c) one session while only one is used, the second opened on the first exact ask; (d) today. Per option: lines and message kinds gone or added, workers and memory, what the exact ask waits for (and whether the two series share or fight for the link, one congestion controller or two), survival of a drop, the cache, the WebSocket fallback.
EXACT-PAUSES-FILL and EXACT-DECODER-ON-ASK touch the same ground: build on them. End: whether one is worth building, the smallest trial, and what would refute it.

### ONE-DOWNLOADER-REVIEW

By §Reviews.

### ONE-DOWNLOADER-FIX

*Appended by ONE-DOWNLOADER-REVIEW, 2026-12-22.* *Plan.* From `docs/queue/ONE-DOWNLOADER-REVIEW/findings.md`. Decided: B1
first, then m1 to m5; on `claude/one-downloader`, corrected in place and dated, docs only. B1: the exact decoder is not lazy
in `claude/release-v0` (`decodersAtStart` is a lab setting on `claude/idle-decoders`, "proposed as the default, not made"):
rewrite §2's (c) memory cell and §4's first sentence to say what (c) saves today (the worker, its decoder, the session) and
what the lazy decoder would take of it if made the default; recheck the `design.md` line's "give the reader nothing". m1: name
(c)'s variant (opened at the earlier of the fill's end and the first press) and keep or drop it. m2: J's closing source
(`docs/transport/evidence/connection-migration.md`). m3: S6's scope, not S5, for "across sessions". m4: (b)'s WebSocket
row with a socket a series, or why one socket is forced. m5: the trial names the port onto the pause's tree and the relay's
`--congestion bbr`. Checked by: each change traced to its source at the commit named; the verdict restated if B1 or m1
moves it; nothing else changed.

### ONE-DOWNLOADER-FIX-REVIEW

Blind, §Reviews: B1 and m1 to m5 closed, nothing else changed. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### SURFACE-CENSUS

*The owner, 2026-12-22:* go through the messages, then every interface, and see what is truly used; a simpler set **without losing a capability**. *Plan.* Two lists that check each other. **By reading:** every message (the wire, page to view worker, view worker to downloader, downloader to decoder, to the paint worker), every field, URL parameter, start option, server flag, environment variable, compile feature, HTTP route and exported function: who sends, who receives, and whether the product, only the lab, only a test, or no one uses it.
**By running:** the product's viewer through every gesture a reader has (open, scroll, jump, cine, exact, window and level, a drop, the WebSocket, a refusal), with the browser's coverage and the server's (`llvm-cov`), and a tap that counts each message kind and field. Unused by both is a candidate. Read but never run is looked at, not removed: a guard runs rarely. Then what could be **merged**, not only removed: two messages that always travel together, a field derivable from another, two names for one thing.
Each candidate: lines and message kinds gone, what a reader loses (nothing, or it is not a candidate), its fix row. The rows already removing code (LAB-OUT-OF-PRODUCT, UNUSED-CODE-OUT, AV1-LOSSLESS-TO-LAB, ONE-DOWNLOADER) are not repeated.

### SURFACE-CENSUS-REVIEW

By §Reviews; try to find a use for each candidate, another application that embeds the page included.

### PAGE-MESSAGES-TRIM

*From SURFACE-CENSUS* (`claude/surface-census:docs/surface-census.md` (PR 677) §Candidates P1–P6, the lists in `docs/surface-census/page.md` and `client.md`). *Plan.* Each item first re-read at `claude/release-v0`'s tip (LAB-OUT-OF-PRODUCT's gather moves the same files): still unread, still no product caller. Simplest first: (1) the four unread fields go (`progress.at`, decoder `done.byteCount`, coded `frame.decoded`, `closed.reason`); (2) `connect`'s `url`, `certHash`, `opts` on the dialled path and `View.dial`'s `worker` option go, `View.connect` takes what it uses; (3) `perDecoder`, `askDepth` move to the lab's keys; (4) the consumer's per-route exact tally goes, the lab reads the controller's `seen`; (5) `resumed`/`recycled` become stamps in the downloader's `telemetry` reply; (6) the paint worker's own `onmessage` moves to a worker beside `client/paint/check.html`. Any item whose review (SURFACE-CENSUS-REVIEW) found a use stays, named. Each change: a test that fails before it where behaviour is claimed, mutated; the viewer check green. No frame path moves, so nothing is timed; if one does, it is timed interleaved against its parent. Lines and message kinds gone counted.

### PAGE-MESSAGES-TRIM-REVIEW

By §Reviews; for each removal, look for a reader in `lab/`, the device kit and an embedding application.

### PAGE-MESSAGES-TRIM-FIX (appended by PAGE-MESSAGES-TRIM-REVIEW, 12-22 23:40: B1; m1, m2)

*Plan.* From `docs/queue/PAGE-MESSAGES-TRIM-REVIEW/findings.md`, on `claude/page-messages-trim` (PR 684), nothing else.
B1: `lab/downloader-cost/page.js` takes `resumedAt` from `await c.telemetry()` before it closes, as the four moved pages do;
`reads.mjs:121` drops the `?.`/`?? 0` so a missing field fails loudly. m1: `DownloaderClient`'s `#ended()` answers
`resumedAt: null, recycledAt: null`, as `arrivals`; `client/README.md` says so. m2: `View.connect` refuses a fifth argument by
name, pointing at `join`; `docs/design/api-v0.md` §4's *Today* list names `join`. Each: a test that fails before it, mutated
(B1's may be a node check of the row builder on a result without `resumedAt`). The gate's node tests, tsc, comment budget.

### PAGE-MESSAGES-TRIM-FIX-REVIEW (appended by PAGE-MESSAGES-TRIM-REVIEW, 12-22 23:40)

By §Reviews; the three findings closed, the mutants redone, nothing else changed; end "ready to merge: branch, commit".

### PAGE-MESSAGES-TRIM-FIX-2 (appended by PAGE-MESSAGES-TRIM-FIX-REVIEW, 12-23 00:05: m1)

*Plan.* From `docs/queue/PAGE-MESSAGES-TRIM-FIX-REVIEW/findings.md` m1, on `claude/page-messages-trim` (PR 684), nothing else.
`docs/design/api-v0.md` §3's *Today*: the out list drops `resumed`, `recycled` and the count says what the downloader now says,
read from `client/transport/downloader.js`'s `toConsumer` kinds at the branch's tip (and the in count, re-read the same way);
any other line of `api-v0.md` naming the two kinds as sent today, corrected in place. Docs only: no test; the comment budget and
the gate's node tests rerun.

### PAGE-MESSAGES-TRIM-FIX-2-REVIEW (appended by PAGE-MESSAGES-TRIM-FIX-REVIEW, 12-23 00:05)

By §Reviews; the lists recounted from `downloader.js` at the tip, nothing else changed; end "ready to merge: branch, commit".

### PAGE-MESSAGES-TRIM-FIX-3 (appended by PAGE-MESSAGES-TRIM-FIX-2-REVIEW, 12-23 00:25: B1; n1, n2)

*Plan.* From `docs/queue/PAGE-MESSAGES-TRIM-FIX-2-REVIEW/findings.md`, on `claude/page-messages-trim` 5fc6cc60d (PR 684),
nothing else. (B1) `docs/lines/client.md` is 12 832 bytes, over the gate's 12 288 cap: simplest, fold the #684 paragraph to
two lines (state, next row) and, only if still over, fold one older finished entry to its pointer; no fact dropped that is
not elsewhere in git. (n1, n2) the two wording fixes in `api-v0.md` §3, as the findings give them. Checked by: the gate's
line-doc step (`scripts/gate.sh` line 88) passes on the tip, `wc -c` quoted; the comment budget; CI's gate read if a run exists.

### PAGE-MESSAGES-TRIM-FIX-3-REVIEW (appended by PAGE-MESSAGES-TRIM-FIX-2-REVIEW, 12-23 00:25)

By §Reviews; the line-doc step rerun on the tip, nothing dropped that a reader of the line needs, nothing else changed; end
"ready to merge: branch, commit".

### WIRE-ASKS-TRIM

*From SURFACE-CENSUS* (`claude/surface-census:docs/surface-census.md` (PR 677) W1–W4, `docs/surface-census/wire.md` C1, C3, C5, C7–C9). *Plan.* (1) `end_session` goes from the FoD set, the server's dispatch and planner; `lab/window-harness` closes its connection instead; (2) the opening ask's `frame:N` form goes (`server.rs` `parse_opening_ask`), its tests move to `fill:N-N`; (3) `stream_frames`' `from` and `to` become required, the three lab harnesses that omit them send the banner's frame count; (4) TS `decodeFodMsg` moves into `client/contract/fake-transport.ts`, `stats().inFlight` and its clause go, dev-server's `/harness` alias goes (README's links to `/lab/harness/`); `docs/CLIENTS.md`'s `endStream()` line corrected in place; `docs/WIRE.md` says each. `end_stream` stays (R3's wake arm). Each removal refused by name where a peer could still send it, with a test that fails first. Old clients: none deployed send these (the census's reading); the review checks the device kit and the native client. Nothing on the send path's timing moves; if it does, timed interleaved.

### WIRE-ASKS-TRIM-REVIEW

By §Reviews.

### WIRE-ASKS-TRIM-FIX (appended by WIRE-ASKS-TRIM-REVIEW, 12-23 00:10: B1; m1, m2, n1, n2)

*Plan.* From `docs/queue/WIRE-ASKS-TRIM-REVIEW/findings.md`, on `claude/wire-asks-trim` d4f6a7a2a (PR 687). Decided: no
product behaviour changes. (B1) `docs/lines/transport.md` under the 12 288-byte cap: simplest, fold the #687 entry and its
table row to one line each; else move the oldest finished entry out as `docs/lines/README.md` says. (m1) `lab/README.md:17`
and `docs/CLIENTS.md:672` name `/lab/harness/`, CLIENTS.md with a dated correction in place. (m2) the three lab harnesses'
usage lines say the fill runs to `--frames - 1`, which must be the series' count; reading the banner instead only if one
of them already parses it. (n1) `planner.rs:377` `{ from, to }`. (n2) `docs/WIRE.md` quotes the log line verbatim.
Checked by: the local reachable steps green; the tip pushed also to `claude/release-wire-asks-trim-fix` and CI's `gate`
job read green there, whole (the contract, WASM and browser steps included, which no run has reached on this work); a
red step other than B1's is reported, fixed if it is this branch's, or the row ends blocked naming it.

### WIRE-ASKS-TRIM-FIX-REVIEW (appended by WIRE-ASKS-TRIM-REVIEW, 12-23 00:10)

Blind, §Reviews: B1 closed and CI's whole gate read green on the fix's tip; m1, m2, n1, n2 closed; nothing else changed.
Ends "ready to merge: branch, commit" or fix rows.


### CRAFTED-PORT-RACE (appended by WIRE-ASKS-TRIM-FIX-REVIEW, 12-23 01:24: m1)

*Plan.* From `docs/queue/WIRE-ASKS-TRIM-FIX-REVIEW/findings.md` m1. Decided: the test only, no product change.
`client/viewer/crafted.mjs:29-39` binds UDP to a free port, then TCP to the same number, unreserved: CI run 51211258498
attempt 1 failed there with `EADDRINUSE` on a docs-only commit. Simplest first: bind TCP to port 0, then UDP to TCP's
number, retrying both on `EADDRINUSE` a bounded number of times; else the reverse order with the same retry. Ruled out
if the test then dials a port other than the transport file's. Checked by: a test that holds the first port it would
take and fails before the fix, passes after; the gate's crafted step green; CI's `gate` on a `claude/release-*` push of
the tip read whole (`claude/release-v0`'s own red `docs/lines/release.md` step, run 51208511734, is not this row's: name
it if still there).

### CRAFTED-PORT-RACE-REVIEW (appended by WIRE-ASKS-TRIM-FIX-REVIEW, 12-23 01:24)

Blind, §Reviews: the test fails first, the mutant redone, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.
### URL-ALIASES-OUT

*From SURFACE-CENSUS* (`claude/surface-census:docs/surface-census.md` (PR 677) U1, `docs/surface-census/client.md` C3–C4). *Plan.* `?view=`'s refusal goes (the option died with the page view; a stale link then opens the one view); `?fill=0` and `?window=v0`, aliases of `?preset=`, go once every setter (README, `client/README.md`, `check.mjs`, `demo-check.mjs`, `series-check.mjs`, `level-check.mjs`, `crafted.mjs`, `lab/`'s order trace, levers and check page) is rewritten to `?preset=`; `docs/design/api-v0.md` D3's "`?window=v0` stays" is about the preset, not its alias: quote it and say so. A crafted link with an old alias: refused by name or ignored, whichever `crafted.mjs` makes the rule, with a test that fails first. The viewer check green on every arm that used an alias.

### URL-ALIASES-OUT-REVIEW

By §Reviews; look for the aliases in links outside the repository the owner may have shared (the README's history is the evidence).

### URL-ALIASES-OUT-FIX (appended by URL-ALIASES-OUT-REVIEW, 12-22 23:52: B1; m1)

*Plan.* From `docs/queue/URL-ALIASES-OUT-REVIEW/findings.md`, on `claude/url-aliases-out` (PR 685), nothing else.
B1: `docs/lines/client.md` is 12 513 bytes at `4a03ea707`, over the gate's 12 288 (`docs/lines/README.md`); CI's gate
(run 51199521024 on `claude/release-url-aliases-out`) stops there, so no later step ran on CI. Simplest first: the PR's
new line shortened and a finished entry of the file moved to its git history as the README asks, to 12 288 or less.
m1: `lab/window-strip/time.mjs`'s and `total-time/run.mjs`'s `?view=worker` dropped, or left with a word why. Then push
the tip to `claude/release-url-aliases-out` as well (§Merges of `queue-network-change-2026-12-20.md`) and read CI's
whole gate on it: every step green, or each red one shown red on `524e57ed0` too.

### URL-ALIASES-OUT-FIX-REVIEW (appended by URL-ALIASES-OUT-REVIEW, 12-22 23:52)

By §Reviews; B1 closed with CI's gate green on the tip, nothing else changed; end "ready to merge: branch, commit".

### RELEASE-LINE-SIZE-FIX (appended by URL-ALIASES-OUT-FIX-REVIEW, 12-23 01:00)

*Plan.* From `docs/queue/URL-ALIASES-OUT-FIX-REVIEW/findings.md` R1: `claude/release-v0`'s own gate is red at `2e57ee97a`
(run 51208511734): `docs/lines/release.md is 12676 bytes, over 12 288`, so every branch merged with the release fails CI there
first. Simplest first: a finished entry of `docs/lines/release.md` moved to its git history as `docs/lines/README.md` asks, and
the newest lines (PR 644's) shortened, to 12 288 or less; no open PR dropped from the file (a past review's blocker). Nothing
else changes. Checked by CI's whole gate on `claude/release-line-size` (a `claude/release-*` name): every step green.

### RELEASE-LINE-SIZE-FIX-REVIEW (appended by URL-ALIASES-OUT-FIX-REVIEW, 12-23 01:00)

By §Reviews: the file at or under 12 288 bytes, no open PR dropped, nothing else changed, CI's gate green on the tip; end
"ready to merge: branch, commit".

### SERVER-FLAGS-TRIM

*From SURFACE-CENSUS* (`claude/surface-census:docs/surface-census.md` (PR 677) S1–S2, `docs/surface-census/server.md` C1–C5). *Plan.* (1) `--initial-rtt-ms` and `--send-window-bytes` compile only under `lab-levers`, as LAB-OUT-OF-PRODUCT did for its levers; the gate's `client/contract/run_wire.sh` drops `--send-window-bytes` or builds with the feature, whichever its reason (read it first) needs; `docs/defaults.md` and `docs/levers.md` follow; (2) `series-probe --timeout-ms` becomes a constant, its test drops it; (3) carrier's `--cert`/`--key` become `--cert-pem`/`--key-pem`, the server's names; (4) `pub` narrowed to what another crate uses (the census's list, each re-checked with `cargo build --workspace` and the lab's crates). `check_lab_absent.sh` extended to the two flags, failing first. No flag a deploy passes changes.

### SERVER-FLAGS-TRIM-REVIEW

By §Reviews.

### DEPLOY-EXACT-WEBSOCKET

*From SURFACE-CENSUS* (`claude/surface-census:docs/surface-census.md` (PR 677) D1). *Plan.* First show it: under `deploy/compose.yml` alone, is the `exact` service started without `--websocket` while its TCP 4434 is published, and does an optimal-quality pair's `?client=ws` then fail on its exact frames (a check over the compose file's resolved config, or the deploy image's check if CI can run it; it fails first)? Then the simplest fix: `command: ["--websocket"]` on `exact`, or the TCP publish dropped with the README saying `?client=ws` has no exact series in that mode, whichever the deploy's README already promises. Also `deploy/README.md`'s line that `check-fastpath` ships in the server image, which copies only `series-server` and `series-probe`: corrected in place. Nothing on the lab host or a deployment.

### DEPLOY-EXACT-WEBSOCKET-REVIEW

By §Reviews.

### DEPLOY-EXACT-WEBSOCKET-FIX

*From DEPLOY-EXACT-WEBSOCKET-REVIEW* (`docs/queue/DEPLOY-EXACT-WEBSOCKET-REVIEW/findings.md` m1, m3; neither holds the merge of `8eeea3e50`). *Plan.* On `claude/deploy-exact-websocket` (PR 682), pulled first. (m1) `deploy/compose_test.py`'s `test_exact_publishes_its_tcp` also asserts the publish's `target` is 4433, the container port the server binds with no `--port`; shown first by the mutant `4434:4434/tcp`, which passes at `8eeea3e50` and must fail after. (m3) `docs/defaults.md` §Deploy's first row: under `compose.yml` both services pass `--websocket` too, and its quote "`server-start.sh` passes no `--websocket`", no longer in `deploy/README.md`, replaced by the README's current sentence; corrected in place, its `set at` lines re-read. Nothing else.

### DEPLOY-EXACT-WEBSOCKET-FIX-REVIEW

By §Reviews: the mutant redone, the row's quote found verbatim in `deploy/README.md`, nothing else changed.

### SESSION-CLOSE-ON-LEAVE

*From SURFACE-CENSUS* (`claude/surface-census:docs/surface-census.md` (PR 677) D2; `docs/transport/evidence/admission.md` §2026-12-16). *Plan.* The page never closes its sessions when the reader leaves; under Chromium 141 the server holds each to the idle timeout. Options, simplest first: (a) `pagehide` closes both downloaders' sessions (`View`'s close path already exists for the lab); (b) leave it, the browser's newer versions close it. First a check that fails at `claude/release-v0`: a page opened and closed under playwright's Chromium 141, the server's place for that address given back within 1 s (the admission page's patched print, or the banner's count). Then (a), unless it costs the back-forward cache a reader uses (say which, with a source). The phone check's `--max-sessions-per-address 64` stays (the check opens pages faster than a reader). A reader's wait on reopening is not timed here; if the close path delays a new page's dial, time it interleaved.

### SESSION-CLOSE-ON-LEAVE-REVIEW

By §Reviews.

### TRANSPORT-NAMES-PROPOSAL

*From SURFACE-CENSUS* (`claude/surface-census:docs/surface-census.md` (PR 677) §Merges, `docs/surface-census/client.md` C8, C12, `page.md` M7). *Plan.* A page, nothing built (CLAUDE.md: a structural rename is proposed first): *transport* names the transport file, its URL key and the session module; the transport file's URL is spelt in four places; `levels` rides the decoder's start apart from `groupLength`; *decode* is a count in the view's start and a yes-or-no in the downloader's. For each: the names today with file:line, one name per concept from `docs/glossary.md` or a new entry, what each rename touches (lines, files, lab scripts, docs), and whether any is visible to a deployment (the transport file's keys are). Options per item: rename, leave. End with the smallest set worth doing and its cost.

### TRANSPORT-NAMES-PROPOSAL-REVIEW

By §Reviews.

### APP-FRAMEWORKS

*Asked, 2026-12-22:* WebKit in a native app, React Native, Compose Multiplatform and Flutter as routes. *Start from* `docs/native/evidence/native-parts.md` (`claude/native-parts-survey`), `candidate-discovery.md`, `app-shell-options.md`, `docs/native/README.md`; do not redo them. *Plan.* For each: (1) **used as a host for our page** in the system's web view, and what it adds over a thin native app or Tauri; (2) **used for the interface**, the page rewritten: what of ours survives (the Rust transport, the decoders, which JavaScript), who paints a 12-bit frame with window and level and how many copies that takes, workers or their like;
(3) **the same code in a browser**, for the day WebTransport moves by itself: which of them has a web target, how it draws, how mature by its own word, and whether our transport, WASM decoders and WebGL2 painting can live inside it; (4) parts: what is ours to write and keep for each platform. WebKit apart: `WKWebView` is the first use of all four on Apple's side; say what of our page runs there, from WebKit's sources and our emulator and simulator rows. Official sources verbatim; no elimination but on a sourced hard constraint. End: one plain table and which single trial would tell most.

### APP-FRAMEWORKS-REVIEW

By §Reviews.

### APP-FRAMEWORKS-FIX (appended by APP-FRAMEWORKS-REVIEW, 12-23: blocker B1; M1, M2, m1, m2, n1)

*Plan.* `docs/queue/APP-FRAMEWORKS-REVIEW/findings.md`, text only, on `claude/app-frameworks`. B1: the host's equivalence is stated per framework by whether the page can be served on the app's scheme (`ios-shell.md` i3, i4): Compose holds the WKWebView (a thin app); Flutter through a community package (`resourceCustomSchemes`, quoted there); React Native's package names no scheme handler, so `file://`, a native web-view module of ours, or nothing; §The answer, §2, §4, §5 (a row: the app's scheme reachable) and §6's "all four routes at once" corrected in place, nothing eliminated. M1: Expo DOM components in §2 and §5 (quotes in the findings). M2: react-native-webgpu as a second 12-bit paint path, labelled community and **not found** for `r16uint`. m1: the Flutter texture's copy labelled theory and its 8-bit formats named. m2: Kotlin/Native's C interop beside UniFFI. n1: the viewer's line count stated with what it counts. Every new quote re-fetched and matched; nothing else changes.

### APP-FRAMEWORKS-FIX-REVIEW (appended by APP-FRAMEWORKS-REVIEW, 12-23)

By §Reviews: each finding closed in the text, the new quotes matched at their sources, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### FAST-LINK-RUN

*Plan.* `docs/transport/evidence/fast-link.md` §4 as written: four kernel-shaped cells on a CI runner, its five predictions and checks. Interleaved; a cell where the runner itself saturates claims nothing. It decides whether a WebSocket fills faster than WebTransport on a fast, clean, short link, and from what rate.

### FAST-LINK-RUN-REVIEW

By §Reviews.

### FAST-LINK-RUN-FIX

Appended by FAST-LINK-RUN-REVIEW (`docs/queue/FAST-LINK-RUN-REVIEW/findings.md`). *Plan.* Decided: the rows stand, no
new run; the page is restated from them. Close, in place on `claude/fast-link-run` (PR 683):
* **B1**: §7 reports the QUIC arms' two starts per cell (n, F, F0, F − F0 per mode; split at F0 300 ms, or the split the
  rows argue for, stated), every 40 ms comparison per mode; the 1000 · 40 lead and "four-fifths" go; the 300 · 40
  overflow reading set against the two fast visits (284 drops, ×0.82–0.85 of the WebSocket); `summary.py` prints the
  modes, with a test that fails without them.
* **B2**, simplest first: §2's QUIC initial window corrected in place to the controller's (240 000 B for bbr, source
  quoted), `floors.py` taking it per arm with a test that fails on 12 000, `floors.txt` regenerated, `floors_test.py`'s
  20 Mbit/s fit rerun and reported whatever it gives; P2 and P3 read as registered and, labelled post hoc, against the
  corrected floors.
* **B3**: "the qdiscs see every packet" corrected (§4 as built), the drops called batches in §7 and design.md, the
  ratio to packets removed, the runner's kernel named as not recorded.
* The review's P1 ruling written into §7 as the review's, with the owner's open choice; "provisional" kept only where a
  verdict still rests on one run's medians. **m1–m5** as the findings word them. Nothing else.
Checked by: `summary.py` and `floors.py` regenerate every number on the page; each new test fails on `5ea67b6e7`'s code
(mutated); the diff touches only those lines, the tests and the model; the gate's fast-link, floors and ceiling steps.

### FAST-LINK-RUN-FIX-REVIEW

Blind, §Reviews: B1–B3 and m1–m5 closed or argued, the mode table recomputed from the rows, the new tests mutated,
nothing else changed; ends "ready to merge: branch, commit" or fix rows.

### WT-START-MODE

Appended by FAST-LINK-RUN-REVIEW (B1, the action on a cost the reader pays). *Decides:* why the QUIC arms start ~300 ms
late in 5 of 10 visits at 1000 · 40 and 18 of 20 at 300 · 40, and so whether the product's start can be made the fast
one every time. *Plan.* Theory first, on the page before any counted row, each with what it predicts in the rows:
(a) the bbr controller's first pacing rate set from a slow first RTT sample (a fresh server's handshake), (b) a
handshake or PTO timer, (c) Chrome's flow-control or stream start, (d) the GSO batch at the shaper (B3); options
simplest first, each ruled out by a reading. Run: FAST-LINK-RUN's harness, its 1000 · 40 cell, WT and WT′ only, ten
rounds, seeded and interleaved, with per visit the server's quinn path stats at the first frame and the end (RTT
samples, cwnd, congestion events, lost packets) logged by the lab server only, and Chrome's net log; then the reading
that splits the modes. If one cause is shown, a one-line product change is proposed for the owner, not built.
Nothing in `server/src` but behind a lab feature. Fixtures and limits as FAST-LINK-RUN's.

### WT-START-MODE-REVIEW

Blind, §Reviews.

### WT-START-PROBE-RTT-FIX (appended by WT-START-MODE, 2026-12-23; held for the owner's word)

*Decides:* whether starting quinn BBR's ProbeRtt clock at the connection's start makes every visit's start the fast
one, and costs nothing else. *Plan.* From `docs/transport/evidence/late-quic-start.md` §8 on `claude/wt-start-mode`
(PR 703). (1) A third quinn-proto 0.11.19 patch in `patches/`, applied by `scripts/patch_crate.sh`: `BbrConfig::build`
sets the new controller's `probe_rtt_last_started_at` to `Some(now)`; a unit test that a fresh BBR is not in ProbeRtt
after its first batch, mutated. (2) A page section pushed before any counted row: the prediction (every visit fast,
F0 ~200 ms, F ~450–500 ms at 1000 · 40; nothing else moves in the first 10 s), what refutes it. (3) §7's rig (no net
log), arms today's `bbr` and the patched one, interleaved, ten rounds, both kinds, the server traced in both; one cell
more, 300 · 40, if the first holds. Simplest first: the patch, not a controller change; `cubic-restart` as the default is
a separate decision for the owner (design.md and the code disagree on today's default, §9). Fixtures and limits as
WT-START-MODE's.

*Added 2026-12-23 (WT-START-MODE-REVIEW, m2):* today every slow visit leaves ProbeRtt into ProbeBw (the pipe declared full during the
capped rounds) and every fast one into Startup; the run reads, per visit, the mode BBR is in at frame 0 and whether it reached
ProbeBw before it, as a second check of the prediction. `docs/queue/WT-START-MODE-REVIEW/findings.md`.

### WT-START-PROBE-RTT-FIX-REVIEW

Blind, §Reviews.

### WT-START-WINDOW-READ (appended by WT-START-PROBE-RTT-FIX, 2026-12-23)

*Decides:* why quinn BBR, with its ProbeRtt clock started at the connection, leaves Startup in 7 of 20 visits into a
0.25–0.36 MB window it never grows while its pacing rate reads 2.4–3.0 Gbit/s (`docs/transport/evidence/late-quic-start.md`
§11 on `claude/wt-start-probe-rtt`, PR 739), and whether today's `bbr` can do the same after its start's ProbeRtt.
*Plan, simplest first.* (1) Read quinn-proto 0.11.19's `bbr/mod.rs` and `bw_estimation.rs`, verbatim: what sets `cwnd`
once `is_at_full_bandwidth` (theory: `cwnd + bytes_acked_this_window()`, or the target from the bandwidth estimate),
and what the reported pacing reads. (2) Replay: a unit test driving `BbrConfig::default().build` with the acknowledgement
pattern a kept trace (`rows/trace/1000-40-3-r3-WTs-plain.cc.jsonl.gz`) implies, to reproduce the frozen window offline;
mutated. (3) Only if (2) cannot: the controller trace gains BBR's own fields (bandwidth estimate, `cwnd`,
`is_at_full_bandwidth`, the gains, `bytes_acked` a batch) from its `Debug`, a page section pushed first, then §10's rig,
WT and WTs, ten rounds. End: the defect named at its line, and a fix proposed for the owner (not built in the
product), or why none. Separately the owner's: `cubic-restart` as the default (§9). Nothing on a phone or the lab host.

### WT-START-WINDOW-READ-REVIEW

Blind, §Reviews.

### TRANSPORT-BY-LINK

*The owner, 2026-12-22:* perhaps a WebSocket from the start on a wired, clean link, QUIC with its fallback on a wireless one. *Plan.* Theory from what is measured, no run. (1) What each transport wins and loses by rate, round trip and loss: the fill, a jump, a scroll, the server's CPU; where the two part by more than the bar. (2) **What a page can know:** whether a link is wired (`navigator.connection.type` by browser and system, verbatim; a wired computer behind a lossy path; a wireless one that is clean), against what it can **measure**: the first frames' rate, the round trip, losses the server sees.
(3) Rules, simplest first: always QUIC with fallback; by link type; by a measurement in the first second, remembered for the host; the server's choice. For each, the reader it harms and by how much, and what a change of link mid-session does. A computer on Wi-Fi that moves between access points is counted. End: is a rule worth its code, and the smallest test.

*Added 2026-12-23, the owner:* (4) **what a native client knows**, against a page: the link's type, the system's own estimate of its rate, metered or not, and the event when it changes (Android `NetworkCapabilities`, Apple `NWPath`, Windows and Linux), verbatim from the official references, with what each needs permission for. Is that
a good rule for choosing a transport, or does it mislead (a wired computer behind a slow line, Wi-Fi before a mobile router, a VPN)? One answer for a page, one for an app. Start from FAST-LINK-RUN as its review leaves it: no rate was found above which a WebSocket fills faster, and at 300 Mbit/s and 40 ms it was ahead (provisional).

### TRANSPORT-BY-LINK-REVIEW

By §Reviews.

### TRANSPORT-BY-LINK-FIX (appended by TRANSPORT-BY-LINK-REVIEW, 2026-12-23: blocker B1; M1, m1-m4, n1-n2)

*Plan.* Decides: whether PR 697's verdict (no rule earns its code) stands with every row on file in it. From
`docs/queue/TRANSPORT-BY-LINK-REVIEW/findings.md`, on `claude/transport-by-link`, theory only, no run:
* **B1**, first: add `stacks.md` §6.1's ENT cell (WS 0.842 of WT-TS's fill; enterprise Wi-Fi, a uniform 10 ms reorder at
  90 Mbit/s, 2 ms) to §2 with its limits as `stacks.md` states them (unbalanced, five paired rounds; "a property of this jitter
  model"; the 11-18 build, Chromium 157). Correct in place, as `docs/adr/disk-access.md` §2 does, every "only"/"once" it
  falsifies (§1, §2, §7, design.md T6, lines/transport) and rule D's "no row on file"; say what sees reordering (page, system,
  server), quoting quinn's and the kernel's source if the argument leans on it. Then keep or change the verdict and its test.
* **M1**: cost a race to frame 0 (both dialled, the first frame's transport kept) in §5 on §2's rows: what it wins, what it
  costs the server and the wire, and why it does or does not earn its code.
* **m1 to m4, n1, n2** as the findings word them; nothing else.
Checked by: `scripts/check_links.py` no new unresolved path; the diff touches only the page, T6 and the line's row.

*Added 2026-12-23, the owner:* one table more: each case in which the link's type misleads (a wired computer behind a slow or lossy line, Wi-Fi before a mobile router, a VPN, a dock, a wired hospital network behind a proxy), whether it is real for our readers and how one would know, and what the wrong choice would cost in it. A judgement is labelled so.

### TRANSPORT-BY-LINK-FIX-REVIEW (appended by TRANSPORT-BY-LINK-REVIEW, 2026-12-23)

*Added 2026-12-23:* the table of misleading cases was added to the fix's brief as it was being claimed. If the page lacks it, the review writes it on the fix's branch, theory only, and says so.

Blind, §Reviews: B1, M1, m1 to m4, n1, n2 closed, ENT's numbers and limits as `stacks.md` gives them, nothing else changed;
ends "ready to merge: branch, commit" or fix rows.

### APPLE-NETWORK-CHANGE

*To be verified, 2026-12-22:* "many readers use Apple devices; Safari does not migrate HTTP/3; so the web cannot serve them across a network change, and the product must be native". *Plan.* Take it apart; label each link of the chain. (1) What Safari does with an HTTP/3 `fetch`, a WebTransport session and a WebSocket when the network changes: from WebKit's source and Apple's documents (`connection-migration.md` §4 and §6.2 hold what was read), re-read at today's versions, each platform apart (iPhone, iPad, Mac; every iOS browser is WebKit, with the EU's and Japan's exception stated). (2) **By a run:** Safari on a macOS runner between two interfaces, if one can be built; a simulator shares the Mac's network and is said so if used.
(3) What a reader on Safari then feels: a new dial's cost against a moved connection's, on the product's own numbers; what of it a better re-dial removes. (4) What a native app gains on Apple with each stack (`.handover`'s own rule: other interfaces only when the first is lost; our own QUIC). (5) The conclusion's strength: what must also be true for it to follow, and what would refute it. The share of readers on Apple devices is **not known here**: named as the missing number, with how to get it (the visit reports' browser and system).

### APPLE-NETWORK-CHANGE-REVIEW

Blind, §Reviews, an advocate for the web and one for native.

### APPLE-NETWORK-CHANGE-FIX

*Plan.* Decides: whether PR 680 says only what its run showed, and, by one more cell, whether Safari ends a WebTransport
session when its address goes with nothing sent. From `docs/queue/APPLE-NETWORK-CHANGE-REVIEW/findings.md`, on
`claude/apple-network-change`:
* **B1**, simplest first: correct in place (`docs/adr/disk-access.md` §2's way) every line that reads the close as Safari
  noticing the loss, or a 3 s loss as ending the session whatever the page does: measured is "failed at its first send after
  the address went, 12 of 12". Then a dated section pre-registered and pushed before its run: `quiet` rounds (the page sends
  nothing from the cut until 1 s after the restore; blip 3 s and lost 20 s; both arms; 3 rounds, seeded, both runners), on
  the same workflow; it records `closed` and whether the first ask after the restore is served on the same session. Its
  verdict moves the page's `D_wt` and short-loss lines and the design.md line, whichever way it comes out.
* **M1 to M5** and **m1 to m6** as the findings word them; theory labelled; nothing else.
Checked by: the new run's rows committed byte-identical to its artifact; every figure recomputed from rows; links and
comment budget as before.

### APPLE-NETWORK-CHANGE-FIX-REVIEW

Blind, §Reviews: B1 closed (the correction and the `quiet` cell's pre-registration before its run, its rows what it says),
M1 to M5 and the minors as worded, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### APPLE-NETWORK-CHANGE-FIX-2 (appended by APPLE-NETWORK-CHANGE-FIX-REVIEW, 12-23)

*Plan.* `docs/queue/APPLE-NETWORK-CHANGE-FIX-REVIEW/findings.md` n1 and n2, on `claude/apple-network-change` from
`6cc8d62a2`, in `docs/transport/evidence/apple-network-change.md` only, each corrected in place with a dated note (disk-access
§2's way): n1, §5 *What would strengthen it*'s "the same early close on an iPhone" as the findings word it; n2, the `quiet`
results' server-log line gives `macos-15`'s `closed by peer` and `macos-26`'s `stream reset by peer`, each at the page's own
close, none `timed out`. No run, no other file. Checked: n2's counts from the committed `server.log`s (`grep -c`); links and
comment budget as before. Second round: a blocker found by its review ends `blocked` for the owner.

### APPLE-NETWORK-CHANGE-FIX-2-REVIEW

Blind, §Reviews: n1 and n2 closed as the findings word them, nothing else changed. Ends "ready to merge: branch, commit" or,
a second round past, `blocked` for the owner.

### ELEMENT-BUFFER-CONTROL

*The owner, 2026-12-22:* be sure whether we can control what the browser keeps for a `<video>`. *Start from* `docs/design/us-element-play.md`, `docs/transport/evidence/h3-fetch.md` and the element rows; do not repeat them. *Plan.* Two uses apart. **A plain `src` over HTTP/3:** who decides what is fetched ahead, kept and dropped; can the page read, fill, pin or clear it; ranges and the HTTP cache; a seek back. **Media Source:** what we append and remove; when the browser evicts by itself (its specification, verbatim, and each engine's quota); decoded frames, which no page controls. Then a small cell, headless, on `usb_cine`: buffered ranges against bytes on the wire for a seek ahead, a seek back, a forced quota, a reload.
End: a table of what we control, what we can only influence, what we cannot; and whether that alone discards the element for a scrolled stack, for a cine, or for neither.

### ELEMENT-BUFFER-CONTROL-REVIEW

By §Reviews.

### NEXT-PATHS

*The owner, 2026-12-22:* explore the paths set aside for the next release now; some may be interesting, others need a firm no. *Plan.* Read every line document, survey and queue result that says "next release", "shelved", "not run" or "owed". One list: the path (an HTTP/3 server path for frames beside or instead of WebTransport, the video element, others found), what is already known and from what, **the one question that would decide it**, the cheapest thing that answers it, and what the product gains if yes. Ordered by gain over cost. Nothing re-run that has an answer; a path already refuted is listed with its refutation in one line.
The first three that need no phone and no lab host get their rows and reviews appended here, in this file's form.

### NEXT-PATHS-REVIEW

By §Reviews; check that no refuted path was revived without a new fact.

### DISK-FILLS-FIRST

*The owner, 2026-12-22:* the disk may be full before the threads are; had not been weighed. *Start from* `docs/disk-access/evidence/asked-frame-readers.md` and `docs/adr/disk-access.md`, *Proposed: disk reading at scale*. *Plan.* Theory, then what a run would add. (1) What binds first as sessions grow (the disk's operations, its bandwidth, memory, the network card, CPU), for NVMe, a throttled cloud volume and a shared network volume, by frame size (16 KB to 2 MB), by miss share and link rate: one table, each number labelled. (2) **Four reads at once against one**, for asked frames only: what is gained and what memory is held, for how long, across those frame sizes and session counts; the crossing, if any.
(3) **The fill's own depth**, a separate question: it holds the frame being sent and the next, with 4 MiB asked of the kernel ahead; is the second buffer needed when the kernel already reads ahead, and what is the least that keeps the disk from being waited for. (4) When memory past the page cache runs short, whether reading ahead for many sessions evicts what others need. End: what the three hosts' runs must include that DISK-READERS-PLAN does not, as a change to its script.

### DISK-FILLS-FIRST-REVIEW

By §Reviews.

### DISK-FILLS-FIRST-FIX (appended by DISK-FILLS-FIRST-REVIEW, 12-23 01:06)

*Plan.* From `docs/queue/DISK-FILLS-FIRST-REVIEW/findings.md`. Decided: what `what-binds-first.md` may claim, theory only,
nothing timed. On `claude/disk-fills-first`, each figure corrected in place with a dated note (`docs/adr/disk-access.md` §2 the
model): B1, the card full duplex (a shared volume's card binds at *NIC* ÷ *L* like the rest; card or filer first is unknown);
B2, the volume's 1.3 / 4.9 ms are whole 256 KiB reads, so its latency/transfer split is not derivable from the rows held and
after its burst the read is bandwidth-bound (four at once gains nothing there, **D**, if the cap holds at depth 4), the NVMe's
*t*<sub>lat</sub> less its 16 KiB transfer, §1's 98 Mbit/s sentence; B3, the crossing stated from the page's own formula with
the bar named, so 164 kB reads as the table does; M1, row 171 (`link-conditions.md` §ASKAHEAD) cited in §3 and the fixed 2 MB
arm's reason given beside `--send-window-follows-cwnd`; m1-m4 as worded; B4, a double-read measure in `run.sh`/`summary.py`
that neither a first read of a series the host wrote nor the end-of-fill overhang moves (the findings' smoke rows show both), the
smoke rerun showing it ~1.0 unpressured. The ADR's *What binds first* paragraph, the line doc's bullet and the row's Result
follow the page. Checked by: each changed figure
recomputed in the status file; nothing else on the branch changed.

### DISK-FILLS-FIRST-FIX-REVIEW (appended by DISK-FILLS-FIRST-REVIEW, 12-23)

Blind, §Reviews: B1-B4, M1 and m1-m4 closed as the findings ask, every changed figure recomputed, B4's smoke rerun, nothing else changed; ends
"ready to merge: branch, commit" or fix rows.

### FRAMES-OVER-HTTP3-DESIGN (appended by NEXT-PATHS, 12-22 22:20)

*From* `docs/queue/NEXT-PATHS/page.md` §1 path 1. *Decides:* whether a GET path on the product's own server, at its smallest, is
worth building beside WebTransport: does it keep a reader's fill and exact ask going through a network change, and for how much
code. *Start from, repeat nothing:* `claude/http3-switch-emulated:docs/transport/evidence/http3-switch.md` (the fetch moved 20 of 20
switches on a quinn stand-in; behaviour only), `docs/transport/evidence/h3-fetch.md`, `docs/queue/SMALL-XFER-CAUSE.md` (the lead now
single frames), `claude/migrating-client-design:docs/native/evidence/migrating-client.md` (option B, "a frame door on HTTP/3"), and
the loss cells of HTJ2K-TRANSPORTS-RUN, which time "H3 (the quinn GET path)": cite them, do not rerun them.
*Plan.* (1) Options, simplest first: (a) today, WebTransport alone with the WebSocket fallback; (b) a frame `GET` with ranges on the
server's own quinn endpoint, used only for the fill; (c) (b) for the exact frame too; (d) the GET path in place of WebTransport. For
each: lines and message kinds added or gone, the server's state per reader, the cache, the fallback, the ask during a fill (one
connection's streams against two connections), and what a reader on Safari or Firefox gets (no HTTP/3 migration outside Chromium on
Android, MIGRATING-CLIENT-DESIGN). (2) What a handover costs the reader under each, from measured parts only, the rest labelled
theory: the re-dial's round trips, the noticing, a half-received frame (`fill-cut-cost.md`; with (b) a `Range` resumes it by offset).
(3) One emulator cell on a CI runner, pre-registered and pushed before its first counted round, on the **product's** server and
viewer, not the stand-in: the order of events at a Wi-Fi drop and return (the GET body's last byte before and first after, WT's
failure and re-dial), behaviour only, no time quoted as a phone's; the smallest server change it needs is built on the row's branch
only, behind a flag, and named as lab code. End: build or not, which option, the smallest trial, and what would refute it.

*Added by NEXT-PATHS-REVIEW, 12-23 (`docs/queue/NEXT-PATHS-REVIEW/review.md` B1, m1, m2):* the emulator cell runs with
`CELLULAR_HOLDERS_OFF=1` and the void rule of `http3-switch.md` §No cellular network up at the drop, or reads the drop only:
with cellular always up the emulator's return never reaches the session (`emulator-network-switch.md`, "fails at check 3").
The server change starts from the lab `GET` path already built (`claude/htj2k-transports`, `server/src/transport/lab_get.rs`,
`--features lab-get`), not a second one. HTJ2K-TRANSPORTS-RUN's jump gap (HTTP arms reach frame 40 in ×0.30–0.55 of WT's
time) is weighed against fixing WebTransport's planner (ONE-DOWNLOADER, EXACT-PAUSES-FILL) before it is credited to the wire.

### FRAMES-OVER-HTTP3-DESIGN-REVIEW

Blind, §Reviews, with an advocate for WebTransport alone (option a) who argues its best case before reading the verdict: the
handover's parts recomputed from their sources, the cell's rule pushed before its rows, the stand-in's limits kept out of any claim.

### FIRST-VISIT-ROUND-TRIPS (appended by NEXT-PATHS, 12-22 22:20)

*From* `docs/queue/NEXT-PATHS/page.md` §1 path 2. *Decides:* whether the next release serves the page over HTTP/3 with an HTTPS DNS
record and moves the transport off a port of its own. *Known:* `docs/ARCHITECTURE.md` §The static plane (S40, measured on a stub
resolver rig: an HTTPS record with `alpn=h3` "takes one round trip off every milestone"; the transport on its own port "+1.00 round
trip on the dial"), blocked then by nginx 1.24; the release ships nginx 1.29.8 (`deploy/Containerfile`) listening on TCP only; the
transport on UDP 443 "is the release after V0's" (`docs/queue/UDP-PORT-REACH-FIX.md`, which found published mode needs no server or
client change). *Plan.* (1) What each step needs, read from the release's `deploy/` and sourced: nginx's `listen … quic` and
`Alt-Svc`, an HTTPS record's fields, whether nginx's HTTP/3 and the transport can share UDP 443 on one address (they cannot bind the
same port: a second address or name, or the server answering the page), the cost of each. (2) A cell pre-registered and pushed
before its first counted visit: S40's rig re-pointed at the release's containers in one container or on a CI runner, cold first
visits at 40, 80 and 160 ms, arms (today; HTTP/3 page; plus the record; plus the transport on the page's name or on 443) interleaved
in a seeded order, the milestones as S40 reads them, misses reported. No deployment host is touched or named. End: which steps to
take, their deploy change as a diff on the row's branch (not applied), and what the reader gains in round trips.

*Added by NEXT-PATHS-REVIEW, 12-23 (review m3):* "they cannot bind the same port" is sourced in step (1) or labelled theory;
the web image's `nginx -V` read for `ngx_http_v3_module`.

### FIRST-VISIT-ROUND-TRIPS-REVIEW

By §Reviews.

### FIRST-VISIT-H3-FAIR (appended by FIRST-VISIT-ROUND-TRIPS, 12-23 02:00)

*Plan.* *Decides:* whether `docs/transport/evidence/first-visit-round-trips/deploy-h3-held.diff` (HTTP/3 for the page on the
release's nginx, with its HTTPS record) is applied. *Known:* FIRST-VISIT-ROUND-TRIPS (`claude/first-visit-round-trips`,
its evidence page): the record takes a round trip off the page and the config lands 0.95 round trips after HTTP/2's, a module
asked after the decoder's 300 KB WASM preload landing with it on nginx and not on quic-go; the relay's TCP plane pays no slow
start (`docs/rig-limits.md` §3), so HTTP/2 was flattered. *Options, simplest first:* (1) re-run `today` against `h3-record` on
a plane where TCP pays its own slow start (`link_impair.py --tun`, its row in `rig-limits.md`, the browser and both servers on
the packet path); (2) the same with the WASM preload after the modules or dropped, on both arms; (3) the product viewer's own
cold open in place of the downloader page for whichever arm wins. *Rules out:* HTTP/3 if it still loses at the config on (1)
and (2); *checked by* a page pushed before the first counted visit, 40/80/160 ms, 7 rounds interleaved, misses reported.
End: apply or drop the held diff (a diff on the row's branch, not applied), and the reader's gain in round trips.

### FIRST-VISIT-H3-FAIR-REVIEW

By §Reviews.

### ON-DEMAND-FROM-KEPT (appended by NEXT-PATHS, 12-22 22:20)

*From* `docs/queue/NEXT-PATHS/page.md` §1 path 3; `docs/client/design.md` *Open*, "On demand past the decoder's rate" (the owner,
2026-12-18: "documented now, designed later"). *Decides:* which of (a) a late frame painted when nearer the reader, (b) the passed
frames let go, (c) the frames around the reader decoded from the device's kept copies (the owner's idea, the first candidate) makes a
fast scroll on the on-demand preset show its path, and whether any is worth its code. *Plan.* A best-effort design per option on the
release's code (lines, memory held, decoder work, what *nearby* already does that (c) reuses), each fixed before any run. Then the
decision's own measurement, pre-registered and pushed before its first counted run: the **product's viewer**, headless Chromium,
series already kept on the device (the miss forced through the store's levers, not page-cache eviction), scrolls at three or more
speeds; per step its wait and the frames painted against the steps; today and each option built on the row's branch only,
interleaved in a seeded order on one machine, the A/A spread first, where the machine saturates stated. Times are quoted only between
arms on that machine, never as a phone's. End: the option to build, or none, with the bar it cleared; a defect found appends its fix
row and review.

### ON-DEMAND-FROM-KEPT-REVIEW

Blind, §Reviews, with an advocate for each option before the verdict is read.

### NEXT-PATHS-FIX (appended by NEXT-PATHS-REVIEW, 12-23 01:20)

*Plan.* From `docs/queue/NEXT-PATHS-REVIEW/review.md`. Decided: the page's text only, corrected in place with a dated
*Corrected 2026-12-23* note (CLAUDE.md §Docs); its list, order and rows stay. (1) B2: §5's "never slower than ours on the lab
path" replaced by what the cited rows say (S ahead on single frames and small transfers; the 34 MB fill W +6 to +8 % on the
release, SMALL-XFER-CAUSE; the fill during an ask S worse in one run, `h3-fetch.md` §C3 again); the handover gain stated as the
noticing, unmeasured, plus a half-received frame, not the 1.6–2.7 s re-dial. (2) m1: §1's "queued" for rows already done when
the page was written replaced by their one-line results (HTJ2K-TRANSPORTS-RUN, SHORT-TRANSFER-GAP-FIX, WEBSOCKET-FALLBACK,
DAV1D-ON-NEED, DISK-READERS-PLAN, KEEP-AHEAD-DEPTH), path 1 gaining HTJ2K-TRANSPORTS-RUN's fill tie and jump gap with its
overflow caveat. (3) m4: "for free" in path 1's gain. Checked by: each changed sentence quoted against its source. Nothing run.

### NEXT-PATHS-FIX-REVIEW

By §Reviews: each corrected sentence against its source; nothing else on the page changed.

### FILL-ONE-BUFFER (appended by DISK-FILLS-FIRST, 12-22 22:35)

*Plan.* `docs/disk-access/evidence/what-binds-first.md` §3 (on `claude/disk-fills-first`) predicts, in theory, that the
fill's second buffer (`FillReader`'s `Ahead`, the next frame's read started while the current one is written) ties
today's fill below saturation, because quinn's send window already queues ~10 MB ahead of the link; no arm can test it.
Decided: a lab lever, not a product change. Simplest first: (a) `--fill-one-buffer` under `lab-levers`, which makes
`FillReader::read` read only the named frame and keep the advice as today (no `Ahead::Named`); (b) a constant flip
needs a rebuild per arm and is ruled out by the run's one-build rule. Checked by a test that the lever leaves no read in
flight after `read` returns and today's path still starts one (mutate both), the gate, and a fourth arm `F1` (today's
send window, one buffer) in `run.sh`'s fill stage with the page's §What the runs add and its prediction updated. Nothing
timed for a verdict; a `--plan` and, if the container allows, a smoke of the stage, untimed.

### FILL-ONE-BUFFER-REVIEW

By §Reviews; check the lever reaches the fill on every path (the planner's fill, not the asked reader) and changes
nothing in the default build.

### FILL-ONE-BUFFER-FIX (appended by FILL-ONE-BUFFER-REVIEW, 12-23 05:50)

*Plan.* From `docs/queue/FILL-ONE-BUFFER-REVIEW/findings.md` B1. Decided: a test only, no product change. Deleting
`.fill_one_buffer(self.fill_one_buffer)` from `Sessions::pipeline` (its M4) leaves every test green, so a break would run
`F1` as `F10` and report §3's predicted tie. Simplest first: in `server.rs`'s `lab-levers` test, build the pipeline with
`sessions.pipeline(store, Link::Detached)` and read one fill frame through it, asserting the fill reader names one frame
with the lever and two without (as `the_one_buffer_lever_reaches_the_fill_reader` does), with the least visibility the
test needs; its doc states what it tests. Checked by: M4 and M5 each fail it, the series-server tests in the default,
`telemetry` and `lab-levers` builds, the comment budget. On `claude/fill-one-buffer`, PR 705 updated; nothing else changes.

### FILL-ONE-BUFFER-FIX-REVIEW

By §Reviews: B1 closed, M4 and M5 redone, nothing else changed.

### STALL-PAGE-HANG-FIX

Appended by START-UNDER-BLACKOUT (*A problem found*). *Plan.* Decided: `docs/transport/evidence/stall-at-a-reading-pace.md`
on `claude/stall-from-oldest-ask` says the `release` arm "hung silently at the start in 5 of 13 starts"; those pages were
unfinished, not hung: `run.mjs` printed a page its timeout ended as "0/80 delivered" (fixed on `claude/start-under-blackout`,
#681; two such pages there had 56 and 72 frames, `docs/transport/evidence/start-under-a-blackout.md`). Simplest: correct the
line and its plain-words paragraph in place (they count `done: false` rows as starts that hung), citing #681's page; the
`built` arm's one "Opening handshake failed." is #681's fix, not this change's. Nothing else on the branch changes. Checked
by: the rows' `done` field in `dark*.jsonl` read again, the corrected counts recomputed from them.

### STALL-PAGE-HANG-FIX-REVIEW

Blind, §Reviews: the counts recomputed from the rows, nothing but the page changed; ends "ready to merge: branch, commit"
or fix rows.


### STALL-PAGE-HANG-FIX-2

*From STALL-PAGE-HANG-FIX-REVIEW* (`docs/queue/STALL-PAGE-HANG-FIX-REVIEW/findings.md`). *Plan.* Docs only, on
`claude/stall-from-oldest-ask`. (1) B1: `docs/lines/transport.md` to at most 12 288 bytes (`scripts/gate.sh:88-89`),
measured with `wc -c` on the branch and on `git merge-tree --write-tree origin/claude/release-v0 <tip>`; simplest first:
shorten the entries this PR grew, then older finished entries; never drop an open PR or an owed run (the
LINE-DOCS-RELEASE-REVIEW blocker). (2) m1: the page's Verdict line and plain-words paragraph say the 5 pages are not
shown to have hung, unfinished at 600 s being measured and "still loading" inferred from #681's run; (3) m2: the
doubling wait labelled *theory*, as #681's page does. Corrected in place, nothing else changed. Checked by: `wc -c`
on both trees, `scripts/check_links.py` unchanged (3 unresolved), `git diff --stat` two files.

### STALL-PAGE-HANG-FIX-2-REVIEW

Blind, §Reviews: B1 measured on the merged tree, m1 and m2 as worded, no open PR or owed run dropped from the line
doc, nothing else changed; ends "ready to merge: branch, commit" or blocked for the owner (second round).
### SURFACE-CENSUS-FIX

*From SURFACE-CENSUS-REVIEW* (`docs/queue/SURFACE-CENSUS-REVIEW/findings.md`). *Plan.* Docs only, on
`claude/surface-census`, each claim corrected in place (CLAUDE.md §Docs, `docs/adr/disk-access.md` §2 the model), not
dropped: (1) B1: `surface-census/page.md` C5 and M2 and the page's P4 row say that `check-view.js:97` reads
`stats().exact`, that `seen` holds no per-route exactness, name the lab readers, and P4 becomes "stays unless the lab
counts the split itself"; (2) M2: P2's row says `View.connect`'s one-call form is the app's (`docs/design/client.md:21`,
`viewer.js:350`) and stays, `client.md` C7 to match; M1: U1's row says an old alias is refused by name; (3) m2: P6's
"never run" scoped to the viewer checks, the paint check named; (4) m4: the plain-words paragraph says exact and a drop
were not run; (5) m5: the row and arm names replaced by what each is, and `docs/lines/client.md`'s "everywhere" back to
"on phones and desktops". Checked by: `git grep` of each corrected file:line; comment budget; nothing outside `docs/`.

### SURFACE-CENSUS-FIX-REVIEW

Blind, §Reviews: each finding of `docs/queue/SURFACE-CENSUS-REVIEW/findings.md` the fix names is closed in place,
nothing else changed; ends "ready to merge: branch, commit" or fix rows (the census itself is not merged by any row).

### FIRST-DIAL-CLOSED-CLAUSE

Appended by START-UNDER-BLACKOUT-REVIEW (m1, `docs/queue/START-UNDER-BLACKOUT-REVIEW/findings.md`). *Plan.* Decided: PR #681's
`firstDial` stops dialling once the client is closed (`closed ||`), and no clause sees it: dropping it passes the dispatch rig
756/756. Simplest: one clause in `client/contract/dispatch-rig.ts` beside `aFailedFirstDialIsTriedAsARedialIs`: a first dial
refused (`refuseDials`), `close()` before the next try, then no further dial reaches the fake transport within `redialMs`
and a little more. No product change. Ruled out if the fake transport cannot count dials after close: then the clause counts
them by what it can see, and says so. Checked by: the clause fails with `closed ||` dropped and passes on the tip; the
dispatch rig whole over TS; the full gate where the container can run it, else named.

### FIRST-DIAL-CLOSED-CLAUSE-REVIEW

Blind, §Reviews: the clause's mutant redone, nothing but the rig changed; ends "ready to merge: branch, commit" or fix rows.

### FIRST-DIAL-CLOSED-WAIT-FIX

Appended by FIRST-DIAL-CLOSED-CLAUSE-REVIEW (m1, `docs/queue/FIRST-DIAL-CLOSED-CLAUSE-REVIEW/findings.md`). *Plan.* Decided:
`firstDial` in `client/transport/downloader.js` tests `closed` only when a dial fails, so a `close` during its
`sleep(redialMs)` still sends one more dial (measured: 2 dials, 3 of 3 runs, the dispatch rig's fake transport). Simplest:
`if (closed) throw e;` after the sleep (the probe passed with it, 1 of 1 runs); no other loop touched. First the clause, from the
findings' probe, beside `aClosedClientTriesNoFurtherFirstDial`: a first dial refused, `redialMs` 600, `close` during the
wait, 1 dial counted; it fails on `2078a05de`. Ruled out if the clause cannot land its `close` inside the wait on the rig
(then it says so and a longer `redialMs` is used). Checked by: the clause fails without the line and passes with it;
the dispatch rig whole over TS, and over WASM where the container builds it, else named; the full gate where it runs.

### FIRST-DIAL-CLOSED-WAIT-FIX-REVIEW

Blind, §Reviews: the clause's mutant redone, one product line and the rig changed; ends "ready to merge: branch, commit" or fix rows.

### RULED-OUT-RECHECK

*The owner, 2026-12-23:* worried about how options are investigated: the page inside an app was studied for the first time on 2026-12-20, though the shells had been read in October. *Seen, to be checked:* `docs/native/README.md` §4 (October) judged app shapes for a native client, desktop first; Tauri was noted as "a web UI again" and React Native as failing "desktop first" on Linux. The question
later became a connection that survives a network change, and nobody went back to that table. *Plan.* (1) From the documents, the queue files and the ADRs: every option ruled out, shelved, dominated or paused, with the reason in its own words, the goal it was judged for, and the kind of reason: a hard constraint with its source, a measurement with its fixture, a judgement, or an assumption nobody checked. (2) For each, does the goal or the fact still hold
today? Those that no longer do are named first, each with the cheapest thing that would settle it; a row is appended for each that deserves one, none for the rest. (3) **The frame**, proposed and tried on two past cases, one good and one that failed: what an option study must hold (how it works; what it needs; what it costs and gains, each labelled; what would rule it out; what would bring it back; which goal it is judged for), and one rule for when a goal changes. Short: a rule nobody will follow is not proposed.
An advocate for the way it is done today is heard. Nothing is changed in the standing rules by this row: the owner decides. End: the plain list, and the frame on half a page.

### RULED-OUT-RECHECK-REVIEW

Blind, §Reviews: a sample of ten entries checked against their documents, and a search for ruled-out options the list missed.

### RULED-OUT-CORRECTIONS

*From `docs/queue/RULED-OUT-RECHECK/page.md` §2 (b), (c) and the C69 row of §2 (a).* *Plan.* Decided: each line that still
reads an option as out after a later decision overturned it is corrected in place, `docs/adr/disk-access.md` §2's way
(the old claim kept, struck or marked, the later decision's date and link beside it). Entries: D2, D44, C30, Q2, C31, C41,
D83, D99, Q8, Q11, N43, D51, D52, C69 and R143 (`getStats()` on Chromium 160, `decode/engines.md`:105: corrected where it
is called absent, and one *Open* line in `docs/client/design.md`: whether the stall reads the stack's RTT); the tables in
`docs/queue/RULED-OUT-RECHECK/areas/` give each one's source line. Options, simplest first: (a) one commit per document;
(b) a single pass. Rules out: any change to code, to a decision, or to a claim the page does not list. Checked by:
`scripts/check_links.py` clean; each change named against its entry in the PR body. An entry the worker finds still holds
is left and said so.

*Added 2026-12-23 (WT-START-MODE):* `design.md` §Decided names `cubic-restart` as the default controller; the build's default is `bbr` (since 12-11). Correct the document in place.

### RULED-OUT-CORRECTIONS-REVIEW

Blind, §Reviews: each change read against its later decision; nothing else changed; any entry missed named.

### RULED-OUT-CORRECTIONS-FIX

*Plan.* Decides nothing new: closes B1, M1–M3, m1 and m2's pointer of
`docs/queue/RULED-OUT-CORRECTIONS-REVIEW/findings.md` on `claude/ruled-out-corrections` (PR 706), docs only, the same
in-place way (old claim kept, a dated correction and the later source's link beside it). B1: `docs/client/design.md`
§Decided, the 11-11 resilience row: the clause "the WebSocket (TCP) is measured beside WebTransport for it" goes;
the note says the question is open since 2026-12-20, theory only, nothing run (`network-change.md`'s own words). M1:
`docs/design/wire.md`:157, `bbr` the default since 12-11 (`transport/design.md` §Decided). M2: `client/design.md`
§Open "Where the cache keeps frames": the 10-10 rule lifted 11-30, coded bytes decided and built 12-01 (§Decided, same
page); the item answered or narrowed to what is still open, nothing else in it changed. M3: `transport/design.md`:183
and `client/evidence/report-plan.md`:85–86, :172, `getStats()` present from Chromium 160.0.8173.0, a pre-release build
(`decode/engines.md` row 12). m2: one pointer from `av1/payload-format.md` §8-bit grey as 4:2:0 to
`decode/hardware.md` §18.4. m1: the PR body's "Generated by" footer removed. Options, simplest first: one commit; one a
finding. Rules out: any other line, any code. Checked by: `scripts/check_links.py` no new unresolved link; the
line-doc size step on the branch merged onto `claude/release-v0`; each finding named against its change in the PR body.

### RULED-OUT-CORRECTIONS-FIX-REVIEW

Blind, §Reviews: B1, M1–M3, m1 and m2 closed, each against its later source; nothing else changed; ends "ready to
merge: branch, commit" or fix rows.

### DATA-CHANNEL-SWITCH

*From `docs/queue/RULED-OUT-RECHECK/page.md` §2 (a), entries N36 and Q43.* *Decides:* whether a WebRTC data channel whose
ICE is restarted on a network change (candidate H, `docs/native/evidence/candidate-discovery.md`:165, :192) keeps its
association across a switch where the WebTransport session is re-dialled; if yes, H earns a phone cell in the one sitting
and a design line; if no, it is out for the network change with the emulator's behaviour as its reason, and Safari/iOS
stays its open scope. *Plan.* Behaviour only, on the Android emulator's switch rig as
`docs/transport/evidence/emulator-network-switch.md` runs it (§CI machines of this file): a lab page opens a data channel
to a lab peer on the runner, sends frames, calls `restartIce()` on `navigator.connection`'s change and on a send error;
the WebTransport re-dial runs as the comparator, the arms interleaved in a seeded order. Per switch: the channel kept or
closed, bytes lost, the order of events. Options, simplest first: the browser's own peer on the runner (a second page);
a library peer. Rules out: any time quoted as a phone's; any change to the product. The page with predictions is pushed
before the first counted switch.

### DATA-CHANNEL-SWITCH-REVIEW

Blind, §Reviews, with an advocate for the WebTransport re-dial.

### QUIC-PART-LEVERS

*From `docs/queue/RULED-OUT-RECHECK/page.md` §2 (a), entries R66, R114, R119, R144, C10, N47, N52.* *Decides:* which
levers closed only for want of a browser peer (or of a raw door) come back for the QUIC part of candidates A and C, and
which run settles each. *Plan.* One evidence page under `docs/native/evidence/`, named by its question: per lever, its
original reason quoted, what a quinn peer changes (sourced), what it could gain or cost on a network change (theory,
labelled), and the existing cell or rig that would measure it; R114 (one endpoint per core) read against a migrated
connection's packets with connection-ID steering. 0-RTT is cited where the network-change queue already runs it, not
redone. Rules out: building or running anything. `native/design.md` *Open* gains one line if a lever changes a choice.

### QUIC-PART-LEVERS-REVIEW

Blind, §Reviews: each lever's source re-read; any lever closed for a browser and missed by the page named.

### QUIC-PART-LEVERS-FIX (appended by QUIC-PART-LEVERS-REVIEW, 2026-12-23: blocker B1; M1, m1–m3, n1)

*Plan.* From `docs/queue/QUIC-PART-LEVERS-REVIEW/findings.md`. Decided: the page `docs/native/evidence/quic-part-levers.md`
on `claude/quic-part-levers` only, corrected in place (a retracted claim says *was*); nothing built or run. Simplest
first: (B1) a §1.6 for the client's keep-alive (R10) in the page's form: why it was closed
(`adr/transport-idle-sessions.md:26`), what quinn's `keep_alive_interval` gives (source, quinn-proto 0.11.19
`config/transport.rs:261–266`), what it changes on a move (theory, from `migration-arms-emulated.md:217–223`), the cell
that settles it (C0's fill on Wi-Fi lost with a keep-alive under the idle timeout, in the switch client's existing
emulated run), and a row in §2's table and §3; (M1) §1.5's cost and §3's line state that the v6.12 BPF crypto kfuncs do
not reach `SK_REUSEPORT` (`kernel/bpf/crypto.c:383–386`), with the options the findings list and their costs, labelled
theory; (m1, m2) one line each in §2 for FEC, a forecasting receiver, RESET_STREAM_AT and the client's controller;
(m3, n1) §1.1's and §1.3's wording. Rules out: a new page, a verdict moved without a source. If B1 changes a choice in
`native/design.md` *Open*, that one line moves in the same commit. Checked by: every new quote found at its pin, the line
doc within its size on the merged tree, PR 711 updated.

### QUIC-PART-LEVERS-FIX-REVIEW

Blind, §Reviews: B1, M1, m1–m3, n1 closed against the findings, each new quote re-read at its source, nothing else
changed. Ends "ready to merge: branch, commit" or fix rows.

### QUIC-PART-LEVERS-FIX-2 (appended by QUIC-PART-LEVERS-FIX-REVIEW, 2026-12-23: major N1)

*Plan.* From `docs/queue/QUIC-PART-LEVERS-FIX-REVIEW/findings.md` N1. Decided: `docs/native/evidence/quic-part-levers.md`
on `claude/quic-part-levers` only, corrected in place (*was* given); nothing built or run. §1.5's option 3 says, with the
source (v6.12 `include/net/inet_hashtables.h` `inet_steal_sock`, `net/ipv4/inet_hashtables.c:351–367`,
`net/ipv4/udp.c:2425`, sha256 prefixes in the findings, added to the sources table), that a socket assigned from TC is
re-selected inside a reuseport group, and gives what makes it work (sockets outside a reuseport group, or a hand-off the
reuseport program reads), each with its cost, labelled theory; §3's clause moves with it. Rules out: a verdict moved,
a new page. Checked by: each new quote found at its pin, the line doc within its size on the merged tree, PR 711 updated.

### QUIC-PART-LEVERS-FIX-2-REVIEW

Blind, §Reviews: N1 closed against the findings, each new quote re-read at its source, nothing else changed. Ends
"ready to merge: branch, commit" or fix rows.

### PHONE-OWED-CELLS

*From `docs/queue/RULED-OUT-RECHECK/page.md` §2 (a) and §3.* *Decides:* which cells set aside or withdrawn for want of a
phone enter §The phone: one sitting. *Plan.* For each of R122 (the screen-lock pair), R138 (cancelling queued decodes),
Q14 (the DBT hardware arm, its cells pre-registered), R93 against N72 (`bbr` against cubic-restart on the phone's Wi-Fi
and tether), R157, R135, R136, R120, R73 (the 4× CPU stand-ins): the decision it would move, whether a protocol exists
(cite it) or what one needs, and its cost in sitting time. Proposes the cells to add, with a reason each; the coordinator
or the owner adds them to the sitting table. Rules out: running anything; rewriting an existing protocol.

### PHONE-OWED-CELLS-REVIEW

Blind, §Reviews: each cell's decision and protocol read; a phone-owed entry the page missed named.

### APP-OPTIONS

*The owner, 2026-12-23:* this is a new goal, not the October one of a fast native client, so it starts from zero as its own subproject, in documents only. React Native is to be studied and tried, the others too; what a framework costs depends on what is taken from it; ways that need no socket inside the phone are wanted wherever they exist. *Write* `docs/app/README.md`, the subproject's front page, and one evidence page. *Plan.* (1) **The goal, before any option:** the reader's viewer goes on across a
network change on Android and on Apple devices; the frames exact as today; no slower than the browser's viewer; the least new code to keep; it fits the web platform that exists, and the browser stays a way back. State it, what would show it met, and what is not asked (a rewrite is among the last options). (2) **The options from zero**, from the platforms' own pages and not from our October table: then read `docs/native/`, `app-frameworks.md`, `native-parts.md`, `app-shell-options.md`, `candidate-discovery.md`, and mark each claim used *holds*,
*re-open* or *moot* for this goal. The October plan is not edited; its page gets one line that points here. (3) **Our client by module** (transport, planner and downloader, cache, decoders, painter, the view's worker, interface, telemetry): lines, the browser features each uses, so which run in a JavaScript engine without a browser as they are, with a small stand-in, or not. (4) **Sub-options by what is taken**, in two families kept apart: **the page kept** (loopback WebSocket; no socket: a scheme the app answers, messages, Android's shared memory; HTTP/3 `fetch` in Android's web view, which Chromium
moves by itself, with no native part at all) and **no web view, so nothing between page and app** (React Native with our JavaScript logic and Rust by JSI, Turbo Modules, Nitro or `uniffi-bindgen-react-native`, its worklets, WebAssembly, WebGPU and GL packages; Flutter by FFI; Compose; .NET MAUI; full Rust), each by its own page and its maturity in its own words. (5) **One frame for each:** how it works; what of ours is kept, in lines; what is new, per platform; what it does on a network change, Android and Apple; copies of a frame, threads; what a reader sees differ;
stores and updates; the way back to the browser; judged for which goal; out because (only a sourced constraint eliminates); back if; the one trial that tells most. Rank only where a source or a measurement decides. It fixes what APP-TRIAL-REACT-NATIVE and APP-TRIAL-NO-SOCKET must show, and names any third trial worth its cost. End: one plain table and the owner's choices.

### APP-OPTIONS-REVIEW

Blind, §Reviews, with an advocate for the web view, one for React Native and one for full Rust.

### APP-OPTIONS-FIX

*Plan.* From `docs/queue/APP-OPTIONS-REVIEW/findings.md`, on `claude/app-options` (from `b819f90fe`), each corrected in place, simplest first: B1 the 1.6–2.7 s named a lab page's worst case, a stand-in, the shipped viewer's wait not measured (§1, README §Open 1); B2 the shipped client unchanged in the web view over its own WebTransport, re-dialling, as 4.1 f with its §5 column and a place in trial 1, and the Trusted Web Activity carried or retired in §2.2; B3 Slint's iOS status from its current guide, what `client/native` keeps counted, every §5 column given its goal and its one trial (full Rust: its winit window on the emulator and the simulator across the emulated change); B4 trial 2 says where the bytes go, "after Metro's transpile", §3's React Native count redone by module with each stand-in named; M1 to M7 as the findings say. Each new claim sourced verbatim (fetched, dated) or labelled theory; every source the findings quote is re-fetched, not copied from them. Minors m1 to m10 may be closed in passing. The trials' rows (APP-TRIAL-*) read the corrected page; if one has started, its status file gets a pointer to the findings. Checked by: §Reviews' fix review.

### APP-OPTIONS-FIX-REVIEW

Blind, §Reviews: B1 to B4 and M1 to M7 closed as the findings ask, each new quote matched against its fetched source, nothing else changed; ends "ready to merge: branch, commit" or fix rows.

### VIEWER-IN-APP-SHELL

*Why:* `app-frameworks.md` §6: every route that keeps the page rests on the system's web view, and no run has shown the product's own viewer in one. *Plan.* The shipped viewer page, unchanged but for its start-up guard (relaxed on this branch only), in a `WKWebView` on the iOS simulator from the app's own scheme, and in an Android `WebView` on the emulator, its frames over the loopback WebSocket from the relay (`lab/loopback-relay`). Pre-registered. Passes, on each: a demo series' first frame and its whole fill
painted, painted pixels equal to the decoded ones; a jump, a scroll and a second visit from the cache; the app sent to the background and back, then a frame asked. Each part that fails is named with its cause: that part is what the route would cost. iOS first; if one system blocks, the other is still delivered. Behaviour only: no time is a phone's.

### VIEWER-IN-APP-SHELL-REVIEW

Blind, §Reviews.

### VIEWER-IN-APP-SHELL-FIX

*Plan.* From `docs/queue/VIEWER-IN-APP-SHELL-REVIEW/findings.md`, on `claude/viewer-in-app-shell` (from `1451d22d2`), the page corrected in place, simplest first. **B1:** §Results and the Result say what the row iOS 18.6 round 3 *again* shows (51 of 56, `fillMs null`, frame 55 never arrived) and the 48 s first fill beside it; then its cause: the relay's and the server's logs timestamped and kept per visit (lab only), and the iOS arm rerun under the protocol as written, as a dated section (3 rounds, both runtimes; a run named counted before it starts). If the stall recurs, say where the frames stopped (the server sent, the relay forwarded, the page received); a cause in the relay is fixed in the lab, one in the product appends its own fix row and review; if it does not recur, say "1 of 9 fills on iOS 18.6, cause not found" and what would find it. **M1:** the Android read-backs' Δ 1 said to be inside `client/paint/README.md`'s measured fractional bound at a non-integer DPR, not a route cost; the line doc's owed item corrected. **M2:** the interception claim scoped to this shell at WebView 133 and 162, or the smallest check run (a page on `appassets.androidplatform.net` starting a module worker inside a worker, one static import, each intercepted path logged) on the Android job, or a source quoted verbatim. Minors m1 to m4 may be closed in passing. Behaviour only; no time is a phone's. Checked by: §Reviews' fix review.

### VIEWER-IN-APP-SHELL-FIX-REVIEW

Blind, §Reviews: B1, M1, M2 closed as the findings ask; the rerun named counted before it started and its rows recomputed; nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### TCP-CONTROLLERS

*The owner, 2026-12-23:* can a WebSocket run BBR and the others, to compare; and is it right that without one lost packet holding up the rest QUIC is faster or the same, depending on loss. *Known, start there:* H2-ARM-RUN and its extension (HTTP/2 under the kernel's BBR and CUBIC beside our session), FAST-LINK-RUN (a WebSocket under the kernel's BBR, clean links only). *Missing:* our own client over both transports, under loss, with the controllers crossed, and quinn's `bbr-delivered`. *Plan.* The product's client and server; arms: WebTransport under `cubic-restart`, `bbr`, `bbr-delivered`; WebSocket under the kernel's `cubic` and
`bbr` (`TCP_CONGESTION`, read back from the socket), and an A/A. Cells, few: clean, 1 % random loss and burst loss at 20 to 50 Mbit/s and 40 to 60 ms; one deep queue; one policed. Three readings, kept apart: the fill's end; **how long a frame waits for one lost before it** (each frame's arrival, the longest gap); an asked frame during a fill. With them the bytes sent and dropped, and the server's CPU for a fill. Predictions first, among them: the fill's end follows the controller, not the transport; the frame waits and the ask are where the missing head-of-line blocking shows. The kernel's BBR and quinn's are two
programs: a difference between them is said to be the controller's, and only the crossed arms may speak of the transport. One lost packet's life in each, in plain words, for the owner to learn from. A cell where the runner saturates claims nothing.

### TCP-CONTROLLERS-REVIEW

Blind, §Reviews.

### TCP-CONTROLLERS-FIX

*Appended by TCP-CONTROLLERS (2026-12-23), its rule "a problem found gets its action the same day".* *Why:*
`docs/transport/evidence/tcp-controllers.md` §10 (PR 723): the deploy sets no TCP controller, so the WebSocket fallback runs on
the host's default (`cubic` on a stock Linux), whose fill at 1 % loss was ×6–21 of the kernel's `bbr`; and WS-cubic re-dialled
in 17 of 40 visits on bursty loss (derived from bytes: the rows log no dial). *Plan.* (1) The server sets `TCP_CONGESTION`
`bbr` on each accepted WebSocket socket, reads it back, names it in the banner (`ws_congestion=`); refused (no `tcp_bbr` on the
host), it logs one WARN and keeps the default, never refuses the session; an option to choose another, as `--congestion` does for
QUIC; tests for set, read back and refused. Simplest first: the socket option, not a sysctl in the deploy (a sysctl reaches every
TCP socket on the host, the web server's too). (2) The rig's page records each dial and re-dial with its time; a re-dial counted in
the row. (3) Run on runners, interleaved, `b1-40` and `r1-40`: WS (product default after the change) against WS with the option
set to `cubic`, ten rounds, two runs, the page's rule (`aa_rule.py`); read the re-dials directly, and say whether the downloader's
3 s silence rule fires during TCP's backoff and what it costs; that rule's change, if any, is proposed to the owner, not made.

### TCP-CONTROLLERS-FIX-REVIEW

Blind, §Reviews: the server change and its tests (mutated), the dial log, the run against the plan.

### TCP-CONTROLLERS-PAGE-FIX

*Appended by TCP-CONTROLLERS-REVIEW (2026-12-23).* *Why:* `docs/queue/TCP-CONTROLLERS-REVIEW/findings.md` B1: §10's outcome,
§11 and design.md's T6 say the WebSocket filled 1–7 % behind WebTransport under the same family; under CUBIC the rows say
WS-cubic ÷ WT-cubic 0.93 (`c40-police`, `better`) and 0.81–0.84 (`b1-40`, `tie`). *Plan.* Decided: the wording of three
places only, no rerun, no number recomputed but these. (1) §10's outcome and §11 corrected in place, the CUBIC side stated
with its verdicts (ahead under BBR by 1–7 %; under CUBIC 7 % behind on the policer, a tie at `b1-40` at 0.81–0.84, 1.00–1.06
elsewhere), §1's verdict unchanged; (2) design.md T6's range to ×0.81–1.07 or split by family; (3) m1–m3 of the findings in
the same commit. Checked by: each changed figure read from `lab/tcp-controllers/rows/counted/summary.md`; nothing else in the
page changed (`git diff`); line doc's size step on a scratch merge onto `claude/fast-link-run`.

### TCP-CONTROLLERS-PAGE-FIX-REVIEW

Blind, §Reviews: B1 and m1–m3 closed, each figure against `summary.md`, nothing else changed. Ends "ready to merge: branch,
commit" or fix rows.

### PHONE-SITTING-1-READ

*The data:* `docs/queue/PHONE-SITTING-1-2026-12-22.md` and its rows, `docs/phone-rows/raw/2026-12-22/phone-sitting-1/`; the session that ran it applied no rule. *Plan.* (1) Recompute its tables from the rows. Apply the rules fixed before the run, as written: cell S's to *nearby* and *on demand*, the links' bands, the probe's checks. A rule that cannot be applied is said so, not bent. (2) Two cautions come with cell S: "40 held" counts steps painted, not frames on the phone when Wi-Fi went; *on demand* first asked 6 s after the loss, since frames come
in groups of 8, so it met the switch late. Say what each leaves unproven. (3) Mobile data stays 2.23 to 2.93 s after Wi-Fi is back, 21 of 21, where about 30 s was predicted: correct the claims built on the old figure (sitting 2's connect-first arm, sitting 3's conditions, `network-change.md`), and say whether 2.2 s is enough to open a second connection and move, on the measured dial. (4) The links: frames over their bands while fills are inside: an idle phone's slow clocks is a theory; name the smallest check. Against the network's 53 to 65 ms a
frame, does any link bind? WebSocket not measured: no word on it. Fixtures and limits as the status names them.

### PHONE-SITTING-1-READ-REVIEW

Blind, §Reviews.

### PHONE-SITTING-1-READ-FIX

*Plan.* Decides: the labels on the read's design lines; no number and no rule verdict on cell S, the 30 s or the links moves.
From `docs/queue/PHONE-SITTING-1-READ-REVIEW/findings.md`, corrected in place on `claude/phone-sitting-1-read` (PR 708) and in
`docs/queue/PHONE-SITTING-1-READ/read.md` and `docs/queue/PHONE-SHORT-SITTING/page.md` on the ledger:
* **B1**: `docs/transport/design.md` and `network-change.md` §5: the OS's default moves within 0.2 s (*measured*); "the rest is
  the browser's noticing" is *derived* across two evenings and holds only if mobile carries packets at the OS's move, not in
  the rows. One clause each, as §8 already has it.
* **B2**: the third reading is **not seen** as written (5.4–5.5 s fixed; 7.6 s measured, 5.7–6.1 s derived); that 12-10's
  5.4–5.5 s was the OS removing the cellular network is *derived*, "consistent with", in the read's table, the sitting page,
  §7 (not "explained") and §8 (5.7–6.1 s marked derived).
* m1–m6 as the findings give them: the lag 0.31 s and the derived times recomputed with it; step 2's `CALLBACK_LOST` 0.08 s;
  the "Switching" lines' target read from order, said so; the fill-rate line printed by `tools/cell_s.py`; the owner's
  paragraph's "maker sets it shorter" as theory; the on-demand steps' medians 11.5–14.5 ms.
Checked by: the read's tools rerun to the same output plus the new line; the link check no worse than `claude/release-v0`.

### PHONE-SITTING-1-READ-FIX-REVIEW

Blind, §Reviews: B1, B2 and m1–m6 closed, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### PROBE-LOOPBACK-FIX

*Measured on the phone, 2026-12-23:* `EchoServer.kt` listens on `InetAddress.getLoopbackAddress()`, `::1` there, and the page dials `127.0.0.1`: every WebSocket check failed for the probe's own fault. *Plan.* Listen on `127.0.0.1` by its number, the address the page dials; one test that fails when the listener's address and the dialled one differ. Say why the emulator did not show it, from the platform's source. Second: the first two buttons are drawn under the title bar on Android 16 with target 37; keep them clear of it, checked on the emulator by a tap at their place. Third:
before any timed visit the probe opens its WebSocket once and shows in plain words if it cannot. `viewer_cells.py` (its own branch, merged in the release) also gets two plain messages: a deploy whose report has no `steps`, and Chrome in the background. Any in-app relay has the same trap: one line where the app's design names the link. CI builds both apps; their checksums go in the run sheet's step 6 and 7 for the next sitting, which repeats W1, W2, W1t and the timed WebSocket beside one other link.

### PROBE-LOOPBACK-FIX-REVIEW

Blind, §Reviews.

### SWITCH-BEST-DESIGNS

*The owner, 2026-12-23:* neither reconnecting nor moving has been weighed at its best, nor with all of moving's benefits; acting before the old network goes is a third thing that either can use. *Start from* `network-change.md`, `native-migration.md` §4, `migration-mechanics.md`, `migrating-client.md` §3, and the phone's rows of 2026-12-22 (mobile data stays 2.23 to 2.93 s after Wi-Fi returns). *Plan.* Theory, on the numbers on file. Two axes: **reconnect or move**; **after the loss, on the system's signal, or before it** (a second path opened early). For each of the six, its best
design: every round trip, what is lost and sent again, what the server must do, what a browser, an Android app and an Apple app can each do of it. The benefits of moving in full, each with its worth in time or bytes and the case where it is largest: half-received frames (by frame size), asks in flight, the sender's speed, the server's place, a short drop ridden out, many switches in a row, a jump or a scroll during the switch. Then what separates the best reconnect from the best move, as a range and not one number, by switch: Wi-Fi lost, Wi-Fi back, fading Wi-Fi, between access points, a tunnel.
Warning signs before a loss (signal strength, a slowing link, Android's `onLosing`, Apple's better path) with their false alarms. End: which cells of sitting 3 decide it, what to change in them, and the smallest emulator run first.

*Suggestions of the owner's, 2026-12-22 (theory, to be weighed, not taken as right):* (1) a **standby connection** already open on mobile while Wi-Fi is in use: an ask costs one round trip on the loss, against 2 for a re-dial and 2 to 3 for a move; its price a second place in the admission count, battery, some data. (2) **Mobile used whenever it is already on:** Android says per network what is acceptable (`ConnectivityManager.getMultipathPreference`: `RELIABILITY`, `HANDOVER`, `PERFORMANCE`). (3) **Doing nothing, with a client keep-alive** below the idle timeout: the emulated run
sent none, and 78 of 80 fills on Wi-Fi lost never finished; the first PING should move it. (4) **A larger first message after a move**, since the server may send three times what it received before the address is checked: about 4.8 kB might bring the answer in one round trip. (5) **Probing the new path first** buys safety, not speed, with a quinn server. (6) Explain why, with the default moved 500 ms late, the emulated move waited 190 ms (315 at 1 % loss) and the re-dial 108: a guess, the ask lost on the old path waits for its resend timer. (7) **A fast re-dial is needed whatever wins:** IPv4 to IPv6, a server restart, a long time in the background.

### SWITCH-BEST-DESIGNS-REVIEW

Blind, §Reviews, an advocate for each side.

### SWITCH-BEST-DESIGNS-FIX

*Appended by SWITCH-BEST-DESIGNS-REVIEW, 2026-12-23* (`docs/queue/SWITCH-BEST-DESIGNS-REVIEW/findings.md`). *Plan.* On `claude/switch-best-designs`, the page only, corrected in place (`docs/adr/disk-access.md` §2's form). B1: recompute `ΔX` with the second window's stall as `max(0, R − 240 000 B / rate)`; recompute §4's ranges keeping `R` the same term on both sides; M2 against a dial at the signal over *NM* §4's `[−ΔX, +R − ΔX]`; the tunnel row says which design it compares and gives 0 against a reconnect that keeps its old session; the browser's R1 with the opening ask in the URL (`2.1–2.5R + X(F)`); then the headline, §7's prediction and design.md's one line from the new numbers. B2: read whether quinn-proto at the release's pin answers a PATH_CHALLENGE from a new address on a connection that has not moved (quoted with file and line), or write "not read" and mark the headline and §7 item 4 provisional on it. M1–M5 and m1–m4 as the findings say. Checked by: each changed number recomputed in the page from its terms; `check_links.py` none new; the line-doc size step on a scratch merge onto `claude/release-v0`. Nothing runs.

### SWITCH-BEST-DESIGNS-FIX-REVIEW

Blind, §Reviews: B1's arithmetic redone, B2's quote read at its file and line, nothing else changed.

### SWITCH-WAIT-FIRST-ASK

*Found by SWITCH-BEST-DESIGNS, 2026-12-23* (`docs/transport/evidence/switch-designs.md` §6 item 6, on `claude/switch-best-designs`): `lab/switch-client/emulated_rows.py` times a pace wait from a frame's **last** ask (`asks = {f: t …}` over the rows in order), and D1's re-ask on the new connection (`run.rs` `ask_again`) is logged as an ask, so D1's wait starts after its dial and hides it and `S_b`; on the committed rows both arms land at 690–693 ms after a 500 ms switch, where the page reports 108 against 190. *Plan.* Time each wait from the frame's first ask (or the switch, the later), as `native-migration.md` §5.3's statistic says, and add each frame's landing time from the switch; one test on rows with an ask then a re-ask that fails on the current rule; mutate it. Recompute `migration-arms-emulated.md`'s summaries from the committed rows, correct its medians in place, and check its verdict's line on the bands. Say in the page how sitting 3's read must time its waits (the same rule). Nothing runs.

### SWITCH-WAIT-FIRST-ASK-REVIEW

Blind, §Reviews.

### SHORT-DROPS

*The owner, 2026-12-23:* what is a drop, how does it happen, is it common, and what do other browsers do? *Plan.* (1) The kinds, from standards and measurement papers, quoted: packets lost with the address kept (a weak signal, a lift), the address lost and the same one back, a new address; how long and how often each is reported, on Wi-Fi and mobile; what is not known is said. Which our visit reports could count, without a new field if possible. (2) The Safari cell of `apple-network-change.md`, as built, for Chrome and Firefox on a CI runner
beside Safari where they run on macOS: the address taken away for 3 s and 20 s, with the page asking and with it quiet; and a second cut, packets lost for 3 s with the address kept. WebTransport, WebSocket and HTTP/3 `fetch`. Reads: session alive or closed, when, and the next frame's wait. Predictions first, from each engine's source. Behaviour only. (3) If a session ends at a send into a short drop, whether the client should hold its asks until the network is back, and the smallest way to see it.

### SHORT-DROPS-REVIEW

Blind, §Reviews.

### SHORT-DROPS-FIX (appended by SHORT-DROPS-REVIEW, 12-23 06:30)

*Plan.* `docs/queue/SHORT-DROPS-REVIEW/findings.md`. Decided: B1 only changes files; the measurement stands. B1, simplest
first: remove the six `lab/short-drops/rows/*/caddy.log` from the branch (nothing cites them; Caddy's version is in
`where.txt`) and list `caddy.log` in `lab/short-drops/.gitignore`, so the rig's next row does not bring them back; ruled
out only if a claim needs a line of them, then replace the runner's home with `~` in those lines. m1–m4 are wording in
`short-drops.md` and `docs/transport/design.md`, each changed in place. Checked by: `scripts/check_personal_paths.sh`
"no personal path", `scripts/check_links.py` no new unresolved link, the line-doc size step, all on the branch merged onto
`claude/apple-network-change` in a scratch tree; `scripts/gate.sh --quick` where the container runs it, each skipped step named.

### SHORT-DROPS-FIX-REVIEW (appended by SHORT-DROPS-REVIEW, 12-23 06:30)

Blind, §Reviews: B1 closed (the step's output quoted), m1–m4 as findings say, nothing else changed. Ends "ready to merge:
branch, commit" or fix rows.

### VIEWER-ACROSS-DROPS (appended by SHORT-DROPS, 12-23 06:20)

*Plan.* `short-drops.md` §3: Chrome and Safari end WebTransport at a send into a removed address (12 of 12 each), Chrome
also at its 15 s keep-alive; what the reader then waits is the product's downloader's re-dial (`redialMs: 1000, tries: 5`),
not measured. Decides whether the re-dial needs a change for short drops: (a) the owed frame painted within about
`redialMs` of the path's return after a 3 s loss, nothing to do; (b) later, or `lost` after 3 s: the re-dial's schedule is
the fix, its row appended. Run the product's viewer (the real thing), not the bare session, on one macOS runner, Chrome
and Safari, `removed-3s` and `removed-20s`, asking (the reader stepping every 500 ms from the cut), three rounds a cell,
interleaved by seed; reads: the owed frame's paint after the restore, the dials the server logs, any `lost`. Predictions
first, from `client/transport/downloader.js`. Behaviour only. `lab/short-drops/` is the rig to extend.

### VIEWER-ACROSS-DROPS-REVIEW (appended by SHORT-DROPS, 12-23 06:20)

Blind, §Reviews.

### REDIAL-AFTER-DROP-FIX (appended by VIEWER-ACROSS-DROPS, 12-23 07:35)

*Plan.* `redial-after-a-drop.md` (PR 721), outcome (b): Chrome paints the reader's frame R+2.06 s after a 3 s address loss,
3 of 3, past the pre-registered 1.5 s; a handshake reached the server about R+0.9 s and the client ended it; and every
re-dial, 11 of 11, re-asked the four frames the reader had left ahead of the one on screen. Decided: the fix is the
downloader's (`client/transport/downloader.js`, `resume()`, `reaskOwed()`), measured on the same rig, interleaved
against the current code. Options, simplest first: (1) re-ask only the frames still wanted, the one on screen first —
rules it out: a left frame the view still counts on; (2) a re-dial that does not hold a dial made while the path was
gone for its whole `dialMs` (a fresh dial every `redialMs` while one is pending, the first to open adopted) — rules it
out: two handshakes racing at the server's admission, or a dial budget the browser enforces; (3) both. Read the owed
ask's `ask written` and paint per round, Chrome `none`, `removed-3s`, `removed-20s`, three rounds a cell, both arms one
seeded order; Safari's cells only once SAFARI-STEPPING-STALL has read its control. Done when the 3 s cell is within
1.5 s, 3 of 3, with the control unchanged, or the page says why not. Mutate the new test.

*Addendum (VIEWER-ACROSS-DROPS-REVIEW, 12-23 07:39, its B1 in `docs/queue/VIEWER-ACROSS-DROPS-REVIEW/findings.md`).* The
rows do not show a dial held for its `dialMs`: in 4 of 5 counted `removed-3s` rounds a handshake reached the server at
R+0.16–0.95 s and the client refused it (`error 46`, or `aborted by peer`), and the serving asks came about 1.1 s later,
which fits a failed dial plus `redialMs`. So before choosing among the options, read the client's own trace of each dial
(start, end, error name) on one setup round; add as an option, if it shows that, a re-dial without the `redialMs` wait
after a dial that failed once the path was back, and say why the client refuses the crossing handshake.

### REDIAL-AFTER-DROP-FIX-REVIEW (appended by VIEWER-ACROSS-DROPS, 12-23 07:35)

Blind, §Reviews.

### SAFARI-STEPPING-STALL (appended by VIEWER-ACROSS-DROPS, 12-23 07:35)

*Plan.* `redial-after-a-drop.md` (PR 721), Safari's control: on the product's viewer, `?preset=on-demand`, a reader
stepping every 500 ms with no cut, Safari 27.2 painted one step and then none in 60 s, 3 of 3 counted and 2 of 2 setup;
the server wrote the next asks about 16 s after the first step on the same session, and the page showed "the WebGL2
context was lost" at 15.4–15.5 s. Chrome on the same runner painted every step. Decided first: which side holds the asks
(the page, Safari's WebTransport, or the server) and whether the lost context is the runner's GPU. Options, simplest
first: (1) the same rounds with steps 2 s apart, and with one step only, to see if pace matters; (2) the downloader's
own trace of each ask's send against `ask written`; (3) the TypeScript client's WebSocket on the same page (`?client=ws`)
to separate the transport from the painter; (4) a `macos-15` runner for the GPU. Behaviour only, the same rig
(`lab/redial-after-drop/`). Ends with the cause and its fix row, or a page that says it is the runner's and why.

### SAFARI-STEPPING-STALL-REVIEW (appended by VIEWER-ACROSS-DROPS, 12-23 07:35)

Blind, §Reviews.

### SAFARI-PAINT-HOLD-FIX (appended by SAFARI-STEPPING-STALL, 12-23 08:30)

*Plan.* `docs/client/evidence/where-safari-holds-the-asks.md` (on `claude/safari-stepping-stall`) §6, verdict (a): on two
macOS runner images Safari 27.2's view worker answers nothing 16.04–16.11 s from a page's second paint, until Safari loses
the WebGL2 context; asks wait behind it, 20 of 20 rounds; and the painter never paints after the loss. Decided first:
which call holds the thread. Read it on the same rig (`lab/redial-after-drop/`, `held_asks.py` arm `one`), Safari and
Chrome, by a lab-only timing of each WebGL call in `client/paint/paint-worker.js` and of the gap to the view worker's next
task (no product change for the reading). Then options, simplest first: (1) if it is a texture's delete or re-create in
`upload()`, keep the textures and re-upload into them when the size is unchanged — rules it out: the hold persists with
no delete; (2) if it is the frame's hand-off at the task's end, a `preserveDrawingBuffer` or an explicit
`transferToImageBitmap` hand-off — rules it out: the hold persists, or Chrome's paint slows (interleaved, Chrome's
`chrome-500ms` cell); (3) whichever holds, a `webglcontextrestored` handler that remakes the painter's state and
repaints the current frame — checked by the arm `one` painting again after the loss. Done when Safari's `500ms` arm
paints 7 of 7 steps on both runner images with the probe silent under 2 s, Chrome unchanged, the new test mutated; or the
page says why not. If the hold is in Safari alone with nothing the page can change, the page says so and the owner's
check on a real Mac or iPhone (`?preset=on-demand`, a few steps) decides whether it ships as a known limit.
*Read first* (SAFARI-STEPPING-STALL-REVIEW, B1): the rows do not show the view worker held until the loss. Its loss
handler ran 0.48–1.00 s before the release, and the release comes at about 16 s whatever the loss's time. The probe
waits on the downloader's worker as well. So the first reading tells the two workers apart: each one posts a
lab-only heartbeat from its own timer, stamped by the page. Only then time the calls in the worker that is silent.

### SAFARI-PAINT-HOLD-FIX-REVIEW (appended by SAFARI-STEPPING-STALL, 12-23 08:30)

Blind, §Reviews.

### SAFARI-STEPPING-STALL-FIX (appended by SAFARI-STEPPING-STALL-REVIEW, 12-23 08:40: blocker B1; m1–m3)

*Plan.* `docs/queue/SAFARI-STEPPING-STALL-REVIEW/findings.md` B1. Decided: the words only, on `claude/safari-stepping-stall`
(PR 726), no run. The page `where-safari-holds-the-asks.md` §6 and §7, the PR body, `design.md`'s §Open entry,
`redial-after-a-drop.md`'s correction and `docs/lines/client.md` say what the rows show: the stall is in the page's
workers, not the transport or the server (stands); the probe's answer crosses the view worker and the downloader's worker,
so which is held is not read; the view worker posted the loss 0.48–1.00 s before the release, which falls at 16.04–16.10 s
from the step whatever the loss's time; the page's main thread ran on time (the steps' own timers). Simplest first:
(1) correct in place, *Corrected 2026-12-23* as the page's model; (2) if a sentence cannot be made true from the rows,
drop the claim and say so. m1–m3 as a clause each. Checked by: each number in the changed lines found in
`recompute.txt` or the committed rows; the line doc within 12 288 bytes on a scratch merge onto `claude/viewer-across-drops`
(12 284 now: trim to fit).

### SAFARI-STEPPING-STALL-FIX-REVIEW (appended by SAFARI-STEPPING-STALL-REVIEW, 12-23 08:40)

Blind, §Reviews.

### VIEWER-ACROSS-DROPS-FIX (appended by VIEWER-ACROSS-DROPS-REVIEW, 12-23 07:39: blocker B1; m1–m3)

*Plan.* `docs/queue/VIEWER-ACROSS-DROPS-REVIEW/findings.md` B1. Decided: the page's words only, on `claude/viewer-across-drops`
(PR 721), no run. Simplest first: (1) §Results reports every handshake the server saw after the restore in the
`removed-3s` rounds (`error 46` at R+0.16–0.17 s in orders 13 and 16; `aborted by peer` at R+0.89–0.95 s in 6, 7, 13);
(2) §Verdict's mechanism sentence and the owner's paragraph corrected in place (CLAUDE.md §Docs, the retraction model):
the rows fit a crossing handshake refused by the client plus `redialMs`, not a dial held for `dialMs`, labelled *derived*,
with what decides it (the client's trace of each dial); (3) m3, the setup bullet's "new session" checked against setup
run 2's rows; m1, m2 noted for the reruns. Rules it out: a row read that contradicts the table in B1. Checked by: each new
number found in the committed rows; the decision (b) and the thresholds unchanged; the line doc within its size.

### VIEWER-ACROSS-DROPS-FIX-REVIEW (appended by VIEWER-ACROSS-DROPS-REVIEW, 12-23 07:39)

Blind, §Reviews: B1 and m3 closed against the rows, nothing else changed. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### APP-TRIAL-REACT-NATIVE

*The owner, 2026-12-23:* to be tried, not only read. Runs what APP-OPTIONS fixed for it, no more. *Plan.* The smallest app that tells whether this way can hold the viewer with **no web view and no socket inside the phone**: a React Native app on the Android emulator and the iOS simulator; our Rust session and decoder bound as a native module; our planner's JavaScript run as it is where it touches no browser feature; a native view that paints. Passes when one demo series' first frame and fill are painted exact, a jump and a scroll work, and the session goes on across an emulated network change.
Recorded: what of our JavaScript ran untouched, what needed a stand-in, lines written per platform, copies of a frame, which thread each step holds. A part that cannot be done is the result: named, with its cause. Behaviour, not time. Versions pinned; no store, no account.

### APP-TRIAL-REACT-NATIVE-REVIEW

Blind, §Reviews.

### APP-TRIAL-REACT-NATIVE-FIX (appended by APP-TRIAL-REACT-NATIVE-REVIEW, 12-23 06:55)

*Plan.* `docs/queue/APP-TRIAL-REACT-NATIVE-REVIEW/findings.md`. Decided: the gate green on the branch merged onto
`claude/release-v0`, and the page's claims within what the rows show. B1, simplest first: in `lab/`, `cargo update -p <crate>
--precise <root's version>` for each crate `scripts/dep_audit.py`'s `lab_lock_follows_root()` names (wgpu, naga, indexmap, …)
and `jni` 0.22.4 in `lab/rn-app/core` with `android.rs` adapted; ruled out only if a crate cannot resolve at the root's
version, then name it and its cause. Then rn-app.yml repeated at the fixed commit, uploading the visits' `.rgba` and
`.samples` (m3); if M1 is answered by a step rather than wording, a frame asked on the second session (the store emptied)
before the jump, declared in the page before the run. Its rows a dated section of the page (the first run's stay);
M1, m1, m2, m4, n1–n3 changed in place. Checked by: `lab_lock_follows_root()` empty and the comment budget, line-doc size,
personal paths and links on the merged tree in a scratch tree; `scripts/gate.sh --quick` where the container runs it, each
skipped step named.

### APP-TRIAL-REACT-NATIVE-FIX-REVIEW (appended by APP-TRIAL-REACT-NATIVE-REVIEW, 12-23 06:55)

Blind, §Reviews: B1 closed (the drift check's output on the merged tree quoted), the repeated run's rows read and the
paints recomputed from its `.rgba`, M1 and the minors as the findings say, nothing else changed. Ends "ready to merge:
branch, commit" or fix rows.

### APP-TRIAL-NO-SOCKET

*The owner, 2026-12-23:* ways that need no socket inside the phone, wherever they exist. *Plan.* VIEWER-IN-APP-SHELL's shells and pass conditions, the WebSocket replaced: on iOS by the app's own scheme, on Android by its message channel and its shared memory, and, apart, by the web view's own HTTP/3 `fetch` with no native transport. What changes in the page (lines, one carrier behind `TransportSession`), what happens in the background and on return, across an emulated network change, and the copies of a frame; the phone's timings of 2026-12-23 for each link are quoted, not remeasured. Behaviour, not time.

### APP-TRIAL-NO-SOCKET-REVIEW

Blind, §Reviews.

### APP-TRIAL-NO-SOCKET-FIX (appended by APP-TRIAL-NO-SOCKET-REVIEW, 12-23)

*Plan.* From `docs/queue/APP-TRIAL-NO-SOCKET-REVIEW/findings.md`, on `claude/app-trial-no-socket` from `ce32f9143`, the
page corrected in place, simplest first; no rerun of the emulators. **B1:** the runner's path prefix cut from
`setup-797c4485c/h3-stock-driver.log` (or its traceback dropped, the error kept); `lab_get.rs` given as a link on its branch
or beside its commit. **M1:** the longest silence across a switch recomputed from `summary-fetch.txt`'s
`longest_silence_ms` (drops and returns apart), the reading named. **M2:** `fake-app.ts`'s scheme body re-chunked at seeded
arbitrary boundaries, a test that fails with `if (have < 5) break;` removed; the scheme's `/close` dropped from
`app-session.ts` and `Shell.swift` if the abort is the close (simplest), else a test that tells them apart; every mutant
and its result named in the page. m1 to m3 as the findings say (m1: one round's net log read for migration events if the
workflow gives it cheaply, else the verdict worded as the observation). Checked by: the contract on the three links, the
mutants rerun, `check_personal_paths.sh`, `check_links.py` (no new unresolved), the comment budget and the line-doc size
on the merge onto `claude/viewer-in-app-shell` in a scratch tree; `scripts/gate.sh --quick` where the container runs it,
each skipped step named.

### APP-TRIAL-NO-SOCKET-FIX-REVIEW (appended by APP-TRIAL-NO-SOCKET-REVIEW, 12-23)

Blind, §Reviews: B1, M1, M2 closed as the findings ask (the two surviving mutants now killed, the numbers recomputed),
the minors as they say, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### START-LOSS-REDIAL (appended by APP-TRIAL-NO-SOCKET, 12-23)

*Why:* `docs/native/evidence/viewer-without-socket.md` §Results on `claude/app-trial-no-socket`: on the Android emulator a
network change 0.6 s after the page's first dial, the first frame already painted, ended the viewer ("error: connect: the
downloader failed to start: the app's link closed (1006 …)") and nothing dialled again (1 of 9 switches). *Plan.* (1)
Reproduce in the downloader's rig (`client/contract/downloader-rig.ts`) on the WebSocket client and on WebTransport: a
session closed by the server after its open and its first frame, before the downloader reports `started`; say which
step of `downloader.js`'s `dial` command (`firstDial`, `serveWant`) or `consumer.js`'s `failed` before `started` ends it.
Options, simplest first: the downloader reports `started` once the session is open, so a later loss is an ordinary
closure that re-dials on the next ask; or the start re-dials a session lost after its open, as `firstDial` does a timeout.
(2) The fix, a test that fails without it (mutated), the contract and gate green. Desktop browser and rig only;
nothing on a phone. Checked by: §Reviews.

### START-LOSS-REDIAL-REVIEW

Blind, §Reviews.

### POLICER-BUNDLES

*The owner, 2026-12-23,* asked whether we really lose to HTTP/2 on a link with a strict rate limit. *Start from* POLICER-CAUSE and its fix: the collapse on the lab host (33 to 38 s for 467 kB) was not reproduced on the datagram relay; the leading cause, theory for the host, is that the test's limiter (`tbf` with `limit 3kb`) drops whole every bundled send (GSO) of three datagrams or more, which a limiter in a provider's network, seeing single packets on the wire, would not. *Plan.* On a CI runner, a veth pair with the host's own `tbf` settings, no host. Arms:
our server with bundled sends on and off (`--segmentation-offload`), each under `bbr` and `cubic-restart`; HTTP/2 beside them; and the same rate limited packet by packet (bundles split before the limiter, as a wire would). The prediction and its rule before any row. Decides: a flaw of our test link, or a loss a reader on a strictly limited line would meet; if the second, name the fix and append its row. Limits stated: a model of a policer, no provider's.

### POLICER-BUNDLES-REVIEW

Blind, §Reviews.

### POLICER-PROFILE-FIX (appended by POLICER-BUNDLES, 12-23 07:00)

*Plan.* *Decides:* nothing new; it acts on POLICER-BUNDLES (`docs/transport/evidence/h3-fetch.md` §Bundles behind the host's
policer on `claude/policer-bundles-doc`): the lab host's `policer-10` (`lab/host/egress-profile`, netem with no delay above a
`tbf … limit 3kb`) drops all but two datagrams of every GSO send, because `netem_dequeue` moves every due packet into its child
before dequeuing one; a policer on a wire does not, and our server's collapse there is the profile's. *Options, simplest first:*
(1) the policer as `matchall action police rate 10mbit burst 32kb conform-exceed drop` on the profile's egress path (a `clsact`
egress filter on the same ports), netem and the splitter unchanged for the other profiles; (2) keep the tbf but give netem
nothing to hold (the policer above netem, not below it). Either is checked by `lab/policer-bundles/probe.py`'s table on a
runner: under `policer-10` sends of 3, 7 and 24 datagrams arrive whole with the bucket full (WIRE's row), single sends as
before; the profile's existing test kept green and the new claim mutated. *Moved by POLICER-BUNDLES-REVIEW (B1)*: a `clsact` egress `police` runs before the device segments, so it judges a bundle whole as WIRE did; the policer must judge datagrams, checked by its hit count equal to the datagrams and a G32 send arriving in part (`docs/queue/POLICER-BUNDLES-REVIEW/findings.md`). Not on the lab host; reinstalling the helper there is
the owner's.

### POLICER-PROFILE-FIX-REVIEW

Blind, §Reviews.


### POLICER-BUNDLES-FIX (appended by POLICER-BUNDLES-REVIEW, 12-23 07:10: blocker B1; m1, m2)

*Plan.* From `docs/queue/POLICER-BUNDLES-REVIEW/findings.md`. *Decides*: whether V2 (the reader's loss behind a strict policer)
holds for a policer that judges each datagram, which WIRE did not (it judged each bundle whole: 562 police decisions for 1 202
datagrams). *Options, simplest first*: (1) WIRE's link with the server's veth segmenting before it sends
(`ip netns exec srv ethtool -K vs tx-udp-segmentation off tso off gso off` on `set WIRE`, restored on `clear`), the police
unchanged; (2) if (1) still shows fewer police hits than datagrams, an `ifb` or the police moved after a point that sees
datagrams, named. *Checked by*: the setup check extended, pre-registered in `rule.md` (a dated section, the old protocol kept)
and pushed before any new row: the police's hit count equals the datagrams sent, and a send larger than the bucket (G32,
32 × 1 242 B ≈ 39.7 kB) arrives in part (about 26) where whole-bundle policing passes none; then WIRE's five arms (Wb, Wbo, Wr,
Wro, H) and HOST's Wr and Wro as an anchor, interleaved, 8 rounds, the same rule. The section's V2, verdict and plain-words
paragraph corrected in place by what it measures (the earlier WIRE kept and named a bundle policer). m1: a `read_test.py` case
with one V1 pair collapsing, the `held`→`either` mutant killed. m2: the plain words say a reader behind BUNDLE got no picture
with `bbr`. Limits as POLICER-BUNDLES's.

### POLICER-BUNDLES-FIX-REVIEW

Blind, §Reviews: the new protocol pushed before its rows, the police's hit count read against the datagrams, the numbers
recomputed, the m1 mutant redone. Ends "ready to merge: branch, commit" or fix rows.
### FIRST-VISIT-H3-VIEWER (appended by FIRST-VISIT-H3-FAIR, 12-23 02:30)

*Plan.* *Decides:* the reader's gain in round trips from `deploy-h3-held.diff` (HTTP/3 for the page and its HTTPS record),
which FIRST-VISIT-H3-FAIR found worth taking on the downloader page (`docs/transport/evidence/first-visit-round-trips.md`
§Re-run on `claude/first-visit-h3-fair`): −1.08 round trips on `session` with the decoder WASM preloaded, −0.54 without it,
the product viewer's shape. *Options, simplest first:* (1) `run.mjs`'s `TUN=1` plane as it is, with the product viewer
(`client/viewer/index.html`, its lab hook reporting config, frame 0 and the fill) served by the release image's nginx in place
of the downloader, `today` against `h3-record`; (2) if the viewer cannot report through nginx, the viewer's milestones read
from the Navigation and Resource Timing entries and a page-side mark, named as such. *Rules out:* a claimed gain past what the
viewer shows; *checked by* a page section pushed before the first counted visit, 40/80/160 ms, 7 rounds interleaved, misses
reported. Also: the downloader's `/wt/dev-transport.json` preload has no `crossorigin`, so `fetch()` asks it again a round trip
later (FIRST-VISIT-H3-FAIR's rows); fix the lab page and its anchors in `run.mjs`, checked by one round showing a single
config request. End: the reader's gain in round trips on the viewer, the verdict on the held diff confirmed or narrowed.

### FIRST-VISIT-H3-VIEWER-REVIEW

Blind, §Reviews.

### RELEASE-GATHERED

*The owner, 2026-12-23:* reviewed work may enter `claude/release-v0`, and this commit is to be tried on the lab host. For this row alone that lifts "no row pushes to `claude/release-v0`". *Decides:* whether the release is fit for a deploy elsewhere, which this row never does. *The commit:* `19b9465fa01c7c786f19c48852593747119bfcff`, on `claude/release-next`: PR 679 with PR 699 (`47e0cb773`) merged with `d38be878b`; it differs from `47e0cb773` in two documents (`docs/lines/release.md`, one line of `docs/ingest/metadata-draft.md`).
*Plan.* (1) Go on only if FLAKY-CHECKS-FIX-REVIEW ends "ready to merge" at `47e0cb773`, the gate and deploy checks of `19b9465fa` are green (wait for them, about 25 minutes from 02:28 UTC), and `claude/release-v0` is still `d38be878b`. Otherwise stop, blocked, and say which. (2) `git push origin 19b9465fa01c7c786f19c48852593747119bfcff:refs/heads/claude/release-v0`, a fast-forward, never forced; never `main`. (3) Wait for the image run at that commit; a push refused by the registry may be re-run once.
(4) Take HOST-LOCK. As LAB-HOST-V0-CHECK did (its status file, items 1 to 4): the deploy job in `published` mode, `health.sh`, then the net-check from a GitHub runner on the product's page brought to this commit, `usb_cine` over WebTransport and over the WebSocket, four rounds interleaved, every frame exact and drawn. (5) If a check fails, tell the product's fault from the check's; for the product's, deploy `0318beb2dfc7fd956d12252a5c969c60b0860dde` again and append the fix row. Free the lock either way. (6) In the Result, for the session that deploys: the full commit; each CI run and its state;
the lab host's readings; and what changed since `d38be878b` and since `0318beb2d` in `server/`, `client/`, `deploy/`, `ingest/` and `patched/`, `patches/`, by effect on a reader first. No host name or address anywhere. Not checked here: a phone.

### RELEASE-GATHERED-REVIEW

Blind, §Reviews: both parents' product trees against the merge, the CI runs at the commit, the lab host's rows, the list of changes against the diff.

### HALF-RTT-FLAKE

FLAKY-CHECKS-FIX's Result names this row as appended; it was not in any queue file. *Plan.* `the_half_rtt_flight_fits_what_a_client_keeps_undecrypted` failed 1 of 90 whole-suite runs (`docs/queue/FLAKY-CHECKS-FIX/load/`, `tip.73.log`). First the cause, the test's or the server's, from that log and the code; then the smallest fix. If the server can send more than a client keeps, that is the defect and it is fixed there. Never a skip or a retry. Interleaved whole-suite runs before and after; the fix mutated.

### HALF-RTT-FLAKE-REVIEW

Blind, §Reviews.

### RELEASE-EMULATOR-CHECK

*Decides:* whether the gathered release has a fault on Android that desktop Chromium does not show, before anyone's phone is used. *Plan.* The product's viewer and images at `claude/release-v0`'s tip, in Chrome on the Android emulator, on CI (*12-23 12:50:* the tip is read as `19b9465fa`, the release's next commit, whether or not `claude/release-v0` has moved to it; that commit's images are not published, so build them): a cold open; a jump and a scroll in each preset; the fallback with UDP dropped from the start, then UDP back and a second visit (the remembered network must be forgotten); Wi-Fi lost for mobile and back, twice. Beside it the same at `0318beb2d`. Every frame's digest. Behaviour, never time. A fault gets its fix row the same day.

### RELEASE-EMULATOR-CHECK-REVIEW

Blind, §Reviews.

### WIFI-LOSS-WEBSOCKET-FIX

Appended by RELEASE-EMULATOR-CHECK (2026-12-23), its fault: `docs/client/evidence/release-on-an-android-emulator.md` §Results on `claude/release-emulator-check`. *Decides:* how the release keeps WebTransport across a network switch while the silent-session rule still moves Safari's stalled sessions to the WebSocket. *Plan.* On the emulator, Wi-Fi's loss silences the session and `lost(true)` in `client/transport/downloader.js` moves the page to the WebSocket for the visit (*derived*): the WebSocket's module, fetched only then, failed with the network down and left `error: frame 22: Failed to fetch dynamically imported module …; asked again` on the status line after the frame landed (1 of 6 Wi-Fi visits counted); in a setup run the WebSocket dial succeeded, that session was reset at the next switch, and the page never dialled again. First the cause of each from the rows (`raw/release-on-an-android-emulator/`) and the code: whether the stall after the reset is the same rule or a defect of its own. Then the smallest fix, options simplest first: (a) silence moves the page only when no network change came since the session opened (`navigator.connection`'s `change`, where the browser has one; where it has none, say what is left); (b) the WebSocket's module loaded with the page's first dial, not at the switch; (c) a frame's lost-ask error cleared from the status line once that frame is shown. What rules each out: Safari's stall must still move (`client/viewer/fallback-check.mjs` stays green). Each claim tested in node and mutated; then `lab/release-on-android/run.sh`'s two Wi-Fi scenarios on CI, the fix against `19b9465fa`, interleaved, three rounds, behaviour only, and the setup run's stall looked for by name. The page's rerun section and the transport design's fallback line corrected in place.

### WIFI-LOSS-WEBSOCKET-FIX-REVIEW

Blind, §Reviews.

### FIRST-VISIT-443-BUILD

*Decides:* whether the picture connection on UDP 443 of the page's own name, one round trip less on a first visit (FIRST-VISIT-ROUND-TRIPS, measured on a rig), can ship. *Plan.* Its `deploy-udp-443.diff` made a deploy setting, off by default, with the deploy's checks and `deploy/README.md`; what else listens on UDP 443 (the page's own HTTP/3, held) and how the two would share the port, from the sources; what a network that blocks UDP 443 or 4433 sees. If FIRST-VISIT-H3-VIEWER says HTTP/3 for the page earns its place, say which of the two takes the port and why. The default is the owner's.

### FIRST-VISIT-443-BUILD-REVIEW

Blind, §Reviews.

### FIRST-VISIT-443-FIX (appended by FIRST-VISIT-443-BUILD-REVIEW, 12-23 09:25)

*Plan.* On `claude/first-visit-443` (PR 727), close B1 and B2 of `docs/queue/FIRST-VISIT-443-BUILD-REVIEW/findings.md`, nothing
else. B1, simplest first: with `WT_PORT=443`, a WebSocket base `wss://$DOMAIN:4433/` that `compose.host.yml` passes to the
server as `WS_URL` (empty, as today, on 4433), so the transport file names `ws_url` (read what `/id/` means with
`EVERY_SERIES=1` first); and `deploy.sh`'s WebSocket check dials what the page would (`ws_url`, else `wt_url` as `wss:`). The
README's and `udp-443.md`'s `?client=ws` sentences corrected in place. B2: on the ufw path, `WT_PORT=4433` deletes the live
rule while `iptables -t nat -C` finds it; with 443 no copy piles up per reload, or the README says why it is harmless. Checked by:
a deploy_test and a host-setup_test case each, each failing on `b53baacb0` and on a mutant; `run.sh` rerun.

### FIRST-VISIT-443-FIX-REVIEW

Blind, §Reviews: B1 and B2 closed as the findings ask, the new tests fail on `b53baacb0`, nothing else changed; ends "ready to
merge: branch, commit" or fix rows.

### FIRST-VISIT-PORT-HINT (appended by FIRST-VISIT-443-BUILD, 12-23 09:30)

*Decides:* whether the product page can win back the transport's first-visit lookup with the transport left on UDP 4433, so
that UDP 443 stays free for the page's HTTP/3 (`docs/transport/evidence/udp-443.md` on `claude/first-visit-443`, PR 727). The
lookup is `_4433._https.<page host>` (RFC 9460 §2.3 and §9.1, *derived* there); whether Chromium asks it early for a hint is
neither sourced nor measured. *Plan.* Options, simplest first: (1) `<link rel="dns-prefetch" href="https://<host>:4433">` in the
viewer's HTML; (2) `rel="preconnect"` to the same origin; (3) nothing earns it, and the port's only case is reach. On
`run.mjs`'s TUN plane, as the viewer cell ran it (`first-visit-round-trips.md` §On the product viewer): arms `reader-today`,
`reader-hint` (1), `reader-wt-443` (the transport at 443 on the page's name), with the HTTP/2 page, so that only the dial
varies; 40/80/160 ms, 7 rounds, Williams order. Pre-register the page before the first counted visit. The prediction (theory)
is that `dial` in (1) ties `reader-wt-443`, which is −1 against `today`. The stand-in resolver's log should show when
`_4433._https` is asked in each arm. If (1) ties, append a build row that puts the hint in the viewer's HTML (the origin comes
from `WT_URL`, so nginx's entrypoint renders it). Real thing: the viewer, the release's nginx and server.

### FIRST-VISIT-PORT-HINT-REVIEW

Blind, §Reviews.

### FIRST-VISIT-PORT-HINT-BUILD (appended by FIRST-VISIT-PORT-HINT, 12-23 10:45)

*Decides:* whether the viewer ships the hint FIRST-VISIT-PORT-HINT measured (`docs/transport/evidence/first-visit-round-trips.md`
§The port's lookup, PR 733): `<link rel="dns-prefetch" href="<the transport's origin>">` after `<title>` in
`client/viewer/index.html`, which took −0.98 round trips off the dial, level with UDP 443. *Plan.* Simplest first: (1) nginx's
entrypoint (`deploy/nginx/entrypoint.sh`) renders the line from `WT_URL`'s origin, as it renders `WT_ORIGINS`, into the page it
serves at `/` (and `EXACT_WT_URL`'s when set); (2) a placeholder in `index.html` that the entrypoint and `client/viewer/page.sh`
both fill. Rule out a script-made hint (it leaves after the parser's preloads) and a hint that names no port. Checks: the
rendered page carries the line with the deploy's origin, a page with no `WT_URL` carries none or the default's; `deploy/` stub
tests as `deploy_test.sh` runs them, each mutated; the image's own Content-Security-Policy does not block it (dns-prefetch is
not a fetch; read the CSP spec and say so). No change to the transport, its port or `udp-443.md`'s setting. Real thing: the
release's nginx image's entrypoint.

### FIRST-VISIT-PORT-HINT-BUILD-REVIEW

Blind, §Reviews.

### APP-TRIAL-FLUTTER

*The owner, 2026-12-23:* the other options are to be tried too. As APP-TRIAL-REACT-NATIVE, same series, same pass conditions, same table of results, with Flutter: our Rust session and decoder by FFI, a texture the native side paints (its shaders list no unsigned samplers), the planner's logic either in Rust or in Dart, with what each costs in lines. If APP-OPTIONS' review shows a sourced constraint that eliminates it, that is the result and nothing is built.

### APP-TRIAL-FLUTTER-REVIEW

Blind, §Reviews.

### APP-TRIAL-COMPOSE

As APP-TRIAL-FLUTTER, with Compose Multiplatform: Android first, then the iOS simulator; the Rust part bound by UniFFI; the picture by the platform's own GL or Metal view. Same series, pass conditions and table.

### APP-TRIAL-COMPOSE-REVIEW

Blind, §Reviews.

### APP-TRIAL-COMPOSE-FIX (appended by APP-TRIAL-COMPOSE-REVIEW, 12-23 10:06: blocker B1; m1–m3, n1)

*Plan.* `docs/queue/APP-TRIAL-COMPOSE-REVIEW/findings.md` B1. Decided: the iOS screen's cause named from rows, on
`claude/app-trial-compose` (PR 734), in `compose-app.yml` on the macOS runner only. Simplest first: (1) the iOS rows record
`UIScreen.main.bounds`, `nativeBounds`, `scale`, `nativeScale` and the window's frame; (2) if they read 390 × 844 points on
the iPhone 16 simulator, the build made to run at the screen's size (the `Info.plist` keys Xcode writes, the deployment
target or the SDK the binary records: each tried alone, the one that works named) and the screen check repeated, 2 iOS
visits; (3) if they read 393 × 852, B1's theory is refuted: say so, and the plain UIKit `CAMetalLayer` view without Compose
on the same runtime decides between the page's two candidates. The page's C6, its paragraph, the verdict and the plain
words corrected in place (CLAUDE.md §Docs, the retraction model); Android untouched. m1–m3, n1 a clause each (m1: the
verdict checks each kept `.samples` against its digest). Checked by: the rows of the new run committed beside the others,
`verdict.mjs` and the review's `fit.py` on its screenshots; the line doc's size on a scratch merge onto `claude/release-v0`.

### APP-TRIAL-COMPOSE-FIX-REVIEW (appended by APP-TRIAL-COMPOSE-REVIEW, 12-23 10:06)

Blind, §Reviews.

### APP-TRIALS-COMPARED

*The owner, 2026-12-23 12:45:* theory is the base and probably the most important part of this phase; a trial shows only that a way is possible. *Decides:* what the team discusses: which ways into an app go on, and what each would need.
*Plan.* On `docs/app/README.md` and `evidence/ways-into-an-app.md`, one characterization a way, in one frame: how it works, in a few plain sentences; what it needs from the platform; what happens at Wi-Fi lost, Wi-Fi back and the app away and back, step by step and in round trips; what binds its speed; what it keeps of our code and what it adds; copies and threads; pros; cons;
which Android and iOS versions; what is not known and the cheapest thing that settles it. The ways: every one of §4 (a loopback, a scheme, messages, shared memory, the web view's own HTTP/3, its own WebTransport, React Native, Flutter, Compose, .NET MAUI, full Rust). **WebKit and Android each on their own**, since what is possible differs: on iOS say what WKWebView's own networking, `Network.framework`'s QUIC, quinn in the app and Multipath TCP each do at a switch, from Apple's and WebKit's own pages and source.
The trials enter as one line a way, "shown possible on", with the evidence linked; no verdict drawn from an emulator. A loopback gets no head start: say what it buys over the scheme and the message port and what it costs, against the phone's figures of `local-link-cost.md` §6. Where the drawing runs (the screen's thread or another) is theory here, for every way. An advocate for each way before the table is final. No ranking where no source or measurement decides; the owner's choices last. WEB-VIEW-OWN-TRANSPORT's cells are marked owed until it ends.

### APP-TRIALS-COMPARED-REVIEW

Blind, an advocate for each option.

### APP-TRIALS-COMPARED-FIX (appended by APP-TRIALS-COMPARED-REVIEW, 12-23 13:40)

*Plan.* From `docs/queue/APP-TRIALS-COMPARED-REVIEW/review.md` B1–B5 and m1–m8, on `claude/app-options`, the pages
`docs/app/evidence/ways-into-an-app.md` and `docs/app/README.md` (and `docs/lines/app.md`); nothing is rerun. B1: Network.framework's
QUIC `.handover` from WWDC22 10078, quoted verbatim, in §5.12, §5.1–5.4 iOS, the no-web-view iOS cells and the README, labelled
*source* with what is not known (whether it moves on a phone, untried) and its cheapest settlement; WebKit's re-dial stands. B2:
§5.5 iOS versions and not known filled. B3: the emulator's paint time out of "what binds", kept as behaviour. B4: Flutter's paint
thread a trial's choice, not the way's con, in §5.8 and the README; Compose and React Native read on the same basis. B5: the
Xamarin.iOS `__Internal` page as a source with its scope, the conditional reworded. m1–m8 as the review words them; m9–m16 if
cheap, else left for the gathering row. Checked by: each changed cell's source quoted or linked; the README in step with §5;
line docs within 12 288 bytes on the merge onto `claude/app-frameworks`.

### APP-TRIALS-COMPARED-FIX-REVIEW (appended by APP-TRIALS-COMPARED-REVIEW, 12-23 13:40)

Blind, §Reviews: B1–B5 and m1–m8 closed against their sources, nothing else changed. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### FRAMES-OVER-HTTP3-DESIGN-FIX (appended by FRAMES-OVER-HTTP3-DESIGN-REVIEW, 12-23 05:00)

*Plan.* From `docs/queue/FRAMES-OVER-HTTP3-DESIGN-REVIEW/review.md` B1, m1–m4, on `claude/frames-over-http3-design`, the page
`frames-over-http3.md` only (and `docs/lines/transport.md` for m2); the cell's rows, Results and Verdict stand and nothing is rerun.
B1: name (a) at its best, the client's `cfg.networkChange` `redial`/`recycle` (lab keys `change=redial|recycle`, off by default,
`downloader.js` l.645, `network-change.md` §6), in the options and handover tables; the smallest trial interleaves `built`,
`built&change=redial`, `built&change=recycle` and `fetch-fill` in one sitting, and its refutation reads (b) against the best (a)
arm of that sitting, not the 12-10 rows. m1 to m4 as the review words them. Checked by: the diff touches only those lines; each
number cited equals its source's; the line doc at most 12 288 bytes on the merge onto `claude/release-v0`.

### FRAMES-OVER-HTTP3-DESIGN-FIX-REVIEW (appended by FRAMES-OVER-HTTP3-DESIGN-REVIEW, 12-23)

Blind, §Reviews: B1 and m1–m4 closed, nothing else changed. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### FETCH-FILL-PHONE-TOOLS

*Decides:* nothing by itself; it makes the smallest trial ready, so that the owner can say yes or no to frames over HTTP/3 on a phone. *Plan.* From `frames-over-http3.md`: the migration cell with `fetch-fill` against `built`, its refutation as written there, *(added by FRAMES-OVER-HTTP3-DESIGN-REVIEW, 12-23, B1: with `built&change=redial` and `built&change=recycle` interleaved beside them, (b) read against the best (a) arm of the sitting, as FRAMES-OVER-HTTP3-DESIGN-FIX words the page)* as a protocol and a driver for one short sitting, on the lab's build only; its mobile data estimated; dry-run on the emulator, both ways. No product code.

### FETCH-FILL-PHONE-TOOLS-REVIEW

Blind, §Reviews.

### GATHER-READY-2

*Plan.* As GATHER-FIXES: every PR whose last review says ready to merge and which is not in `claude/release-v0`, each at its reviewed commit, on `claude/release-gather-2`: evidence, tests and lab tools, and fixes that change no default. Left out and listed with their question: anything that changes what a reader gets or a default (among them 695, 700, 702, 703). The gate on the branch; line docs within their size.
*12-23 12:50:* start from `19b9465fa` (its gate and deploy checks are green), not from the release's move. The evidence of the app trials and of the network change goes in as documents, their lab apps with them; the choices listed for the owner each in one plain line: what a reader gets, what it costs.

### GATHER-READY-2-REVIEW

Blind, §Reviews.

### WIRE-ASKS-TRIM-ONTO-GATHER (appended by GATHER-READY-2, 12-23)

*Plan.* PR 687 (`claude/wire-asks-trim` `e78d86b0d`, reviewed ready by WIRE-ASKS-TRIM-FIX-REVIEW) conflicts with the release
since its review: `server/src/transport/planner.rs`, `server.rs`, `server/README.md` (the fill's optional bounds, `EndSession`
and the goodbye tests the gathered 629 and 641 brought). On `claude/release-wire-asks-trim` from `claude/release-gather-2`'s
tip, merge `e78d86b0d` `--no-ff` and resolve so the trim holds over those fixes and they over it: each hunk's choice named in
the merge commit; nothing else changed. Checked by: the server's tests, default and `lab-levers`; the trim's and the goodbye
fixes' mutants redone; CI's gate on the pushed tip (a `claude/release-*` branch).

### PAGE-MESSAGES-TRIM-ONTO-GATHER (appended by GATHER-READY-2, 12-23)

*Plan.* PR 684 (`claude/page-messages-trim` `3138fc48a`, reviewed ready by PAGE-MESSAGES-TRIM-FIX-3-REVIEW, base `524e57ed0`)
conflicts in eight files with what the release gathered since (the consumer's `resumedAt`/`recycledAt`/`overWebSocket`,
`View.connect` dialling for a failed connect, the painter's own worker, the isolation test of 665, the web files list).
On `claude/release-page-messages-trim` from `claude/release-gather-2`'s tip, merge `3138fc48a` `--no-ff`, each conflict
resolved and named in the merge commit, so the trim holds without undoing a gathered fix; nothing else changed. Checked
by: the client's node tests and the trim's mutants redone; CI's gate on the pushed tip.

### PROBE-LOOPBACK-ONTO-GATHER (appended by GATHER-READY-2, 12-23)

*Plan.* The app-shell probe has two reviewed fixes of the same faults (the echo on `::1`, buttons under the title bar):
the release's through PR 618 (`eeb73a6e3`, `060ca50fd`, emulator runs), and PR 717 (`claude/probe-loopback-fix`
`9f616db92`, PROBE-LOOPBACK-FIX-REVIEW, a `::1` mutant and a title-bar mutant on CI). They conflict in five files under
`lab/devices/app-shell-probe/`. Options, simplest first: keep the release's and close 717 with its tests carried over if
they catch something the release's do not; take 717's over the release's; compose. Decided by which version's tests
catch both faults' mutants on the merged tree. On `claude/release-probe-loopback` from `claude/release-gather-2`'s tip;
lab only. Checked by: the chosen version's mutants on CI's emulator; CI's gate on the pushed tip.

### WIRE-ASKS-TRIM-ONTO-GATHER-REVIEW

Blind, §Reviews: every conflict's resolution read against both parents, nothing else changed; ends "ready to merge: branch, commit" or fix rows.

### PAGE-MESSAGES-TRIM-ONTO-GATHER-REVIEW

Blind, §Reviews: every conflict's resolution read against both parents, nothing else changed; ends "ready to merge: branch, commit" or fix rows.

### PROBE-LOOPBACK-ONTO-GATHER-REVIEW

Blind, §Reviews: every conflict's resolution read against both parents, nothing else changed; ends "ready to merge: branch, commit" or fix rows.

### STRIP-ON-DEMAND-COUNTS (appended by WIRE-ASKS-TRIM-ONTO-GATHER, 12-23)

*Plan.* CI's gate on `claude/release-wire-asks-trim` `d567d6a38` (run 51365013808, job gate (product)) failed once at
`client/viewer/check.mjs`'s strip check, ts client on demand: 3 of 3 frames received and exact, the strip read "1 ready to
show · 0 on this device · 0 on the way · 2 not asked for · of 3" (`docs/queue/WIRE-ASKS-TRIM-ONTO-GATHER/ci-51365013808-product.log`).
The same check passed on `claude/release-gather-2` `9b067f95b`; the merge changes no viewer or downloader code. GATE-FLAKES did not
reproduce the older `--strip` failure (0 of 120), which was the line's place, not its counts. First the cause: the check reading the
strip before its counts catch up, or the strip miscounting what the asks brought; repeat the on-demand strip arm under load on
`9b067f95b` until it fails or 120 runs pass. Then the smallest fix: the check waits on the strip's counts, or the strip's count is
fixed if it is wrong. Never a skip or a retry. The fix mutated; interleaved runs before and after.

### STRIP-ON-DEMAND-COUNTS-REVIEW

Blind, §Reviews.

### RELAY-OPENING-ASK-FILL-ONLY (appended by WIRE-ASKS-TRIM-ONTO-GATHER-REVIEW, 12-23: M1, m1)

*Plan.* From `docs/queue/WIRE-ASKS-TRIM-ONTO-GATHER-REVIEW/findings.md` M1, m1. Decided: the lab relay reads the opening ask as the
server now does, nothing else. `lab/loopback-relay/src/main.rs` `opening_ask` drops its `frame` arm (so `frame:N` gives none, as the
server ignores it), its doc line and its test say one opening ask, `fill:A-B`, with `frame:7` asserted `None`; m1:
`docs/transport/evidence/switch-designs.md` l. 79's "`?ask=frame:N`, read by the server" corrected in place, dated, to `fill:N-N`.
On `claude/relay-opening-ask-fill-only` from `claude/release-wire-asks-trim` `c359e3427`. Checked by: the relay's tests; the arm put
back as a mutant fails the test; `scripts/check_links.py` clean; draft PR into `claude/release-wire-asks-trim`.

### RELAY-OPENING-ASK-FILL-ONLY-REVIEW

Blind, §Reviews: the mutant redone, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### PHONE-SITTING-3-SHEET

*Plan.* One page the owner can run from: short sittings in order of importance, from SWITCH-BEST-DESIGNS, PHONE-OWED-CELLS, FETCH-FILL-PHONE-TOOLS, the repaired probe and sitting C (the controllers), each with the decision it serves, its minutes, its mobile data (25 GB in all, what sitting 1 used subtracted), its build and its steps. First: the release's own check, a visit over mobile data on the gathered release. The product's viewer wherever the question is the product's. Nothing runs.

### PHONE-SITTING-3-SHEET-REVIEW

Blind, §Reviews.

### PHONE-SITTING-3-SHEET-FIX (appended by PHONE-SITTING-3-SHEET-REVIEW, 12-23 13:40: blockers B1, B2; major M1)

*Plan.* On the ledger, from `docs/queue/PHONE-SITTING-3-SHEET-REVIEW/findings.md`; the page corrected in place, a dated note per change. B1: the 1.6–2.7 s is the lab page's (`network-change.md` l. 144), not a reader's; say what the product's viewer showed at the switch on 12-22 (`PHONE-SITTING-1-READ/read.md` l. 27–30, its scope), what H's gain is for (*theory*), and re-weigh H against D in the order with that reason, or say why it stays; the owner's paragraph to match. B2: D's step 3 says how the phone is on battery while §23.2 runs, as the source allows, the protocol unchanged. M1: append a build row for the reader of `phone.py`'s rows (each wait from the frame's first ask, *SD* §7 change 1; `f/F` at the loss where the rows can give it, change 3) and its review, before N is read; N's *Owed* line names that row. The minors m1–m4 only if they cost a line each. Nothing runs. Checked by: each finding's quote found at its pin; every changed sum recomputed.

### PHONE-SITTING-3-SHEET-FIX-REVIEW (appended by PHONE-SITTING-3-SHEET-REVIEW, 12-23)

Blind, §Reviews: B1, B2 and M1 closed as the findings ask, the appended rows' briefs read, nothing else changed.

### PHONE-ROWS-READER (appended by PHONE-SITTING-3-SHEET-FIX, 2026-12-23: PHONE-SITTING-3-SHEET-REVIEW's M1)

*Plan.* Sitting N (`docs/queue/PHONE-SITTING-3-SHEET/page.md` §N) is read only through this row. Decided: *SD* §7's change 1
(every wait from the frame's first ask, or from the switch when the first ask came later) is the rule, coded in
`lab/switch-client/emulated_rows.py` on `claude/switch-wait-first-ask` (PR 714); `phone.py` there writes `rounds.jsonl`
and `rows/<cycle>-<ask>-<setting>-<arm>.tsv`, with its switches in `rounds.jsonl`, which that reader does not take. Options,
simplest first: (a) `emulated_rows.py` takes a `phone.py` output directory too, its switch times from `rounds.jsonl`, the
wait code shared, not copied; (b) a small `phone_rows.py` that maps each round's file and switch onto `one()`'s inputs;
(c) `phone.py` writes `switch.tsv` beside each round. (a) or (b) by which needs fewer lines; (c) only if neither reads the
switch time as the run took it. Change 3, `f/F` at the loss per `fill-1` round: given where the client's rows hold it (a
`broken` row: the reconnect arms) and written as absent where they do not (a moved session), never estimated. Checked by:
a test on a `phone.py` directory from the emulator's own rows (or one built by `phone_test.py`'s fixtures) giving the
waits by hand-computed change 1; each new test mutated; `emulated_rows_test.py` unchanged and green; the gate on the
branch; `lab/switch-client/README.md` names the reader. Nothing on a phone or the lab host.

### PHONE-ROWS-READER-REVIEW (appended by PHONE-SITTING-3-SHEET-FIX, 2026-12-23)

Blind, §Reviews: the waits recomputed by hand on one round of each arm; the mutations rerun; ends "ready to merge:
branch, commit" into `claude/switch-wait-first-ask`, or its blockers' fix row and review.

### PHONE-ROWS-READER-FIX (appended by PHONE-ROWS-READER-REVIEW, 2026-12-23: its B1, M1)

*Plan.* From `docs/queue/PHONE-ROWS-READER-REVIEW/findings.md`, on `claude/phone-rows-reader` (PR 745). Decided: B1, the
reader groups as `native-migration.md` §5.3 does ("each rule below groups rounds by that presence, not by the setting"):
each line carries the cycle's `cellular_present` as `cellular`; both stderr tables key on ask and presence, the setting kept
as a column. Simplest first: the key changed where `condition` is built; no new file. M1: the test's fill cycles written as
the client writes a fill (one `fill` row, no `ask` rows), two frames in flight at the switch landing at different times, so
the frame is the last in flight. m1 to m3 if they fit in the same lines: a second block, a tie, a `broken` row of another
frame; the PR body's CI sentence; a count of waits beside each median. Checked by: a new check where one cycle's presence
differs from its setting; the review's five live mutants (its `mutate.py`) now fail; the writer's seven still fail;
`emulated_rows_test.py` unchanged and green; the hand values in the findings unchanged on the 240 emulated runs. Nothing on
a phone or the lab host.

### PHONE-ROWS-READER-FIX-REVIEW (appended by PHONE-ROWS-READER-REVIEW, 2026-12-23)

Blind, §Reviews: B1 and M1 closed, the mutants rerun, nothing else changed; ends "ready to merge: branch, commit" into
`claude/switch-wait-first-ask`, or its blockers' fix row and review.

### PHONE-ROWS-READER-FIX-2 (appended by PHONE-ROWS-READER-FIX-REVIEW, 2026-12-23: its B1)

*Plan.* From `docs/queue/PHONE-ROWS-READER-FIX-REVIEW/findings.md`, on `claude/phone-rows-reader` (PR 745). Decided: B1, as
`native-migration.md` §5.3 says ("A fill round counts only when its rows show at least one frame with its first byte before
the switch and its last after; one that does not is reported and run again once"): a fill line whose cycle logged
`straddles` false carries a note and no wait, and stays out of both stderr tables, which count it apart. Simplest first:
read the cycle's `straddles` in `lines()`; no new file, `emulated_rows.py` unchanged. The minors m1 to m5 if each costs a
fixture line; m3 by making the reader's in-flight test and `phone.py`'s `straddled()` agree on "before". Checked by: the
review's `demo/` giving the note and no count; a new test of a non-straddling attempt 2, mutated; the fix's and the
review's `mutate.py` (`mutate-mine.py`) rerun; `emulated_rows_test.py` unchanged and green; the 320 emulated runs still
equal `runs.tsv`. Nothing on a phone or the lab host.

### PHONE-ROWS-READER-FIX-2-REVIEW (appended by PHONE-ROWS-READER-FIX-REVIEW, 2026-12-23)

Blind, §Reviews: B1 closed, the mutants rerun, nothing else changed; ends "ready to merge: branch, commit" into
`claude/switch-wait-first-ask`, or its blockers' fix row and review.

### ON-DEMAND-FROM-KEPT-FIX (appended by ON-DEMAND-FROM-KEPT-REVIEW, 12-23 04:40)

*Plan.* From `docs/queue/ON-DEMAND-FROM-KEPT-REVIEW/review.md` B1, m1 to m3, n1; on `claude/on-demand-from-kept` (PR 702).
*Decides:* whether (c) earns code beside the existing *nearby* preset, and in which form. (1) First, the page corrected in place
with a dated *Corrected 2026-12-23* note (CLAUDE.md §Docs): §3's *Outside the bar*, the plain-words paragraph and `design.md`'s
*Open* line say that on a 64-frame series inside the 128-frame window the submitted (c) is *nearby*; m1 (a)'s loss scoped to
software GL's paint and a bar it cannot clear; m2 (b) a memory option, with the tests a build rewrites; m3 the rest cell; n1.
Push. (2) Then a new pre-registered section (§4), pushed before its first counted run: arms `today`, `aa`, `nearby` (the release
under `?preset=nearby`), `c` (as submitted), `c8` (`docs/queue/ON-DEMAND-FROM-KEPT-REVIEW/advocates/c-best.patch`, 8 kept frames
around the reader); fixtures g1024 at 64 frames and at 192 (past the window, made by the same generator); speeds 20, 30/s
(40/s past this host's paint path, reported only); measures as §2 plus time to frame 0 and `held` at its peak; a bar with
headroom (on the cell where today is lowest at or under 30/s). Simplest first: if `c8` is within twice the A/A spread of `c`
on `downShown`, the smaller form wins; if `c` ties `nearby` on both fixtures, (c) adds nothing *nearby* lacks but the
preset's name. Same host rules: interleaved, seeded, A/A first, times only between arms on one machine. (3) Line doc
`docs/lines/client.md` updated. Checked by: the rows recomputed by `docs/queue/ON-DEMAND-FROM-KEPT-REVIEW/recompute/recompute.py`.

### ON-DEMAND-FROM-KEPT-FIX-REVIEW

Blind, §Reviews: each corrected sentence against the rows and the advocates' notes; §4 pushed before its first counted row;
the rows recomputed; `c8` the advocate's patch unchanged.

### DISK-FILLS-FIRST-FIX-2 (appended by DISK-FILLS-FIRST-FIX-REVIEW, 12-23 07:20)

*Plan.* From `docs/queue/DISK-FILLS-FIRST-FIX-REVIEW/findings.md` B1 and m1. Decided: the quoted fill cost of a smaller
send window, nothing else. On `claude/disk-fills-first`, `what-binds-first.md` §3 *Measured beside it* corrected in place
with a dated note: the source's own line quoted (`link-conditions.md` §ASKAHEAD, "+0.7–1.4 % at 18 Mbit/s … and +5–11 %
at 103 Mbit/s", "a fill 30–210 ms longer"), 103 Mbit/s's RSS beside 18's, the run's limits (one host, 174 of 320 runs
`VOID`); m1's clause in §What the runs add. This row's Result gives the corrected figure, which
supersedes the M1 line of `docs/queue/DISK-FILLS-FIRST-FIX.md`'s Result. Nothing rerun, no code. Checked by: each quoted figure found at its line in the source.

### DISK-FILLS-FIRST-FIX-2-REVIEW (appended by DISK-FILLS-FIRST-FIX-REVIEW, 12-23)

Blind, §Reviews: B1 and m1 closed as the findings ask, the quotes found verbatim, nothing else changed; ends "ready to
merge: branch, commit" or fix rows.

### REDIAL-CROSSING-DIAL (appended by REDIAL-AFTER-DROP-FIX, 12-23)

*Plan.* `redial-after-a-drop.md` §4 (PR 725): with re-dials starting `redialMs` apart, Chrome paints R+1.04–1.14 s after
a 3 s loss, but a dial in flight at the restore sends nothing after its last resend (+2.4 s) until Chrome ends it at
about 4.1 s, so the wait is *derived* to run 0 to about 4.2 s by where the loss ends in a dial's cycle. Decided first:
is that range what a reader sees? Read on the same rig (fix page, Chrome, net-log kept), loss lengths 1.0 to 5.0 s in
0.5 s steps, one seeded order, two rounds each: the owed frame's paint from R against the crossing dial's age at R.
Outcomes: (a) all within 1.5 s: nothing to do, the page says why the theory was wrong; (b) past it where predicted:
the options, simplest first — (1) nothing, the reader's wait is Chrome's timer, said in the design; (2) one more dial
when the pending one has been silent past `redialMs`, at most two in flight (rules it out: the browser's handshake
throttle, `ARCHITECTURE.md` §Re-dial and re-issue, or two handshakes at the server's admission); (3) on a device, the
network-change event the lab's `networkChange` options act on (rules it out: no event on a loopback alias; a phone row's).
Its fix row and review appended if (2) is chosen. The re-ask of left frames (0.01–0.02 s here) is read in the same rows.

### SAFARI-BITMAP-HANDOFF (appended by SAFARI-PAINT-HOLD-FIX, 12-23 10:30; released 12-24)

*Released 2026-12-24 by the coordinating session, as a draft to be judged:* no Apple device is at hand, and SAFARI-DRAWS-RELEASE saw the release hold its paint 13 to 17 s at 31 of
72 reader points on the runners. Start at `claude/release-v0`'s tip and merge `claude/safari-paint-hold` in for its rig if the release lacks it. **Two forms compared first, on one
page, simplest first:** the hand-off for every browser (one path), and for Safari only (two paths, a reason needed). Read against the product's viewer on SAFARI-DRAWS-RELEASE's own
rig as well as the stand-in: every reader point it lists, before and after, interleaved; Chrome's cost a frame at the window's largest frame and in a cine. The Result says whether the
context restore built for the hold can go. Not merged: the owner chooses. The hold's text below is history.

*Plan.* `docs/client/evidence/where-safari-holds-the-asks.md` §10–§11 (on `claude/safari-paint-hold`, PR 731). Held until
the owner's steps on a real Mac or iPhone (`?preset=on-demand`, the right arrow a few times): every step painted there
closes the row with nothing built (the restore, built, bounds the runners' wait). A freeze there: the design first
(structural, CLAUDE.md), then the build: the view worker paints into an `OffscreenCanvas` of its own and posts each
frame's `ImageBitmap` to the page, which shows it on a `bitmaprenderer` canvas (`client/view/view.js`,
`view-worker.js`). Checked on `safari-paint-hold.yml`'s rig: Safari's `500ms` arm 7 of 7 on both images with the view
worker's beats silent under 2 s; Chrome's step-to-screen time no slower than the transferred canvas's by more than
0.1 s at the median, interleaved; the new test mutated.

### SAFARI-BITMAP-HANDOFF-REVIEW (appended by SAFARI-PAINT-HOLD-FIX, 12-23 10:30)

Blind, §Reviews.

### SAFARI-BITMAP-HANDOFF-FIX (appended by SAFARI-BITMAP-HANDOFF-REVIEW, 12-24 05:55: M1, m1–m3)

*Plan.* From `docs/queue/SAFARI-BITMAP-HANDOFF-REVIEW/findings.md`, on `claude/safari-bitmap-handoff` (pulled first), PR 796
updated, no new run on the runners. Decided: none; a test gap closed. Simplest first: (1) **M1:** `check.mjs`'s cell check
runs on both of `PATHS`, each cell read from what the canvas shows (`createImageBitmap` of it, as the probes do), not the
drawing buffer; if the cell check cannot read the shown canvas without a second readback path in `paint-worker.js`, say
why and instead add one size change to the `tables` probe (a paint at 4 × 4, then at another size, read shown). Either
way the mutant "the transferred canvas not resized" (`paint`'s loop `[canvas, screen]` → `[canvas]`, the review's
`resize.mjs`) is added and caught on the hand-off path, and the gate's paint step stays within a few seconds (say its
time before and after). (2) §8–§9 and `design.md`'s line say "exact" as what was read (the drawing buffer in Safari),
in place. (3) m1–m3 as worded: the round-level test in §7–§8 labelled *derived*; m2's field in the draws rows only if it
needs no new run, else said as owed; the two comments. Checked by: the check and mutants rerun, every mutant caught,
nothing outside the findings changed, comment budget, line docs within size.

### SAFARI-BITMAP-HANDOFF-FIX-REVIEW (appended by SAFARI-BITMAP-HANDOFF-REVIEW, 12-24 05:55)

Blind, §Reviews: M1 and m1–m3 closed, the new mutant redone, nothing else changed. Not merged: the owner chooses form A or B.

### SAFARI-PAINT-HOLD-FIX-2 (appended by SAFARI-PAINT-HOLD-FIX-REVIEW, 12-23 09:30: blocker B1; M1, M2, m1–m3)

*Plan.* `docs/queue/SAFARI-PAINT-HOLD-FIX-REVIEW/findings.md` holds each finding with its rows and the fix it asks; on
`claude/safari-paint-hold` (pulled first), PR 731 updated. Decided first, B1: does a restored context hold again once it
paints more than once? Simplest first: (1) a new `held_asks.py` arm, `after-restore`, the product's Safari page: one step,
then, once the loss is posted and a paint follows it, seven steps 500 ms apart, watched 30 s; interleaved with `500ms`,
two rounds each, seed 1224, both runner images, beat.js loaded, a §13 pushed before the run with its predictions (holds:
7 of 7 painted, the view worker's longest silence after the restore under 2 s; refuted: a second silence of ~15 s);
(2) if the rig cannot see the restore, scope §9, `design.md` and §12 to "one paint on the restored context, watched
~15 s" and say why it was not run. Either way §9, §11's decision rule, §12 and `design.md`'s line follow the result. Then
M1 (a `view-worker.test.mjs` case: a stub painter's restore callback repaints the current frame, uploaded anew;
mutated), M2 (the hold ends ~15 s after a paint and the loss follows 0–0.6 s later; "at the hand-off" labelled derived),
m1 (§9's counts and denominators from the rows), m2 (an odd-width frame in check.html's restore probe; the alignment
mutant added), m3 (the redundant reset removed or named). m4 stays the owner's. Checked by: the new run's rows committed
and recomputed by its summary; `check.mjs mutants` and the view worker's test pass and catch their mutants; the line doc
within its size; Chrome's arm unchanged by construction (no product change outside the restore path).

### SAFARI-PAINT-HOLD-FIX-2-REVIEW (appended by SAFARI-PAINT-HOLD-FIX-REVIEW, 12-23 09:30)

Blind, §Reviews: a session that wrote none of SAFARI-PAINT-HOLD-FIX, its review or FIX-2. B1 to m3 closed as the findings
ask, the run's page pushed before it, nothing else changed.

### FETCH-FILL-PHONE-TOOLS-FIX (appended by FETCH-FILL-PHONE-TOOLS-REVIEW, 12-23 12:20: blockers B1, B2; m1, m2, n1)

*Plan.* On `claude/fetch-fill-phone-tools`, from `docs/queue/FETCH-FILL-PHONE-TOOLS-REVIEW/findings.md`. B1: after the reach check, `fetch_fill_phone.sh` reads the holders of cellular and stops before any round naming them; a try that starts with cellular up prints its holder to the console; the page says what the sitting does then and adds the waits to its minutes. B2: a test of `trial` end to end on small files (wait added, a void drop), the noise rule's edge, both counts at exactly half (the page says what a 4-4 split reads, m2), `--order`; each of the review's surviving mutants seen to fail. m1: restore the flags file and debug app as found, or word the page so. n1: the per-try data bound. Then one emulator dry run with the holder disabled first, its rows and one paragraph; behaviour only. No product code. Checked by: the mutants killed, the clean dry run read by `trial`, the gate.

### FETCH-FILL-PHONE-TOOLS-FIX-REVIEW (appended by FETCH-FILL-PHONE-TOOLS-REVIEW, 12-23)

Blind, §Reviews: B1 and B2 closed, the mutants redone, nothing else changed.

### WEB-VIEW-OWN-TRANSPORT (the coordinator, 2026-12-23 12:50)

*Decides:* whether the shipped viewer runs in a phone's web view with nothing added: no link, no native part, the page dialling the server itself (`ways-into-an-app.md` §4.1 f). It is the way with the least new code and the one no trial ran. *Plan.* Theory first, on the page before any run: does each web view expose `WebTransport` (Android's WebView; WKWebView on iOS 26 and 27), from the engines' source and release notes; on which origin the page may dial;
what the page then does at a switch. Then the viewer as `19b9465fa` has it (it no longer asks for isolation, PR 665), in the shells of `lab/viewer-shell`, the same visits and passes as `viewer-without-socket.md`; on Android the emulated switch too, 3 rounds. The WebSocket fallback is a second arm. If `WebTransport` is absent, that is the result, with the engine's own words. Behaviour, never time. Fixtures and limits as that page's.

*The owner, 12-23 13:45:* the page's own WebTransport cannot move, so this way adds nothing to the goal. The row ends with what its setup runs showed; no counted run, no review.

### WEB-VIEW-OWN-TRANSPORT-REVIEW

Blind, §Reviews.

### SAFARI-HOLD-SOURCE (the coordinator, 2026-12-23 12:50)

*Decides:* whether readers on real Apple devices are likely hit by the 15 s hold of PR 731; no Apple device is available, so theory has to carry it. *Plan.* A reading of WebKit's source at a tag that carries Safari 27.2, or the nearest, said. (1) The path of a WebGL `OffscreenCanvas` transferred from the page, in a worker nested as ours is: from the task's end to the compositor, call by call; where the worker waits, on whom, and which constant gives about 15 s; why the context is then lost.
(2) What frees that wait on a real GPU and what of it is absent in a virtual machine with no Apple GPU; which conditions would hold a real device too. (3) WebKit's own bugs and layout tests on it, and how other public viewers put a worker's WebGL on screen in Safari. (4) Whether any fault is ours: the order of our calls, the canvas's size set again, a frame drawn with no `requestAnimationFrame`. A cheap change that follows from the source is one more arm in the existing stand-in (`lab/redial-after-drop/handoff.html`), pre-registered, on the macOS runners, beside today's and the bitmap hand-off.
Each claim quoted from its file and line; what the source does not decide is said. The last paragraph recommends: build the bitmap hand-off now, or wait for a device.

### SAFARI-HOLD-SOURCE-REVIEW

Blind, §Reviews.

### SAFARI-HOLD-SOURCE-FIX (appended by SAFARI-HOLD-SOURCE-REVIEW, 2026-12-23: blocker B1; M1; m1–m9)

*Decides:* which hand-off §16 recommends: §11's (frames through the page's thread to a page-side `bitmaprenderer`) or the
worker's own (`transferToImageBitmap` onto a `bitmaprenderer` context of the transferred canvas, in the same worker), or
neither. *Plan.* From `docs/queue/SAFARI-HOLD-SOURCE-REVIEW/findings.md`, on `claude/safari-hold-source` (pulled first).
(1) **B1:** pre-register in `where-safari-holds-the-asks.md` a §17 (pushed before the run): one arm `worker-bitmap` in the
stand-in (`handoff-worker.js`, the transferred canvas's context `bitmaprenderer`, the WebGL canvas the worker's own),
Chrome's twin, beside `transferred` and `bitmap`; the source's prediction (`ImageBitmapRenderingContext.cpp:110–120` at
`d953bbedb`: no flush) and what refutes it; run on both macOS images by `safari-hold-source.yml`, interleaved, `--stacks`.
Held: §16 keeps §11's hand-off. Not held: §16 recommends the worker's, which leaves `view.js` as it is; either way the
held SAFARI-BITMAP-HANDOFF's brief is named in the result for the coordinator to restate. (2) **M1:** how two or more
public viewers put a worker's WebGL on screen in Safari, from their own code or docs, quoted; none found is said.
(3) m1–m9 as worded, then the line doc within its size on the merged tree. Checked by: the new arm's rows recomputed, the
pre-registration commit before the run, nothing outside the findings changed. A session that wrote neither the page
(HNZNEYdc) nor its review (wpQPegLC).

### SAFARI-HOLD-SOURCE-FIX-REVIEW (appended by SAFARI-HOLD-SOURCE-REVIEW, 2026-12-23)

Blind, §Reviews: B1's arm pre-registered before its run and recomputed from its rows, M1's sources quoted, each minor
closed as worded, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### DEPLOY-FROM-ZERO (the owner, 2026-12-23 12:45)

*The owner:* make the deployment better: fewer pieces, simpler, faster and more efficient. A reading; nothing is built or changed. *Decides:* which simplifications are proposed. *Plan.* (1) The need, before any option: what a deployment must do for a reader and for whoever runs the host, each item traced to who asked for it. (2) Today, counted: every process, container, image, port, file, script, timer, secret and manual step from an empty host to a running page, and of a second deploy; its lines, tests aside; what each piece is for and what breaks without it;
the time and bytes of a deploy where a CI run or a status file has them, else *not measured*. (3) Options from zero, not from today's shape: at least the Rust server alone serving page, series and transport from one binary (TCP 443 and UDP 443, certificate included); one container; the binary under systemd with no container; today's two containers with fewer pieces; what comparable QUIC or media servers ship, from their own pages. For each: how it works, pieces left, what it loses (rollback, isolation, HTTP features nginx gives), what it does to a first visit, updates, certificate renewal, one host against several, pros, cons. Read `docs/transport/evidence/first-visit-*`, `udp-443.md` and PR 727 first.
(4) Pieces to remove today whatever the option, each with its proof of non-use (the `exact` server's profile, the deploy agent, the isolation headers, the lab's parts in the images are to be asked, not assumed). (5) `deploy/README.md` is 80 kB: what an operator needs of it. An option set aside says its goal, its reason and what brings it back. No host name or address anywhere.

### DEPLOY-FROM-ZERO-REVIEW

Blind, §Reviews; an advocate for today's deployment and one for each option.

### DEPLOY-FROM-ZERO-FIX (appended by DEPLOY-FROM-ZERO-REVIEW, 2026-12-23: blockers B1, B2; M1-M3; m1-m7)

*Plan.* Decides: whether PR 740 can put a sound choice to the owner. From `docs/queue/DEPLOY-FROM-ZERO-REVIEW/findings.md`,
documents only, on `claude/deploy-from-zero` (pulled first), nothing built or run. In order:
* **B1:** A's question answered with the findings' citations of `wtransport` 0.7.2, re-read by this row at those lines. The three
  routes for the page's HTTP/3 (a second patch to the crate, replacing it with `h3` and `h3-webtransport`, the page on TCP only),
  each with its cost and the first-visit gains it keeps. The recommendation restated: the reading is done, and the patch's spike is what remains.
* **B2:** B with today's nginx as its own variant: pieces left, a row in the side-by-side table, weighed against D in the
  recommendation. B's glibc and H13 statements corrected, and the musl build labelled as the advocate's report, not rerun.
* **M1-M3:** D's lines and its added steps (UDP 443 rule, HTTPS record, no HTTP/3 check); C's set-aside reason; A's HTTP
  work and the reload credited to every option.
* **m1-m7** as worded, then `docs/lines/release.md`'s entry.
Checked by: every changed number labelled, `scripts/check_links.py` clean, the line doc within its size on the merged tree,
nothing outside the findings changed. A session that wrote neither the page (udmPAyYq) nor its review (2PN5hqDw).

### DEPLOY-FROM-ZERO-FIX-REVIEW (appended by DEPLOY-FROM-ZERO-REVIEW, 2026-12-23)

Blind, §Reviews: each finding closed as worded, the `wtransport` lines re-read, nothing else changed. Ends "ready to merge:
branch, commit" or fix rows.

### NEW-GOAL-RULE-TEST (the owner, 2026-12-23 12:45: "another check before approving")

*Decides:* whether the rule of `docs/queue/RULED-OUT-RECHECK/page.md` §4, with "a new goal starts its own subproject from zero", goes into `CLAUDE.md`, and in which words. *Plan.* By a session that wrote none of it. (1) Take the 40 entries that no longer hold, and three later cases: the loopback link recommended before the scheme and the message port were tried (`local-link-cost.md`, `docs/native/design.md` Open 4); the start-up guard put to the owner as open after PR 665 had removed the need; .NET MAUI left off APP-OPTIONS. For each: would the rule as written have prevented it, caught it later, or missed it, and which words decide.
(2) What the rule misses becomes a better wording, or is said to need no rule. (3) An advocate against it: what it costs a study in lines and time, and where it would reopen what is rightly closed. (4) At most four lines for `CLAUDE.md`, in its style, tested again on the same cases. It checks others' work, so it has no review row.

### APPLE-VERSIONS-FLOOR (the owner, 2026-12-23 12:45)

*Decided by the owner:* on Apple devices the product assumes the two latest major versions (now iOS and iPadOS 26 and 27). *Plan.* Documents only: the rule once, in the document that owns browser support, with what it settles (no cache path is built for iOS 18.6, whose lack of `createWritable` is moot) and what it does not (WebTransport came to Safari in 26.4: what a reader on 26.0 to 26.3 gets, read from the client's fallback). macOS's Safari: say what the same rule would mean, for the owner. Correct in place what still speaks of iOS below 26 as a target.

### APPLE-VERSIONS-FLOOR-REVIEW

Blind, §Reviews.


### APPLE-VERSIONS-FLOOR-FIX (appended by APPLE-VERSIONS-FLOOR, 2026-12-23)

*Decides:* whether a reader on Safari 26.0 to 26.3, inside the owner's Apple floor and without `WebTransport`, gets the series instead of `error: connect: …`. *Found:* `docs/CLIENTS.md` §Apple versions the product assumes on `claude/apple-versions-floor` (read from the code, not run): the default `ts` client's `new WebTransport` throws, `firstDial` passes it on, and no client is chosen by what the browser has, while the deployment serves the WebSocket (`--websocket`, `ws_url`). *Plan, simplest first.* (1) `client/viewer/head.js`: when neither `?client=` nor the transport file names a client and `typeof WebTransport` is `"undefined"`, load `ws`; a named client stays as named. (2) Ruled out: racing both (`race-session.ts`, opt-in, dials twice where one cannot dial); a server-side choice (the server does not know the browser). (3) Checked on the product's viewer in Chromium with `WebTransport` deleted before the page's scripts: the series to its end, exact, over the WebSocket; the same page with it present still dials WebTransport; the new test mutated. The real Safari 26.0 to 26.3 is not run here: the result says so. Corrects `CLIENTS.md` §Choosing the client and §Apple versions in place, and the client design's Decided row.

*Corrected by APPLE-VERSIONS-FLOOR-REVIEW (2026-12-23 14:00), before this row is taken:* step (1)'s condition never holds on the deployment. `deploy/server-start.sh` writes `"client": "$CLIENT"` into the transport file with `CLIENT` defaulting to `ts`, so a plain link's transport file always names `ts` and `head.js` would keep it. Simplest form instead: in `head.js`, when `?client=` is absent and `typeof WebTransport` is `"undefined"`, a `ts` from the transport file or the default becomes `ws` (`wasm` too, if its dial needs `WebTransport`: read it); a `?client=` stays as named. Check (3) runs with a transport file that names `ts`, as the deployment's does, and once with a dialling link (`?port=`, no transport file read). Everything else in the plan stands.

### APPLE-VERSIONS-FLOOR-FIX-REVIEW (appended by APPLE-VERSIONS-FLOOR, 2026-12-23)

Blind, §Reviews. Ends "ready to merge: branch, commit" or fix rows.

### DEPLOY-TWO-PROGRAMS (the owner, 2026-12-23 13:45)

*Decided by the owner:* the static files and the transport stay two programs, nginx for the first: each has its own request pattern (static files once a visit, frames throughout), nginx is one part less for us to look after, and the static side can later sit in front (a balancer or another host) with several transport servers behind. So one binary for both (options A and C of PR 740) is set aside; it comes back if the separation costs a reader something nginx cannot give.
*Plan.* Documents only, on PR 740. (1) Record it, and compare only what keeps two programs: today's containers trimmed (D), and the two programs as plain services. (2) **A host holds only what it runs:** the exact list of files (today `deploy.sh` needs a clone of the whole repository, its documents included), how they arrive, how a version is known, how one goes back. (3) The topology with the static side in front and N transport servers: what the page must be told, what a server must not assume, what already allows it (`WT_URL`, the transport file).
(4) A host that already has nginx and a certificate of its own: the server's image alone, on x86-64 or ARM64, with its cores chosen by the operator (a quota against a pin, and what each does), the certificate's files given by path, every step by hand and short. No host's name, address or product anywhere.

### DEPLOY-TWO-PROGRAMS-REVIEW

Blind, §Reviews.

### DEPLOY-TWO-PROGRAMS-FIX (appended by DEPLOY-TWO-PROGRAMS-REVIEW, 2026-12-23)

*Plan.* Documents only, on PR 740 (`claude/deploy-from-zero`). From `docs/queue/DEPLOY-TWO-PROGRAMS-REVIEW/findings.md`.
(1) B1: `server-alone.md` step 8 sets `server_name <name>;` after the render (one `sed`), and says `<name>` must not
already be a `server_name` of the host's own sites. (2) M1: step 8 names nginx 1.25.1 as the floor of `http2 on;` and
gives `listen 443 ssl http2;` for an older nginx, quoting nginx.org. (3) m1 to m6 as worded there, wording only. Ruled
out: changing `deploy/nginx/` itself (the container has one server; nothing there is wrong). Checked by: the rendered
file read with `nginx -t` in the pinned web image if the container can run it, else said so; the scratch merge's
line-doc size and links steps.

### DEPLOY-TWO-PROGRAMS-FIX-REVIEW (appended by DEPLOY-TWO-PROGRAMS-REVIEW, 2026-12-23)

Blind, §Reviews: B1, M1 and m1 to m6 closed as the findings ask, nothing else changed. Ends "ready to merge: branch,
commit" or fix rows.

### ONE-CONNECTION-TRIAL (owed by ONE-DOWNLOADER once the pause's verdict was in; the owner, 2026-12-23 13:45: no exact downloader is worth more than a pause)

*Decides:* whether the exact downloader can go: one connection carrying the view and the exact frames, the exact one first in line. *Plan.* (1) Theory first, on the page before any run: what goes away (a worker, a session, a decoder, an admission place, code by line count) and what changes in the wire, the server and the client; what happens over the WebSocket, one ordered stream; the bytes sent twice at a press, by design none. An advocate for it and one for two connections.
(2) The trial `docs/client/evidence/one-downloader.md` names (PR 672, *The smallest trial*): the lab's one-connection arm ported onto the pause's tree, against the release and against the pause that also stops its streams (`pause: stop`), under BBR on every leg, on LOSS, DEEP18, LTE and CLEAN, interleaved, its predictions and refutations as written there. Read also the bytes sent, sent twice, and the server's CPU. A stand-in: its number is the mechanism's, never a reader's wait.

### ONE-CONNECTION-TRIAL-REVIEW

Blind, §Reviews.

### ONE-CONNECTION-TRIAL-FIX

*Plan.* Decides: whether PR 747 can carry its verdict (two downloaders stay) with claims inside its scope and figures that
recompute. From `docs/queue/ONE-CONNECTION-TRIAL-REVIEW/findings.md`, on `claude/one-connection-trial`, corrected in place as
`docs/adr/disk-access.md` §2 does:
* **B1**: the verdict rests on the press term (measured tie against PR on LOSS and DEEP18; derived, still a tie with the hop's
  first-picture cost subtracted, the arithmetic shown); J1 the briefed design's further cost; the first picture the stand-in's
  hop; why the variant ranking the shown slice's ask above the exact frame owes no trial (it cannot change the press term). The
  plain words likewise. No rerun.
* **B2**: J1 LTE against PR as the summaries give it; the derived-versus-measured J1 sentence; the owner's "0.4 to 1.3 s".
* **m1 to m3** as the findings word them; nothing else.
Checked by: every changed figure against the committed summaries; the diff touches only those lines; the line doc's size on the
merged tree.

### ONE-CONNECTION-TRIAL-FIX-REVIEW

Blind, §Reviews: B1, B2 and m1 to m3 closed, every changed figure recomputed from the rows, nothing else changed; ends "ready to
merge: branch, commit" or fix rows.

### RELEASE-LAB-HOST

*Urgent: the owner reads the verdict at 17:00 UTC and deploys this commit elsewhere themself by 17:15.* *Decides:* whether `f893d77432e439190d79b935c7c9e20d022d752a` (`claude/release-v0`'s tip: PR 741, and PR 748, which makes its images build) is fit for that deploy, which this row never does.
*Plan.* (1) Wait for the image run at that commit, started 16:25 UTC, about 7 minutes; a push the registry refuses is re-run once; do not wait for the gate, but give its state. (2) HOST-LOCK, the deploy job in `published` mode, `health.sh`, then the net-check from a GitHub runner on this commit's page: `usb_cine` over WebTransport and over the WebSocket, two rounds interleaved, every frame exact and drawn. (3) **Push the verdict first, in one line at the top of the Result: "fit" or "not fit", with the full commit.** Then two more rounds and the readings. (4) A fault of the product's puts `0318beb2dfc7fd956d12252a5c969c60b0860dde` back and gets its fix row; the lock freed either way. (5) For the session that deploys: what a reader notices against `0318beb2d`, by effect, and the known fault on Wi-Fi's loss (WIFI-LOSS-WEBSOCKET-FIX). Nothing pushed to `claude/release-v0` or `main`. No host name or address anywhere.

### RELEASE-LAB-HOST-REVIEW

Blind, §Reviews.

### NATIVE-FIRST-VERSION

*The owner, 2026-12-23:* reconnecting quickly is needed whatever else is built, so the first native version reconnects and does not move its connection; it opens the new connection before the old one dies where the system gives time, and *nearby*'s frames held ahead cover the rest. *Decides:* what that version is, and the one trial that could refute it. Theory first; nothing built here.
*Plan.* (1) Every event that ends or endangers a session (Wi-Fi lost, Wi-Fi back, a new address on the same network, an IPv4 to IPv6 change, a server restart, the app away and back, the idle timeout), against what the system tells the app and when (Android's callbacks, Apple's path updates; official pages quoted), and what the version does: dial at once, dial beside the living session, or nothing. (2) The reader's wait in each, as a formula in round trips, frame size and rate, for a frame held, a frame half received, a frame never asked (a jump); and the depth of *nearby* that covers it at a reader's pace, from the rows we have (`candidate-discovery.md` §1), with their fixtures. (3) The rules an implementer needs: which session owns an ask while two live, duplicates, when the old one is closed, a dial that fails, two changes in a row, the admission places it takes, a page's session beside it.
(4) What moving the connection would add over this, at its best and not at quinn's default only: the half-received frame kept, one dial spared; what it needs (the server behind one address, or routing by connection ID; the failure path, which is this version's reconnect anyway); and **what brings it back**, as a number a trial can read. State plainly that in quinn the call itself is one line, so its cost is the testing and the topology, not the code. (5) The trial, pre-registered and appended as a row with its review: `lab/switch-client` already has reconnect, make-before-break and move; the three interleaved on the emulator with *nearby* held ahead, a reading pace and a jump, the reading being frames shown late. (6) The same policy in the browser's client: what it can already do and what the browser hides. An advocate for moving and one for reconnecting read the page before it is pushed.

### NATIVE-FIRST-VERSION-REVIEW

Blind, §Reviews.

### NATIVE-FIRST-VERSION-FIX

*Appended 2026-12-23 by NATIVE-FIRST-VERSION-REVIEW.* *Plan.* Decides: whether §5 of `docs/native/evidence/first-version.md` can read P4 (make-before-break against a plain reconnect) as pre-registered. The work follows `docs/queue/NATIVE-FIRST-VERSION-REVIEW/findings.md`, on `claude/native-first-version` (PR 753), and changes text only, before any run:
* **B1**, simplest first. (i) Add to §5's build list that make-before-break's dial runs off the switch client's event loop (`run.rs` `make_before_break` awaits the handshake inside the `select!` loop that holds the pace tick). New asks go on the old connection until the new one is ready, as rule 2 says, and the reader's due times follow the pace's schedule. (ii) Redo B-dead so that it separates the arms against quinn's handshake PTO (about 1.0 s from a 333 ms initial RTT, quinn-proto 0.11.19, *theory*). Either shorten the dead window below the first PTO or keep 1.5 s and predict with the PTO, with the ready time and P4's B-dead prediction written out.
* **M1**: P4's B-jump difference taken from §2's own table (about `D_rt` + 2R + ΔX, not one handshake). **M2**: the switch's phase in W-read and B-read is seeded and logged, and P1's margin is stated.
* **m1 to m5** as the findings word them; nothing else.
Checked by: the new predictions recomputed from §2; the diff touches only §3 rule 2, §5, §1's row, §Fixtures, and `design.md` if a line it holds moves; the line-doc size step passes on a scratch merge onto `claude/release-v0`.

### NATIVE-FIRST-VERSION-FIX-REVIEW

Blind, §Reviews: B1, M1, M2 closed; nothing else changed.

### NATIVE-FIRST-VERSION-TRIAL

*Appended 2026-12-23 by NATIVE-FIRST-VERSION.* *Decides:* whether the first native version stands as decided (reconnect, make-before-break where the old path lives, *nearby* ahead), whether make-before-break earns its place over a plain reconnect, and whether the move comes back: `docs/native/evidence/first-version.md` §5 on `claude/native-first-version` (the decision, cells, predictions, refutations and the return rule are pre-registered there; run as written, not rewritten).
*Plan.* (1) Build in `lab/switch-client` only what §5's last paragraph names: a reader holding `k` ahead at a pace that records each frame's due time; a jump timed so the switch falls at half the jumped-to frame; a plain-reconnect arm (the old dropped at the dial); `netem` (`R` 80 ms, 20 Mbit/s) on both paths and `S` 0.2 s in `emulate.sh`; each mutated once. (2) A page `docs/native/evidence/first-version-trial.md` with the seed and the cells, pushed before the first counted run (cite the commit). (3) A new workflow on the row's branch, the queue file's §CI machines rule, the three arms interleaved by the seed, 12 rounds a cell; raw rows committed. (4) Read P1–P5, misses reported; the verdict scoped to emulation (behaviour and differences between arms on one runner, never a phone's times); `docs/native/design.md` §First version and §Open 2 moved by the result in the same commit. If NATIVE-FIRST-VERSION-REVIEW appends fixes to §5, run the fixed §5. Output: `claude/native-first-version-trial` from `claude/native-first-version`; draft PR into `claude/native-first-version`.

### NATIVE-FIRST-VERSION-TRIAL-REVIEW

Blind, §Reviews: the build against §5, each new test mutated, the rows recomputed from the artifacts, the verdict against the pre-registered rules.

### APP-ENGINE-AND-MESSAGES

*The owner, 2026-12-23:* can an iPhone app pass messages to its page as Android does, and can the platform's engine run our JavaScript **inside a native app, with no web view**? *A gap:* no page of ours studies the second, and the first is answered from one property only. *Decides:* two more ways in the frame of §5, or why not. Official pages and the engine's source, quoted; nothing built.
*Plan.* (1) **iPhone messages**: `WKScriptMessageHandler` one way, `callAsyncJavaScript` the other, both without a binary type; and what the study missed: `WKUserContentController`'s `addBuffer(_:name:to:)`, `ios(27.0)` in WebKit's header, `window.webkit.buffers.<name>`, whose interface (`WebKitBuffer.idl`) gives the page only `asUTF16String()` and `asLatin1String()`. Read whether the bytes survive the Latin-1 string unchanged, the copies, whether a worker sees it, buffers added after the page loads, what removing one frees. Correct every "no binary type" the study says without that limit. (2) **Our JavaScript with no web view**: `JavaScriptCore` (`JSContext`, one `JSVirtualMachine` a thread, `JSObjectMakeArrayBufferWithBytesNoCopy`) on iOS; `androidx.javascriptengine` on Android ("without creating a WebView instance", another process, results as `String`), and an engine shipped in the app. For each: what is missing (DOM, `fetch`, workers, canvas), WebAssembly and its speed without a JIT, threads, how bytes cross, what we would write ourselves.
(3) Against the React Native trial, which already ran `controller.js`, `store.js`, `clock.js` and `depth-cut.js` unchanged on Hermes with bytes, decoding and drawing in Rust: what a bare engine saves over it and what it costs, and against rewriting those 752 lines in Rust once. (4) What language each way binds us to: which calls exist only as Java/Kotlin or Swift/Objective-C, what reaches Rust through JNI, UniFFI or the C API, and for QUIC on Android: quinn in Rust, Cronet, `HttpEngine`, what each exposes of raw QUIC and of a network change. The frame's table, one entry a way.

### APP-ENGINE-AND-MESSAGES-REVIEW

Blind, §Reviews.

### APP-ENGINE-AND-MESSAGES-FIX

*Appended 2026-12-23 by APP-ENGINE-AND-MESSAGES-REVIEW.* *Plan.* Decides: whether 5.3's iOS buffer can be compared with the scheme handler on copies, and whether the shipped engine is covered as the brief asks. Text only, on `claude/app-options` (PR 707), following `docs/queue/APP-ENGINE-AND-MESSAGES-REVIEW/findings.md`:
* **B1**: state the app-side copies per API, read at WebKit `c6cb3010c`. Swift's `addBuffer(_: RawSpan, ...)` (O84) makes two (`_addDataSpan` → `SharedBuffer::create(span)`, a `Vector` copy, then `SharedMemory::copyBuffer`). Objective-C's `NSData` form makes one (`SharedBuffer::create(NSData *)` wraps). A read-only region makes none. Correct 5.3's iOS copies cell (3–4 from Swift, 2–3 from `NSData`, on §5.0's basis), the line in §The answer or the front page if either compares them, and §8, adding the files read to O85.
* **M1**: the shipped engine (Hermes) given the brief's items in four lines or a column: WebAssembly (O30, O31), no JIT on iOS (O92's rule, *theory*), threads, bytes by JSI's `ArrayBuffer` as the trial did.
* **m1 to m4** as the findings word them; nothing else.
Checked by: each new claim's file and line cited; the diff touches only 5.3, 5.14, §8, §Sources, and the front page or line doc if a line they hold moves; the line-doc size step and `check_links.py` pass on a scratch merge onto `claude/app-frameworks`.

### APP-ENGINE-AND-MESSAGES-FIX-REVIEW

Blind, §Reviews: B1 and M1 closed; nothing else changed.

### NATIVE-LOAD-BASELINE

*The owner, 2026-12-23:* take the WebSocket on BBR as the baseline the native transport must match or beat on the server's load, with memory and every other cost beside it, so that nothing is missed. *Decides:* the list of costs, each one's baseline value, and which of them the native way must improve.
*Plan.* (1) First what we have, in one table with its fixtures: `session-cost.md`, `host-ceiling.md`, PR 724's pages, `BBR-COST`. (2) The full list of costs, each with how it is read: bytes sent over bytes needed; CPU a fill and an idle session; memory a session, the process's **and the kernel's socket buffers** (TCP keeps them in the kernel, QUIC in the process, so resident memory alone flatters the WebSocket); system calls and packets a megabyte, segmentation offload; disk reads and page-cache use; sockets and admission places; what an idle, a dying and a reconnecting session hold. (3) The point to state first: a native app on quinn meets the **same server code** as the browser's WebTransport, so it inherits that server's figures, the bytes sent again behind a policer included; name what is the server's to fix (its controller) and what a native client can change (acknowledgement rate, windows, how it leaves).
(4) The run, pre-registered: the WebSocket on BBR, WebTransport today and the native client in `client/native`, interleaved, 1, 16 and 64 sessions, a clean link, 1 % random loss, bursts and a policer, every arm at its best. Say where the container saturates and claim nothing past it. An advocate for each arm before the count.

### NATIVE-LOAD-BASELINE-REVIEW

Blind, §Reviews.

### NATIVE-FILL-CLOSE-FIX

*Appended 2026-12-23 by NATIVE-LOAD-BASELINE* (`docs/server/evidence/load-by-transport.md` §A1, on `claude/native-load-baseline`). *Decides:* nothing; a defect the server pays for. `client/native/src/main.rs` closes its connection and returns without `Endpoint::wait_idle()`, which quinn 0.11.11 (`connection.rs:407–411`) says may leave the CONNECTION_CLOSE unsent, so the server holds the place and the session's memory to its 30 s idle timeout; an error exit never closes.
*Plan.* (1) Close on every exit, the error path included, and await the endpoint's idle with a bound (a second or two, the simplest that lets the close leave). (2) A test against the server of `client/native`'s tests: after `native-fill` exits, the server's place is back within a second (the admission count read as `admission.md`'s tests do); it fails on `claude/release-v0`'s code and on a mutant without the wait. (3) The gate, the line doc. Nothing else changes.

### NATIVE-FILL-CLOSE-FIX-REVIEW

Blind, §Reviews.

### NATIVE-FILL-CLOSE-FIX-2

*Appended 2026-12-23 by NATIVE-FILL-CLOSE-FIX-REVIEW* (B1 in `docs/queue/NATIVE-FILL-CLOSE-FIX-REVIEW/findings.md`). *Decides:* nothing; a regression the fix made.
*Plan.* (1) `lab/window-harness/src/bin/cold_fill.rs:96`: `session.close();` becomes `session.close().await;` (`Session::close` is now async; unawaited it never runs). The simplest form; nothing else changes. (2) Checked by: `cd lab && cargo build --locked -p window-harness --bin cold_fill` with no `unused_must_use` warning, and no other unawaited `close()` of `native_client`'s `Session` in the repository (`grep -rn "\.close();" --include=*.rs`). (3) The gate's lab and native parts, the line doc's entry. No new test: the compiler's warning is the check.

### NATIVE-FILL-CLOSE-FIX-2-REVIEW

Blind, §Reviews: B1 closed, nothing else changed; it ends "ready to merge: branch, commit" (PR 765 with both fixes) or fix rows.

### NATIVE-LOAD-RUN

*Appended 2026-12-23 by NATIVE-LOAD-BASELINE.* *Decides:* each cost's baseline (the WebSocket on BBR) and whether the native client matches it: `docs/server/evidence/load-by-transport.md` §5 with §A1, pre-registered at `16bb20e46` on `claude/native-load-baseline` (run as written, not rewritten; a departure the runner forces is a dated amendment before any counted row).
*Plan.* (1) Branch from `claude/native-load-baseline`, PR 724's commit and NATIVE-FILL-CLOSE-FIX's cherry-picked. (2) Build only what §5 and §A1 name: a driver in `lab/load-by-transport/` (N sessions an arm, the kernel link's four forms in `sent-bytes.md` §5's namespaces, the readings of §3 and §A1), the NQ-ackfreq lab lever, and `native-fill`'s hold and second dial only if the idle and reconnect cells are kept for NQ; each new test mutated once. (3) A new workflow on the row's branch by the queue file's §CI machines rule: a smoke, the pilot (the link's ceiling at N × 20 Mbit/s), then the counted run, two runners, rows committed as they land. (4) §Results in the page: the table of every cost by arm and N, the saturation found, misses, each prediction against its rows, the verdict by §5's rule with its scope; `docs/native/design.md` and `docs/transport/design.md` moved by the result in the same commit; the plain-prose explanation for the owner.

### NATIVE-LOAD-RUN-REVIEW

Blind, §Reviews: the build against §5 and §A1, each new test mutated, the rows recomputed from the artifacts, the verdict against the pre-registered rule.

### NATIVE-LOAD-RUN-FIX

*Appended 2026-12-23 by NATIVE-LOAD-RUN-REVIEW* (`docs/queue/NATIVE-LOAD-RUN-REVIEW/findings.md`, B1, M1). *Decides:* what the
load run says about the server's CPU; no rerun. *Plan.* (1) **B1**: in `load-by-transport.md` §7, CPU stated beside the
softirq reading §A1 added: the process-only ratio as a ceiling, process + softirq (core 0, and all cores) as the other
bound, each round-paired from the committed rows by `summary.py` (one more reading there, `cpu_softirq_ms_mb`, tested and
mutated; the simplest form, no new script); the reason in one sentence (TCP's paced sends and ACK processing run in softirq,
QUIC's in the process, *source*: the kernel file and function named). P3 judged on both, said which, never "refuted"
from the ceiling alone; the verdict's CPU line by §5's rule on both readings. (2) **M1**: WT at N = 16 quoted only from
per-run cells with 5 or more unsaturated rounds, else "not claimed"; P3's "at 16", §1's split at 16 and the plain prose
follow. (3) The plain prose, `docs/native/design.md`'s and `docs/transport/design.md`'s lines moved in the same commit;
m1 to m4 as the findings word them. Nothing else changes. Checked by: the bounds recomputed by `summary.py` from
`rows/counted`, the line-doc size step and `check_links.py` on a scratch merge onto `claude/native-load-baseline`.

### NATIVE-LOAD-RUN-FIX-REVIEW

Blind, §Reviews: B1 and M1 closed (every CPU figure in §7, the plain prose and both design lines recomputed from the rows),
the new reading's test mutated, nothing else changed; it ends "ready to merge: branch, commit" or fix rows.


### WS-DEAD-READER-FIX

*Appended 2026-12-23 by NATIVE-LOAD-RUN* (`docs/server/evidence/load-by-transport.md` §7 on `claude/native-load-run`, P6: in the
*vanished* cell, clean, N = 16, all 16 WebSocket places still held at 120 s in 6 of 6 rounds; QUIC's back in 30.0–30.2 s;
`tcp_retries2=6` brought the WebSocket's back in 41–49 s). *Decides:* nothing; a defect the server pays for: a reader whose
network vanishes keeps a place, a task and its kernel buffers until TCP gives up (about 15 minutes at the default
`tcp_retries2=15`, *theory*).
*Plan.* (1) The simplest form: `TCP_USER_TIMEOUT` set where the WebSocket's listener gets its socket options
(`server/src/transport/websocket.rs`, beside `TCP_CONGESTION` if PR 724 is in, else on the listener alone), 30 000 ms, the
QUIC idle timeout the other doors free a place in; read back once into the banner as the controller is. No flag: a constant
named once, with a `docs/` pointer. Check in source (Linux `inet_csk_clone_lock`) that an accepted socket inherits it, else
set it on each accepted socket. Nothing else changes; a host sysctl is not the fix (it would reach every TCP socket on the host).
(2) Checked by: a test that an accepted socket carries the timeout (`getsockopt`), mutated once; then the vanished cell again
with `lab/load-by-transport` from `claude/native-load-run`, the fix cherry-picked (`--order hold --arms WS,WT --rounds 6`),
the WebSocket's places back within 35 s, the other cells unchanged. (3) `docs/transport/design.md`'s WebSocket line and the
evidence page's §7 moved by the result in the same commit; the line doc's entry.

### WS-DEAD-READER-FIX-REVIEW

Blind, §Reviews: the timeout set once and inherited (source), the test mutated, the cell's rows recomputed from the
artifacts; it ends "ready to merge: branch, commit" or fix rows.

### WS-TUNNEL-DEAD-READER-FIX

*Appended 2026-12-23 by WS-DEAD-READER-FIX* (PR 779: `TCP_USER_TIMEOUT` 30 s on the server's WebSocket listener). Behind
nginx (`deploy/README.md` §The WebSocket on 443) the server's TCP peer is nginx, which stays, so that timeout never fires
for a reader there. *Theory, from nginx 1.28.0's `src/http/ngx_http_upstream.c`, `ngx_http_upstream_process_upgraded`*: the
tunnel arms `ngx_add_timer(upstream->read, u->conf->read_timeout)` (the server's side; `deploy/nginx/websocket.conf`
sets `proxy_read_timeout 1h`) and `ngx_add_timer(downstream->write, clcf->send_timeout)` (the reader's side, default 60 s,
only while nginx has bytes the reader will not take); no timer is armed on the reader's side for reading. So a reader that
vanishes while idle holds its place, a task and nginx's tunnel up to 1 h; one that vanishes mid-fill, until the buffers
fill plus 60 s. Not measured. *Decides:* nothing; a defect the server pays for in published mode.
*Plan.* (1) First measure that the theory holds: the vanished cell of `lab/load-by-transport` (as WS-DEAD-READER-FIX's
rerun, `claude/ws-dead-reader-run`) with nginx between router and server, once idle and once mid-fill; if a place comes
back within 35 s either way, end with that and no code. (2) Else the simplest form: keep-alive on nginx's 443 listener
(`listen ... so_keepalive=20s:5s:2`, theory: the reader's side then fails on a dead peer, nginx closes the tunnel, the
server's read sees it) and `send_timeout 30s` in the `/id/` location; no change to the server. Named what it removes
(nothing) and what it reaches (every connection on that listener: the page's too, so say what a keep-alive costs them).
(3) Checked by the same cell, the WebSocket's places back within 35 s, the idle cell's sessions all surviving; the
deploy README's section and `docs/WIRE.md` §The WebSocket mapping's last sentence moved by the result.

### WS-TUNNEL-DEAD-READER-FIX-REVIEW

Blind, §Reviews: the nginx source quoted at its tag, the theory checked against the measured cell, the rows recomputed from
the artifacts, nothing reaching the page's own connections unsaid; it ends "ready to merge: branch, commit" or fix rows.
### DECISIONS-WITH-A-HOME

*The owner, 2026-12-23:* nginx kept beside the transport server should be an ADR, so that it is not argued again; look for the same fault elsewhere in the docs. *Decides:* which settled decisions have no single home.
*Plan.* (1) `docs/adr/two-programs.md`: nginx for the page, `series-server` for the frames; the owner's reasons of 12-23 (each its own responsibility and request pattern; nothing gained by writing nginx's work again; a balancer or another host can take the static side with several transport servers behind it); the options set aside from `docs/design/deploy-from-zero.md` (PR 740) in a line each, the goal they were judged for, and what brings them back. No figure not already in that study; both pages point at one another and neither repeats it. (2) Sweep `docs/`, the line docs and the coordination file for decisions the owner or a review settled that (a) stand in two or more places with no owner page, (b) were asked or studied again after being settled (say when), or (c) are contradicted by a later page. A table: the decision, its date, where it stands, its home or none. (3) Give a home only to those that (b) or (c) shows cost us something, at most five, short, in the ADR form; the rest stay in the table. Nothing is deleted; a repetition becomes a pointer only where the text is the same claim.

### DECISIONS-WITH-A-HOME-REVIEW

Blind, §Reviews.

### DECISIONS-WITH-A-HOME-FIX

*Plan.* Documents only. The (c) lines of `docs/queue/DECISIONS-WITH-A-HOME/page.md` (rows 2–9, 14, 17, 18, 20, 22–24, 27), each re-read
at its cited line on the branch's tip: a line that states the opposite of its home is corrected in place, dated, the old wording
quoted (`docs/adr/disk-access.md` §2 the model), or becomes a pointer to the home where it is the same claim; an index status
(`docs/adr/README.md`) set to what its ADR says; the coordination file's lines on this branch the same way. Nothing deleted; no
decision made or changed: a line whose right reading is not settled in what is read is listed for the owner instead. Take
the review's findings first. Row 24 (the frame clock) is checked against the tree before any line moves.

### DECISIONS-WITH-A-HOME-FIX-REVIEW

Blind, §Reviews.

### HOST-BY-HAND-GUIDE

*The owner, 2026-12-23:* a host should hold only what runs, and its owner may prefer to do every step by hand, on a machine that already has its own nginx and certificate and where nothing else may be disturbed. *Decides:* whether `server-alone.md`'s nine steps, written from the files and never run, work as written.
*Plan.* (1) One page a careful person can follow: what lands on the host, listed (one image, the page's files, one nginx site, two certificate files, the seccomp profile), and nothing else: no clone, no compose, no compiler, no script that changes the host. Each step in three parts: the command, how to see it worked, how to undo it; read-only checks first (ports, names, free cores, memory limits, the nginx version), and a stop point before anything another service could notice. (2) Cores: `--cpuset-cpus` is a choice made **when the container starts**, on whatever machine built the image; say so, and that `--cpus` limits time and pins nothing. (3) The update and the way back: the new image pulled beside the old one, one container replaced, the old one kept until the check passes. (4) The proof: a workflow that runs the page's own commands, taken from the page and not copied, on a GitHub x86-64 runner and an ARM64 one, with an nginx already serving another site that must answer unchanged before, during and after; once with an nginx built without the HTTP/2 module, which the template's `http2 on;` would refuse; then every undo, and the host left as it was found. (5) Today's `deploy/README.md` gets a pointer, no second copy. The steps for a host whose nginx is managed by another program: only the rule that its files are changed through that program. No host is named.

### HOST-BY-HAND-GUIDE-REVIEW

Blind, §Reviews.

### HOST-BY-HAND-GUIDE-FIX

*Plan.* Decides: whether `by-hand.yml` can show the host left as found. From `docs/queue/HOST-BY-HAND-GUIDE-REVIEW/findings.md`,
on `claude/host-by-hand`: **B1**, simplest first: the step's `diff /tmp/before.txt /tmp/after.txt` on its own line, so `-e`
stops on it; the page's checks that sit mid-`&&` with nothing after to catch them (step 1's `openssl … && test -r`, step 4's
`cmp … && cmp … && ls`) one to a line. m1 to m4 as the findings word them; m5 and m6 only if one line each. Nothing else.
Checked by: `by-hand.yml` green on all three runners at the pushed commit; the mutant `step-2-undo-dropped` (as
`.github/workflows/by-hand-mutants.yml` on `claude/host-by-hand-review` applies it) red at "The host as it was found", run on
a branch of the row's own that carries that workflow with its trigger renamed, the run cited.

### HOST-BY-HAND-GUIDE-FIX-REVIEW

Blind, §Reviews: B1's mutant and the other two rerun on the fix; ends "ready to merge: claude/host-by-hand, commit" or the fix rows.

### HOST-BY-HAND-GUIDE-FIX-2

*Plan.* Decides: whether the page's checks show what its *Worked if* lines claim. From `docs/queue/HOST-BY-HAND-GUIDE-FIX-REVIEW/findings.md`,
on `claude/host-by-hand`. **B2**, simplest first: `check` asserts the container runs (`{{.State.Running}}` beside
`{{.Config.Image}}`, or `healthy` as its first line), so every `start … && healthy` list is covered by what the check asserts,
not by one more line; only if that cannot work, the way back's chain one command to a line. **B1**: step 6's
`ls … && readlink … && grep …` one check to a line. Then one pass over the page's remaining `&&` lists (n2 among them): each
either ends in a check, or a later check catches its failure; name in the result any that does neither, and fix it the same way.
n1 as worded. Nothing else. Checked by: `by-hand.yml` green on all three runners at the pushed commit; `viewer-missing` and
`back-start-fails` (as `.github/workflows/by-hand-mutants.yml` on `claude/host-by-hand-fix-review-mutants` applies them) red,
and the other four as before, on a branch of the row's own carrying that workflow with its trigger renamed, the run cited.
The line doc stays within 12 288 bytes on the scratch merge onto `claude/deploy-from-zero` (5 to spare now).

### HOST-BY-HAND-GUIDE-FIX-2-REVIEW

Blind, §Reviews: the six mutants rerun on the fix; ends "ready to merge: claude/host-by-hand, commit" or the fix rows.

### EXACT-ONE-DOWNLOADER-THEORY

*The owner, 2026-12-23:* put more into this. One downloader is wanted for its simplicity: the exact frame usually sooner, the frames behind it later, and that delay is accepted; shortening the exact frame's wait once it is asked for may be worth more still. *A new goal, so a new subject:* the trial's verdict ("two downloaders stay") was given by a rule about speed alone, under which a tie loses; under this goal a tie with less to run wins. Its rows stand, its verdict is judged again. *Decides:* the design to trial next. Theory first, nothing built.
*Plan.* (1) **What is simpler, counted honestly:** the trial's page says one connection removes about 30 lines and adds a series to every message, the wire and the server's session. Count parts at run time (workers, connections, admission places, decoders) apart from code, for: today; two connections with the fill's streams stopped; one connection naming both series; one worker with two connections; and one not studied: **the exact frames as further indexes of the same store and URL**, so that the wire, the planner and the client's downloader may need no notion of a second series (read what it asks of ingest, the metadata, the cache keys, the digests and the series' identity). (2) **The exact frame's wait once asked, part by part:** the request's trip, the bytes already ahead of it, its own bytes over the rate, repair of a loss, decode, paint; a value for each from existing rows with its fixtures; which part is largest on which link; and every lever on each: the fill's owed streams stopped on the same connection, less queued ahead, a decoder ready, asking **before** the press when the reader rests on a slice (its bytes when no press follows), first bytes first. The image stays bit-exact and its encoding is not a lever.
(3) **What the others pay:** their delay as the exact frame's size over the rate, and the trial's one real fault, a jump after the press waiting 0.1 to 1.3 s behind an exact frame the reader has left: rank by the slice shown now, or stop that stream; which is simpler, and what each sends for nothing. (4) The best design, and what would refute it. (5) Its trial, pre-registered against today's release **and** against the pause with its streams stopped, press and jump both, enough rounds to read LTE; appended as a row with its review. An advocate for two downloaders and one for one read it first.

### EXACT-ONE-DOWNLOADER-THEORY-REVIEW

Blind, §Reviews.

### EXACT-ONE-DOWNLOADER-THEORY-FIX (appended by EXACT-ONE-DOWNLOADER-THEORY-REVIEW, 2026-12-23)

*Decides:* whether E, as the theory counts it, can tie PR on J1, and so whether its trial is worth running as pre-registered.
*Plan.* From `docs/queue/EXACT-ONE-DOWNLOADER-THEORY-REVIEW/findings.md` on `claude/work-ledger`, in place in
`docs/client/evidence/one-connection-for-both-series.md` §Under the new goal, theory only, nothing built. **B1**: the serial
send (`Media::send` awaits the whole frame, `link.rs:130-135`) holds J1's stream from opening until the exact frame's write
returns, so the band alone does not cure J1 (derived +0.09 to +0.84 s over PR). Simplest first: (a) E gains a part that
lets an ask's stream open while a frame waits for window room, counted in §1 with a test the build row names; or (b) the
page predicts E fails J1 and says what then decides. §3's J1 row, §4's prediction, §2's press term (bounded: one fill
frame's bytes over the rate) and §5's readings corrected; the window-full premise read from rows or named as the pilot's
first reading. **M1**: §5 made able to read LTE (the void's cause found in the pilot, or the cap set from the keep rate
so 8 pairs are expected), before any counted visit. **m1, m2** as worded. Checked by: each derived figure recomputed in the
page; the design.md line moved if E's description changes; the line doc's size step run on the merged tree.

### EXACT-ONE-DOWNLOADER-THEORY-FIX-REVIEW

Blind, §Reviews: B1 and M1 closed as the findings ask, the minors as worded, every changed figure recomputed, nothing else
changed. Ends "ready to run" for EXACT-ONE-DOWNLOADER-TRIAL, or fix rows.

### EXACT-ONE-DOWNLOADER-TRIAL (appended by EXACT-ONE-DOWNLOADER-THEORY, 2026-12-23)

*Decides:* whether E (the exact frames as indexes `N..2N−1` of the view's series, one downloader, one session) ties P with R
under the owner's goal of 2026-12-23, a tie with less to run winning. *Plan.* The protocol is
`docs/client/evidence/one-connection-for-both-series.md` §Under the new goal §5 on `claude/one-connection-trial` (cite its
commit), run as written, the review's corrections applied first. (1) Build E under lab keys, the release's defaults
unchanged: the store's pairing from `exactSeries` (a `series-server` lab flag), the fill capped at `N−1`, the exact band in
`take_ask_priority`, `fill_resumes` for asks `≥ N`, the downloader's index ranges (decoder, groups, owed count), the
controller's `N+i`; each with a test that fails when the code is broken on purpose. Count the lines each part adds and
removes against PR's pause kept. (2) The page from §5, pushed before the first counted visit; the pilot's findings added
before the count. (3) REL, PR, E interleaved, X and XJ, the four forms, rounds as §5 sets them; the rule read as written,
undecided forms named. If E fails J1 against PR, append PR-with-a-stop as §5 says. A stand-in for nothing: E is the product's
own client and server under a lab key; still one container, never a reader's phone.
*Added by EXACT-ONE-DOWNLOADER-THEORY-FIX-REVIEW (12-23):* ready to run at `b3c5bd4cd`; its m1 (the window premise stated from
E's 7.38 MB bound) and m2 (LTE's cap from a stated chance of 8 pairs, not their expectation) applied in the page before the
count: `docs/queue/EXACT-ONE-DOWNLOADER-THEORY-FIX-REVIEW/findings.md`.

### EXACT-ONE-DOWNLOADER-TRIAL-REVIEW

Blind, §Reviews.

### WT-START-FIRST-SAMPLE

*The owner, 2026-12-23,* asked what follows the late-start patch, which cured the late starts (13 of 20 to 0 of 20) and left 7 of 20 visits in a small window. *Found by WT-START-WINDOW-READ:* the patch leaves the smallest round trip at zero for 10 s, so the window stays at its first size; the original in quiche takes a sample while that value is zero, a line quinn left out. *Decides:* whether the patch with that line is worth proposing. Lab only: the default build does not change, so nothing is rolled back.
*Plan.* The line added under the same lab feature, with its test and a mutant that fails; §10's run again as written, pre-registered: today's build, the patch, the patch with the line, interleaved, 20 visits an arm: late starts, first image, the window after Startup, bytes sent twice. Pass: no late start more than the patch, no visit held at its first window, the first image no slower than today's beyond its interval. Otherwise the patch is set aside with what brings it back. Whether it enters the product, or goes to quinn, is the owner's.

### WT-START-FIRST-SAMPLE-REVIEW

Blind, §Reviews.

### DEV-IMAGE-PAINT-SETTLE-REVIEW

*Found 2026-12-23:* the image run at `987a442d2`, `claude/release-v0`'s tip, fails on both platforms at the development build, so no image of that commit can be tried on the lab host. PR 748 (`claude/dev-image-paint-settle` at `d819326fa`, by the coordinator) is the fix. Blind, §Reviews; and build what CI builds, `docker compose -f deploy/compose.yml build` with the development step's two variables from `.github/workflows/image.yml`, at the branch, since only the release branch's push runs that workflow (if the container has no Docker, say so and replay each stage's copies instead). Mutate the test's two new checks. End "ready to merge: branch, commit" or append the fix row.

### LAB-HOST-EARLIER

*Urgent: read by the owner at 17:00 UTC.* *Decides:* whether `d38be878bec8abc4a3deb817327e7824cc1a50d5` (`claude/release-v0` before PR 741, its images published for both platforms) can be deployed elsewhere today. It predates the fault WIFI-LOSS-WEBSOCKET-FIX repairs, which came with PR 741's WebSocket fallback.
*Plan.* LAB-HOST-V0-CHECK's items 1, 2 and 4 at this commit: HOST-LOCK; the deploy job in `published` mode; `health.sh`; the net-check from a GitHub runner on this commit's page, `usb_cine` over WebTransport and over the WebSocket chosen by hand, two rounds interleaved, every frame exact and drawn. A fault of the product's puts `0318beb2dfc7fd956d12252a5c969c60b0860dde` back. The lock freed either way, at once: another trial waits for the host. In the Result, first: fit or not fit, and what a reader notices against `0318beb2d` (from the merges between them, by effect). Push the verdict before the long text. No host name or address anywhere; nothing merged or pushed to a release branch.

### WIFI-FIX-CODE-REVIEW

*Urgent.* WIFI-LOSS-WEBSOCKET-FIX waits for its emulator run; its code can be read meanwhile, so that the fix may enter the release as soon as the run ends. Read `client/transport/`, `client/viewer/` and their tests on `claude/wifi-loss-websocket-fix` against the row's brief and `docs/transport/design.md`'s fallback. (1) Correct? Safari has no `navigator.connection`: what does a Wi-Fi change do there, and does its stalled session still move; two changes in one session; a change just before the session opens; `offline` with no `online`. (2) **A better design or a patch?** The owner asks that a fix leave the code simpler, not carry one more flag: name the simplest form that gives the same behaviour, in lines, and whether it is worth waiting for. (3) Every test run, each new claim mutated. End "code ready: branch, commit" or blockers with the smallest change for each. WIFI-LOSS-WEBSOCKET-FIX-REVIEW then reads the run and the documents alone.

### SWITCH-CASES-WEIGHED

*The owner, 2026-12-23:* the cases that need a reconnect whatever else is built weigh only as much as they happen. A server restart and a change between IPv4 and IPv6 may be very rare, a long sleep more common; if together they weigh little, **moving the connection may be the right thing to build first**, since it serves the common case. *Decides:* the order, reconnect first or move first; the earlier choice (NATIVE-FIRST-VERSION) is open again and is one of the two candidates, not the default.
*Plan.* (1) Every way a session ends or its path changes, from the systems' own pages and the sources: Wi-Fi lost for mobile, Wi-Fi back, between access points, a new address, a carrier's rebinding, IPv4 to IPv6 and back, a VPN turned on, the screen locked, the app away for seconds, minutes and hours, a socket the system reclaimed, a server restarted, a balancer or a host changed, the idle timeout. (2) For each: how often, from published figures (address-family shares, mobile networks that give IPv6 alone and what NAT64 or 464XLAT leaves an app's socket, handover studies, session lengths in the background), quoted; from **our own** choices where the frequency is ours (a deploy restarts the server: how many a month, and whether a deploy could let sessions finish); else "not known" and what would tell us, the visit reports' own fields included. **Check one thing first:** a change of address family may come *with* the common case, a home Wi-Fi on IPv4 left for a carrier on IPv6, so it may not be rare at all.
(3) What a move does in each (works, fails and is noticed after how long, impossible) and what a reconnect does; the reader's wait for both; what must be built for each to be safe. (4) The two orders compared: move first with the plainest reconnect behind it, against reconnect first with the move later: parts built, parts thrown away, cases served after the first step, weighted by (2), with the weights shown so that the owner can change one and see the answer move. (5) Where the answer flips. An advocate for each order reads it before it is pushed.

### SWITCH-CASES-WEIGHED-REVIEW

Blind, §Reviews.

### IPHONE-WAYS-COMPLETE

*The owner, 2026-12-23:* the iPhone may be the main mobile device; not one option or sub-option may be missed, above all those that use **no link over a local network address**. *Decides:* the complete list, each entry judged from its source; nothing dropped for being unlikely, only marked with what rules it out.
*Plan.* From zero, not from our shortlist: go through Apple's framework index, WebKit's public headers (every class a `WKWebView` app can reach, iOS 26 and 27) and the engine's interfaces, and list **every** way (a) bytes or pictures pass between native code and a page, (b) native code and our JavaScript meet with no page, (c) pictures reach the screen while the page keeps only the controls. At least: a scheme handler answered as one stream, one answer a frame, `XMLHttpRequest`, a module or a WASM binary, an image, a media element; message handlers with and without reply; `callAsyncJavaScript`, `evaluateJavaScript`, user scripts; `addBuffer`; files the app writes and the page reads; the pasteboard; web extensions in a web view; service workers; `WebTransport`, WebRTC and WebSocket from the page; the app's native Metal view **under a transparent page** (frames never enter the page, the controls stay ours); JavaScriptCore; React Native's own bytes (JSI, ArrayBuffer), NativeScript, Lynx, a WASM or QuickJS engine shipped in the app; Kotlin Multiplatform, Swift alone, Rust alone; BrowserEngineKit and who may use it.
For each: what crosses and as what type, copies, threads, a worker's reach, both directions, version, App Store rules, memory limits, away and back; whether it opens a socket, plainly (a scheme handler does not); what of our code it keeps; what is not known and the smallest thing on a simulator that would tell. Then the same pass for Android, shorter, since its message port passes bytes. Say what each way needs between Kotlin or Swift and Rust (JNI, C, UniFFI) and what a call costs. An advocate per finalist, and one reader whose only task is to find a way the list lacks. Append a behaviour trial, with its review, for the two best not yet run.

### IPHONE-WAYS-COMPLETE-REVIEW

Blind, §Reviews.

### IPHONE-WAYS-COMPLETE-FIX

*From* `docs/queue/IPHONE-WAYS-COMPLETE-REVIEW/findings.md` B1–B3, on `claude/app-options` (PR 707). *Decides:* nothing
new; it makes §9 the complete list the owner asked for.
*Plan.* Decided: §9 corrected in place, no new section; the trials APP-TRIAL-NAMED-BUFFER and APP-TRIAL-PAINT-UNDER-PAGE
unchanged. (1) B1: §9.1's (a)–(c) and §9.2 gain the brief's missing axes, simplest first as one column "copies,
threads, worker, memory, away and back, App Store" per row, each cell sourced, *theory*, or **not known** with its
cheapest check; a way already run points to its §5 frame instead of repeating it. Ruled out: a second table per way.
(2) B2: rows for the page's own WebSocket to the server (iOS and A7), a Safari web extension with the page in Safari
(the findings' quotes), WebKit's private interfaces (out, 2.5.1), memory shared with the app on iOS (not found at
trunk, with the headers searched), Android's `content://` provider. (3) B3: one advocate per finalist (a1–a3, a13,
c1, b1, a24), each a helper of a session that wrote none of §9 and none of the other advocacies, its changes listed in
§9.5. (4) Minors m1–m2 in passing. Checked by: every new quote re-read from its source; the counts in the answer
recomputed; the line doc's size on a scratch merge into `claude/app-frameworks`.

### IPHONE-WAYS-COMPLETE-FIX-REVIEW

Blind, §Reviews: B1–B3 closed, each new quote re-fetched, the counts recomputed, nothing outside §9, the answer and the
line doc changed.


### APP-TRIAL-NAMED-BUFFER

*From* `ways-into-an-app.md` §9.4 T1 (a13), on `claude/app-options`. *Decides:* whether an iOS 27 app needs a scheme
handler at all to hand the page its frames, or the named buffer does it with no socket and no request a frame.
*Plan.* Decided: the shell and carrier of `claude/app-trial-no-socket` kept; only the app→page leg changes to
`addBuffer(_:name:contentWorld:)` (O84), the asks staying on a message handler with reply (a9) or a POST body (a3), the
simplest that works first. Options, simplest first: (1) one buffer a frame, its name told by `callAsyncJavaScript`,
read with `asLatin1String()` into bytes, removed after; (2) a ring of a few names reused. Ruled out: (2) unless (1)
fails or leaks (memory held until the page's strings are collected, §5.3). Checked by: the viewer exact by `check.mjs`
on the demo series on an iOS 27 simulator, the app away and back, and memory after 2 fills (behaviour only, no time
quoted as a phone's). If GitHub's macOS runners give no iOS 27 simulator, the row ends `blocked` with the runner's
list quoted. The result's first line: is the scheme still needed on iOS 27.

### APP-TRIAL-NAMED-BUFFER-REVIEW

Blind, §Reviews.

### APP-TRIAL-PAINT-UNDER-PAGE

*From* `ways-into-an-app.md` §9.4 T2 (c1), on `claude/app-options`. *Decides:* whether the page can keep the controls
while no frame enters it, the frames painted by the app beneath.
*Plan.* Decided: `claude/app-trial-no-socket`'s iOS shell; the web view made non-opaque with clear backgrounds; under
it a Metal view painted by `client/native`'s painter, fed by the native downloader; the page's controls sending a
scroll and a jump by a message handler with reply. Options, simplest first: (1) the native view under the page, every
touch to the page, which tells the app; (2) the native view above the page at the rectangle the page reports. Ruled
out: (2) unless (1) cannot pass the reader's gestures in time to scroll (behaviour, frames skipped counted). Checked
by: on an iOS simulator, the frame painted equal to the decoded pixels for a scroll and a jump, the controls drawn
over the picture, messages a gesture counted, the app away and back; behaviour only. The result counts the lines of
the page's paint left unused and the Swift and Rust added.

### APP-TRIAL-PAINT-UNDER-PAGE-REVIEW

Blind, §Reviews.

### APP-TRIAL-PAINT-UNDER-PAGE-FIX (appended by APP-TRIAL-PAINT-UNDER-PAGE-REVIEW, 12-23 21:00: blocker B1; majors M1–M4)

*Plan.* On `claude/app-trial-paint-under-page`, from `docs/queue/APP-TRIAL-PAINT-UNDER-PAGE-REVIEW/findings.md`. B1: `lab/Cargo.lock`
put on the root lock's versions with `cargo update --manifest-path lab/Cargo.toml -p <name>@<lab version> --precise <root version>`
for each of the 14 that `scripts/dep_audit.py`'s `lab_lock_follows_root()` lists (no manifest change; ruled out only if the
lab workspace then fails to resolve: say which crate). M1: `under_verdict.py`'s check 2 holds 24 slices (12 × 16 / 8) and
check 3 the slice asked (⌊2n/3⌋, then 1), each shown failing on an edited copy of a row. M2: `under.sh` keeps each read-back
as a lossless PNG in the artifact instead of deleting it. M4: the verdict says only what was shown about the app away, or the
visit sends a show while away and check 7 expects "away" (simplest first). Then one counted run on CI under the protocol
as written (the app now built on wgpu 30.0.1), its rows and a dated section on the page; M3 (352 lines, not 422) and m1–m3
corrected in place there. Checked by: `lab_lock_follows_root()` empty on the branch and on a scratch merge onto
`claude/app-trial-no-socket`; the run green with both mutants killed; the numbers recomputed from its artifact.

### APP-TRIAL-PAINT-UNDER-PAGE-FIX-REVIEW (appended by APP-TRIAL-PAINT-UNDER-PAGE-REVIEW, 12-23)

Blind, §Reviews: B1 and M1–M4 closed as the findings ask, checks 4 and 5 recomputed from the kept read-backs, nothing else
changed. Ends "ready to merge: branch, commit" or fix rows.

### ONE-DOWNLOADER-DESIGN

*The owner, 2026-12-23:* one downloader was expected to make things **simpler**, and the count says it removes about 30 lines and adds more: why? They want the code to get better by a better design, not by patches; the exact downloader's work does not enter the release yet. *Decides:* whether a design exists that is simpler in code **and** in parts at run time, before any trial is run on one that is not.
*Plan.* (1) Why the count came out so: which assumption (one series a session, one series a module, a store of one file) makes the second series cost code whichever way it is added; shown in the code, by file and line. (2) The design from zero, as if neither downloader existed: what a client that must bring *this frame, at this quality, now* needs to know; its state, its messages, its order; the store and the wire under it. The exact frames as indexes N to 2N−1 of the same series (that page's E) is one candidate, a frame asked by index **and quality** another; find others. (3) Counted against today for each: lines and files removed, changed and added; message kinds; state held; workers, sessions, decoders; tests that go. A candidate that adds more than it removes says so in its first line. (4) What a reader gains or pays: the exact frame's wait, a jump's, **bytes sent as x sent for each byte needed**, never as a saving alone: a frame should be sent once. (5) The steps by which today's code becomes that design with the release working after each. One page a developer new to it can follow, a picture first. Nothing built.

### ONE-DOWNLOADER-DESIGN-REVIEW

Blind, §Reviews.

### ONE-DOWNLOADER-DESIGN-FIX (appended by ONE-DOWNLOADER-DESIGN-REVIEW, 2026-12-23)

*Plan.* From `docs/queue/ONE-DOWNLOADER-DESIGN-REVIEW/findings.md` on `claude/work-ledger`, in place in
`docs/client/evidence/one-downloader-design.md` on `claude/one-downloader-design` (pulled first), nothing built or run.
Decided: B1, a whole-series fill (`{}`, an absent `to`, WIRE §FoD messages) on a one-bundle series. Simplest first: (a) the
planner caps an open `to` at `exactFrom − 1`, counted in §3's server row, named in §2 and §5 steps 1-2, its test named for
the trial (a `{}` fill ends at N−1, mutated); (b) `{}` redefined in WIRE, only if (a) is shown to cost more. Then m1-m8 as
written there, each a line. Checked by: every new number labelled, `scripts/check_links.py` adding nothing, the line doc
within its size on a scratch merge onto `claude/one-connection-trial`. A session that wrote neither the page (im2rnFcx)
nor its review (D4roNEhC).

### ONE-DOWNLOADER-DESIGN-FIX-REVIEW

Blind, §Reviews: B1 closed as the fix row says, m1-m8 each answered, nothing else changed.

### IDEAL-PROTOCOL

*The owner, 2026-12-23:* the team is to agree on the messages between a client and the server: the ones we work on from now, and the native client's. *Decides:* a proposal the team can discuss, each message justified by something a reader does.
*Plan.* From zero, then compared with `docs/WIRE.md`. (1) What a reader does (open, rest, step, scroll steadily, turn back, jump, cine, ask for exact, leave, a network change) and the least the server must be told for each under *nearby*, today's default. (2) The candidates: today's (`request_frame`, `stream_frames`, `end_stream`, `end_session`, `frame_error`); **one message that states the window** (the frame shown, how many ahead and behind, the direction, the quality), the server working out the rest; a list of ranges; others. For each: messages a gesture, bytes up, what happens to frames already on their way when the window moves, what a lost or late message does, order against priority, what a second quality and a resume after a reconnect (what I already hold) need, the state each side keeps, how it reads over WebTransport streams, a WebSocket and raw QUIC. Our refusals of a cancel and of server ordering (`docs/adr/reject-server-cancel.md`, `reject-server-ordering.md`) were judged for other goals: read what they ruled on, and judge again. (3) How others do it, quoted: HTTP priorities and ranges, Media over QUIC's subscribe and fetch, DICOMweb. (4) The table the team will see: gesture, the scroll API's method and what it does, the message. Today's and the proposal's side by side. (5) What changes in the code, counted, and what a frame sent twice costs under each, as x sent for each byte needed. An advocate for today's messages and one for each finalist.

### IDEAL-PROTOCOL-REVIEW

Blind, §Reviews.

### IDEAL-PROTOCOL-FIX (appended by IDEAL-PROTOCOL-REVIEW, 2026-12-23)

From `docs/queue/IDEAL-PROTOCOL-REVIEW/findings.md`: B1, M1, m1-m5, n1. *Decides:* whether the team reads the proposal's
judgement of the two refusals and its code count right. *Plan.* Edit `docs/design/protocol.md` in place, nothing built.
(1) B1, simplest first: in §4 *The two refusals*, say that C and B, by replacing the last order, drop frames the server
holds and has not written, so they supersede `reject-server-cancel.md` for those frames while A keeps it; judge that on
bytes sent for each byte needed and on the ADRs' latency bound, with its limit (only what is not yet written); answer the
ordering ADR's "Keying on window *generation* …" sentence; add one row to the one-screen table (asks the server holds when
the want moves) and a clause to the owner's paragraph. Ruled out: keeping "the refusal stands under every candidate"
unless the page shows the server sends the old order's unwritten frames under C and B. (2) M1: the files the findings
list, counted or listed as uncounted. (3) m1-m5, n1, one line each. Checked by: each changed number recomputed and
labelled; `scripts/check_links.py` adding nothing; the line doc within its size on a scratch merge onto
`claude/release-v0`. A session that wrote neither the page (fS2JEv4r) nor its review (pQjNwGFz).

### IDEAL-PROTOCOL-FIX-REVIEW (appended by IDEAL-PROTOCOL-REVIEW, 2026-12-23)

Blind, §Reviews: B1 and M1 closed as the fix row says, m1-m5 and n1 each answered, nothing else changed.

### IDEAL-PROTOCOL-FIX-2 (appended by IDEAL-PROTOCOL-FIX-REVIEW, 2026-12-23)

From `docs/queue/IDEAL-PROTOCOL-FIX-REVIEW/findings.md`: B1, m1-m3. *Decides:* whether the team reads the bytes the
cancel's reversal saves under C and B right. *Plan.* Edit `docs/design/protocol.md` in place, nothing built.
(1) B1, simplest first: in §4's *Bytes sent for each byte needed* bullet, state the upper bound as equal under the
`askDepth` cap the page already adds (≤ `askDepth` stale frames a jump under A, B and C, about 1 + 4/65 at a 65-frame
window, derived), and C's and B's gain over A as only the asks A's server holds unwritten when a jump lands, which
today's read-then-write loop keeps to about the frame being read while the 6 MiB credit has room (theory, read);
`dbts_a1`'s 1.00 for all stays. Carry it to the one-screen summary, its table row if it changes, and the owner's
paragraph. Ruled out: keeping "1.046 against 1.00" unless the page shows C's and B's written stale frames do not cross.
(2) m1: B's bytes without `have` recomputed from §2's form (48–49 B by the review) wherever 58–60 B stands. (3) m2,
m3, one clause each. Checked by: each changed number recomputed and labelled; `scripts/check_links.py` adding
nothing; the line doc within its size on a scratch merge onto `claude/release-v0`. A session that wrote none of the
page (fS2JEv4r), its review (pQjNwGFz), the fix (9GiVcfHQ) or this review (MfHrKMEn).

### IDEAL-PROTOCOL-FIX-2-REVIEW (appended by IDEAL-PROTOCOL-FIX-REVIEW, 2026-12-23)

Blind, §Reviews: B1 and m1-m3 closed as IDEAL-PROTOCOL-FIX-2 says, nothing else changed. Ends "ready to merge:
branch, commit" or fix rows.

### WIFI-SWITCH-DURING-DIAL-FIX

Appended by WIFI-FIX-CODE-REVIEW (2026-12-23), its M1: `docs/queue/WIFI-FIX-CODE-REVIEW/findings.md`. *Decides:* whether a network switch that comes while the next session is being dialled keeps the page on WebTransport, as one during the session does. *Plan.* The switch's record is cleared in `adopt`, after the dial, so a `change` or `offline` during the page's first dial or a re-dial is erased and that session's silence moves the page to the WebSocket (*measured* on `downloader.test.mjs`'s fakes). Simplest first: (a) clear it in `resume()` where the old session is dropped, the same line moved (`docs/queue/WIFI-FIX-CODE-REVIEW/dial-window.diff`: the whole suite passes with it); (b) a count of switches read at each dial's start, only if (a) fails a case. What rules (a) out: a recycle (off by default) carrying a stale record into the session it swaps in, if that is shown to move a Safari stall later than one extra wait. Checked by: a test of a switch during the dial (the two probes in that directory's `probes.mjs`), mutated by putting the line back in `adopt`; `fallback-check.mjs` green on CI; no emulator rerun unless the review asks. Nothing else changes.

### WIFI-SWITCH-DURING-DIAL-FIX-REVIEW

Blind, §Reviews.

### WIFI-SWITCH-DURING-DIAL-FIX-2 (appended by WIFI-SWITCH-DURING-DIAL-FIX-REVIEW, 2026-12-23)

From `docs/queue/WIFI-SWITCH-DURING-DIAL-FIX-REVIEW/findings.md` M1 and m1; PR 766 is ready to merge without it. *Decides:*
nothing in the product: the test pins the re-dial half of the fix. *Plan.* (1) M1: one more case in
`aSwitchsSilenceKeepsWebTransport`, a switch during the session and a second during the re-dial, both sessions silent
(`docs/queue/WIFI-SWITCH-DURING-DIAL-FIX-REVIEW/redial-probe.mjs`'s shape: `quic,quic,quic,tcp`); its doc comment says
which a switch during a *failed* dial followed by a working one does (counted, as the code is). Ruled out: any change to
`downloader.js`. (2) m1: one clause in `websocket-fallback.md` §Built's 2026-12-23 correction: a dial after a closure
(`live`) carries the record too, the same bound. Checked by: the mutant that clears the record after `resume`'s `connect`
returns fails the new case and passes on `40a9057be`; the suite green; the comment budget; nothing else changes.

### WIFI-SWITCH-DURING-DIAL-FIX-2-REVIEW

Blind, §Reviews: the mutant redone, nothing else changed.

### SHAPER-DROP-COUNT (appended by WT-START-FIRST-SAMPLE, 2026-12-23)

*Found:* `docs/transport/evidence/late-quic-start.md` §16 on `claude/wt-start-window-read` (PR 744): at 300 · 40, in every
visit of every arm (today's `bbr` included), quinn sent 18–25 packets that never crossed the shaper for each drop its
netem/tbf counters report (one visit: 33 123 sent, 24 210 crossed, 360 drops), ~10–11.5 MB of ~35 MB declared lost.
*Decides:* whether the rig's drop counters count GSO sends rather than packets, so that every page quoting "drops"
from `lab/fast-link/run.mjs`'s counters (fast-link.md §7's "a median 364 a fill", sent-bytes' kernel-qdisc cell, the
"no drop at the shaper" lines) reads them right. *Plan, simplest first.* (1) Read the kernel source verbatim (netem's
and tbf's enqueue and drop accounting for a GSO skb, `tbf_segment`), against run 6's rows already on file
(`lab/wt-start-mode/rows/300-40-run-6.jsonl`: per visit quinn's `sent_packets`/`lost_packets`, the qdiscs' packets and
drops, the client's datagrams). (2) Only if (1) leaves it open: a rig change that counts packets on the server's veth
(`ip -s link`) beside the qdiscs, a page section pushed first, `300-40`, WT only, five rounds. End: what the counter
counts, at its line; if it is sends, the rig reports packets and each page that quoted a drop count is corrected in
place with the corrected number (§Rules: a retracted claim is corrected, not dropped); and whether a third of the bytes
sent twice at 300 · 40 is a cost the reader pays on a real link (theory) or only this rig's, with its fix row if the
former. Nothing on a phone or the lab host.
*Added by WT-START-FIRST-SAMPLE-REVIEW, 2026-12-23* (`docs/queue/WT-START-FIRST-SAMPLE-REVIEW/findings.md` n1, n2): recomputed from run 6's rows, the ratio is 17.8–29.7 a counted drop (median 20.8), not 18–25, and one visit (WT, round 9, plain) is above a 24-packet send; and §16's "a median 718–779 packets a visit" adds netem's and tbf's `dropped`, equal in every visit, so one count's median is 359–389.5. Both are corrected in place in §16 with the rest of this row's reading.

### SHAPER-DROP-COUNT-REVIEW

Blind, §Reviews.

### BY-HAND-REPORTS (the coordinating session, 2026-12-23)

*The owner, 2026-12-23:* the deploys done by hand use `deploy/BY-HAND.md` from now on, with telemetry in them. *Decides:*
whether the page as written gives a host that keeps its users' visit reports and shows a series in a real browser at the
release's commit. *Plan, simplest first*, on `claude/host-by-hand`: (1) `page()` renders the site with the image's own
`/etc/nginx/templates/visit-report.conf` as `VISIT_REPORT`, its log path set to one folder of the host (0700, root), and a
setting that turns it off, the page then offering telemetry nowhere (`GET /visit-report` 404). `check()` asks for the 204. The
folder is on *What lands on the host*; no undo deletes reports without a line that says to copy them first. The update and
the way back keep the log. (2) A renewed certificate: the page's two `install` lines and the restart as one certbot deploy hook
for a host that uses certbot, run once by the proof with `RENEWED_LINEAGE` set. (3) `by-hand.yml`: `NEW` is
`f893d77432e439190d79b935c7c9e20d022d752a` and `OLD` `d38be878bec8abc4a3deb817327e7824cc1a50d5`; a report with `"from":"team"`
is one line of the log after the update and after the way back, one with `"from":"automated"` is none; then
`client/viewer/check.mjs` in Chromium opens a committed series of more than one frame through the host's nginx, over
WebTransport and over the WebSocket, on the runner with nginx 1.24.0 and on the one built without HTTP/2.
Ruled out: a script or a clone left on the host. Checked by: all three runners green at the pushed commit, and the mutant with
`VISIT_REPORT=` emptied red. Runners only: nothing on the lab host (held) or a phone. In the Result: the steps' order and the
seconds without the transport, for someone who follows the page this afternoon.

### BY-HAND-REPORTS-REVIEW

Blind, §Reviews.
Also check, found while the page's steps were rehearsed on a host (12-23): (1) the rendered site keeps `alias /studies/…` for
`/series/metadata`, a folder the host does not have, so it answers 404: point it at `/srv/wt-pacs-studies/`; (2) nginx's workers
can write the report log again after it is rotated and reopened; (3) another site of the host may already listen on
`127.0.0.1:8765`, so the report's inner hop has its port as a setting. Each absent from the page is a finding.

### BY-HAND-REPORTS-FIX (appended by BY-HAND-REPORTS-REVIEW, 2026-12-23)

*Plan.* Decides: whether the by-hand page serves `/series/metadata`, keeps reports through a log reopen, and runs beside
another listener on 8765. From `docs/queue/BY-HAND-REPORTS-REVIEW/findings.md`, simplest first, on `claude/host-by-hand`:
B1 `page()` also rewrites `/studies/` to `/srv/wt-pacs-studies/`, and `check()` asks `/series/metadata` for 200;
B2 step 2's reports folder owned by nginx's worker user (read from `nginx -T`'s `user`), `0700`, *What lands* and step 2's
reason corrected, and one line on rotation (the page does none; rename, then `nginx -s reopen`); B3 a setting `INNER=8765`
written by `page()` into `HTTP_LISTEN` and the report's `proxy_pass`, and checked free at step 1; m1 the setting named
`VISIT_REPORTS` as the image names it, `0` or `1` and nothing else. Removes nothing; adds one setting. Ruled out: a
logrotate file or a script left on the host. Checked by: `by-hand.yml` green on all four runners at the pushed commit,
with one more step on the `REPORTS=1` runners: rename `visits.log`, `nginx -s reopen`, a team's report is one line of the
new file and the error log holds no `[emerg]` for it; `INNER` set to another port on one runner; a mutant per finding
(the `/studies/` rewrite removed; the folder root's again; `INNER` ignored by `proxy_pass`) red. Runners only.

### BY-HAND-REPORTS-FIX-REVIEW

Blind, §Reviews: B1 to B3, m1 and m2 closed, the mutants rerun, nothing else changed.

### BY-HAND-REPORTS-FIX-2 (appended by BY-HAND-REPORTS-FIX-REVIEW, 2026-12-23)

*Plan.* Decides: whether the by-hand proof fails when a report misses the new log after a reopen. From
`docs/queue/BY-HAND-REPORTS-FIX-REVIEW/findings.md` M1, on `claude/host-by-hand`: `reopen()` in `by-hand.yml` tests the new
file's 1 line and the renamed file's 2 as two commands on two lines, not one `&&` list (under `set -e` the first test of
an `&&` list does not stop the script). Removes the `&&`; adds nothing. `server-alone.md`'s folder-mutant sentence names the
step that turned it red, corrected in place. Checked by: `by-hand.yml` green on all four runners at the pushed commit; the
folder mutant (the reports' folder root's again) rebased onto the fix and red at the new file's count, before the
`[emerg]` grep. Runners only.

### BY-HAND-REPORTS-FIX-2-REVIEW

Blind, §Reviews: M1 closed, the folder mutant red at the count, nothing else changed.

### BY-HAND-ANY-HOST (the coordinating session, 2026-12-23; widened the same day at the owner's word)

*The owner, 2026-12-23:* a simple guide for a machine that has nothing, beside the page for a host with its own nginx.
*Decides:* whether someone with a new machine and a domain gets the viewer running from one short page, with only what runs left on
it, nothing of the product changed and nothing it does left out. *Plan, simplest first:* one page of its own, `deploy/NEW-MACHINE.md`
(a plain name; rename if a better one fits), linked from `deploy/README.md` and `deploy/BY-HAND.md`, each saying in its first lines
which machine it is for. A fresh Ubuntu with no Docker, no nginx and no certificate: Docker installed, the ports opened, the
certificate asked for, the series copied, then the server and the web image as they are, two `docker run` with the environment,
mounts and ports `deploy/compose.yml` and `compose.host.yml` give them; no nginx installed on the host. The renewal hook, the
update, the way back, the check. As few steps as it can hold, one sentence of why for each. Then a table of what the usual deploy
gives (reports, HTTP/2, renewal, the WebSocket, several series, the health checks, the way back) against both pages, one line each:
kept, or left out and why; anything left out without a reason is put back.
Ruled out: a clone, compose or a compiler on the host. Checked by: a workflow that runs the page's own blocks on a fresh runner with
Docker and nginx removed first (a test certificate stands for certbot's, and the page says so), a series opened in Chromium over
WebTransport and the WebSocket, one kept report, the update and the way back, every undo. In the Result: the count of commands.

### BY-HAND-ANY-HOST-REVIEW

Blind, §Reviews.

### BY-HAND-ANY-HOST-FIX (appended by BY-HAND-ANY-HOST-REVIEW, 2026-12-23)

*Added by the coordinating session, 12-23, found when the steps were typed into a real shell:* `apt-get install` swallows the lines
pasted after it, and `< /dev/null` does not prevent it. In both pages each install is a block of its own, with the sentence that says
to paste nothing after it until the prompt is back; where `needrestart` is installed, `NEEDRESTART_SUSPEND=1` on that command. The
proof runs blocks as a script and cannot see this: say so on the page's *What the proof ran*.

*Plan.* From `docs/queue/BY-HAND-ANY-HOST-REVIEW/findings.md` M1. *Decides:* whether an update by either page runs the
new commit under the new commit's seccomp profile, as the usual deploy does with its checkout. *Simplest first:* one line
in each page's update block, `curl -fsSL ".../$NEW/deploy/seccomp-uring.json" -o /etc/wt-pacs/seccomp-uring.json`
before the new server starts; the way back needs nothing (the old containers keep the profile they were created with,
*theory*: say so, or show it). `BY-HAND.md` on `claude/host-by-hand` first (PR 758), then that branch merged into
`claude/new-machine` and `NEW-MACHINE.md` the same (PR 769). Ruled out: a profile per commit, or any new file. With it,
m1 to m3 (two health-check flags or the sentence; "Ubuntu 24.04" named; the undo's "as it came" narrowed to what the
snapshot reads). *Checked by:* each page's proof workflow green on its branch, and once with `NEW`'s profile made to
differ from `OLD`'s in the proof (a copy served locally, or `OLD` and `NEW` chosen across `a7a6e2d02`) so the update
is shown to use `NEW`'s; the fix mutated once (the line removed: the proof fails).

### BY-HAND-ANY-HOST-FIX-REVIEW (appended by BY-HAND-ANY-HOST-REVIEW, 2026-12-23)

Blind, §Reviews: the line in both pages, the proof's run showing `NEW`'s profile used, the mutant redone, m1 to m3,
nothing else changed. Ends "ready to merge: branch, commit" for each of PR 758 and PR 769, or fix rows.

### NATIVE-NEW-CONNECTION-TRANSFER-FIX (appended by NATIVE-FIRST-VERSION-TRIAL, 2026-12-23)

*Plan.* *Decides:* whether the new connection's transfer of a whole frame, measured at 0.40–0.49 s (9 of 24 W-jump
runs) or 0.61–0.66 s (15) from the ask to the last byte where the trial's link gives `R + X(F)` = 0.32 s
(`docs/native/evidence/first-version-trial.md` §5, emulated), is a waste the product removes. The reader pays it on
every reconnect, and it is most of why the move led W-jump by three times §4's `ΔX` and why P1 failed. *Options,
simplest first:* (a) nothing: it is a new connection's window ramp (RFC 9002 §7.2), and the move or *nearby*'s depth
covers it, said with the measured ramp; (b) one server value, the initial congestion window of a new connection, set to
what quinn gives a moved path (240 000 bytes, `migration-arms-emulated.md` I2), naming what it removes; (c) why the
transfer is bimodal, if neither explains it (pacing, the stream's flow-control window, the ack frequency). *What rules
each out:* the server's congestion window, bytes in flight and pacing per round trip on the reconnect's new connection,
read from a quinn trace in a W-jump run of the trial's driver (same seed, arms interleaved), a page section pushed before
the counted run; with (b) built, W-jump and W-read rerun, 12 rounds, against the product's default, interleaved; the
fix mutated once. *Output:* the evidence page's §6 and rows on the row's branch; `docs/native/design.md`'s line moved
if the transfer changes.

*Amended 2026-12-23 by NATIVE-FIRST-VERSION-TRIAL-REVIEW* (`docs/queue/NATIVE-FIRST-VERSION-TRIAL-REVIEW/findings.md` M1):
by source, the product's server already starts **every** new connection at BBR's 240 000-byte window, the moved
path's (`series-server` defaults: `Congestion::Bbr`, no `initial_window`; quinn-proto 0.11.19 200 × 1200), and that
window is above the trial link's 200 000-byte bandwidth-delay product. So (b) as worded changes nothing: drop it, read
(c) first (start-up pacing from the 333 ms initial RTT, the receive windows, the ack rate), and correct the trial page's
§5 sentence ("a new connection's congestion window starts small …") in place. The W-jump split is 10 and 14 runs of 24,
not 9 and 15 (m2).

### NATIVE-NEW-CONNECTION-TRANSFER-FIX-REVIEW

Blind, §Reviews: the trace read against the rows, the fix against the design rules (one value, what it removes), the
rerun against its pre-registered page.

### NATIVE-NEARBY-DEPTH (appended by NATIVE-FIRST-VERSION-TRIAL, 2026-12-23)

*Plan.* *Decides:* how many frames *nearby* holds ahead in the first native version so that a frame owed when Wi-Fi is
lost is not shown late: §5's outcome of P1 refuted ("*nearby*'s depth, not the transport, is the next question"). With
one frame ahead, make-before-break showed one late in 2 of 12 W-read rounds, by up to 0.28 s
(`first-version-trial.md` §5). *Options, simplest first:* `k` = 1 if the transfer fix brings a reconnect's wait under
`P − φ` for every `φ`; `k` = 2; a depth set by the pace. *Theory first* from the trial's rows and the fix's: the
largest wait a frame owed at the switch meets against its due time at each `k`. *Then* W-read at the chosen `k` and at
`k` = 1, interleaved, 12 rounds, the trial's driver and seed, a page pushed before the counted run. *Output:* the page
and rows; `docs/native/design.md` §First version's *nearby* line moved.

### NATIVE-NEARBY-DEPTH-REVIEW

Blind, §Reviews: the derivation against the rows, the run against its page, the design line against the result.

### RELEASE-GATHER-3 (the coordinating session, 2026-12-23)

*Decides:* the commit the next deploy takes. *Plan, simplest first.* From the tip of `claude/release-v0` (`f893d7743`), merge in two
reviewed branches and nothing else: `claude/wifi-switch-during-dial-fix` at `0ce7d16f4` (PR 766, which holds PR 759: a network change
keeps the page on WebTransport) and `claude/apple-versions-floor-fix` at `9086453cb` (PR 746, which holds 743: Safari 26.0 to 26.3
opens over the WebSocket). They conflict in the line docs at least; a conflict in code is resolved so that both briefs' tests hold,
and named in the Result. Then the whole gate in CI, `image.yml`'s build of both images from the branch if a push there may start it
(else say so: PR 741 merged green and its image did not build), `wifi-loss-fallback-check` on the gathered commit, and Chromium,
Firefox and WebKit each opening a series, the last with WebTransport absent. The PR's body: what a reader sees change, in five lines.
Checked by: every check green at the pushed commit, and each branch's own mutant still caught after the merge. Not merged.

### RELEASE-GATHER-3-REVIEW

Blind, §Reviews. The two parents' diffs against the merge: nothing lost from either, nothing added beside the conflicts' answers.

### CHECK-WINDOWED-SERIES (the coordinating session, 2026-12-23)

*Found on two hosts, 12-23:* `client/viewer/check.mjs --url` fails a DBT series of 50 slices as incomplete because it expects every
frame, while the page under *nearby* brings its first window (15 slices, exact); and `?preset=whole-series` in the address changed
nothing in one run, cause not read. *Decides:* whether a deploy can be checked on the series it is for, and whether the preset in the
address works. *Plan, simplest first.* (1) Read and reproduce the preset: `--url` with `?preset=whole-series`, and `--preset
whole-series`, on a committed series wider than the window; if the page ignores an address the docs promise, that is a product fault
and gets its own fix row. (2) The check expects what the view's preset asks for: the window at the open, the whole series under
*whole series*. Ruled out: a flag that lowers what counts as complete. Checked by: one mutant (a frame of the window missing) red.

### CHECK-WINDOWED-SERIES-REVIEW

Blind, §Reviews.

### REPORTS-WITHOUT-LOOPBACK (the coordinating session, 2026-12-23)

*The owner, 2026-12-23:* a deploy by hand leaves out nothing the product does, telemetry included. *Found the same day:* the visit
report's receiver has nginx call itself at `127.0.0.1:8765` so that it reads the body it logs (`deploy/nginx/visit-report.conf`,
[ADR §4](https://github.com/dary-dc/wt-pacs/blob/claude/release-v0/docs/adr/telemetry-in-production.md)); a host whose nginx runs on
a network stack of its own may not reach that address (*not known*), and another site may hold the port. *Decides:* whether the
receiver can keep a report with no TCP connection from nginx to itself. *Plan, simplest first.* From nginx's own documentation and
source, quoted verbatim: which directives make stock nginx read a request's body into `$request_body` before the log phase. Then try, in
order, and stop at the first that holds: (1) the same hop over a unix socket (`listen unix:…`, `proxy_pass http://unix:…`), with who may
connect to it and what a stale socket file does after a crash and at a reload; (2) a way with no hop at all, from the first step's
reading, if there is one in a stock build with only `http_ssl`, `rewrite`, `proxy` and `limit_req`; (3) if neither, the host's page says so, with what
remains. Name each option's failure when the inner hop cannot be made: does nginx still start, and does the page then offer
telemetry it cannot keep? It must not. If (1) or (2) is no longer than today's, it replaces today's for every deploy (one receiver, one
port fewer); else the ADR says why both stay. `deploy/BY-HAND.md` §A host whose nginx another program manages then says what is
not "as above": this and HTTP/2 where the module is missing.
Checked by: the receiver's existing tests on the new form; a report kept, an automated one and another site's POST not kept, the body's
16 KiB limit, the rates, after a reload and after a rotation, on nginx 1.24.0, 1.28.x without HTTP/2 and mainline; the mutant with
the body left unread red. No host, no phone.

### REPORTS-WITHOUT-LOOPBACK-REVIEW

Blind, §Reviews.

### BY-HAND-NO-INNER (appended by REPORTS-WITHOUT-LOOPBACK, 2026-12-23)

*Put back 2026-12-24, 02:17 UTC:* PR 772 is in `claude/release-v0` at `8d8f81d40` (PR 782) and `image.yml` is green there; the earlier status file, blocked with no work done, is in the ledger's history. A rehearsal of the private guide on the lab host at this commit needed no changed command.

*Found:* PR 772 keeps visit reports with no hop (`proxy_pass` to an upstream with no live server, ADR §4 corrected 2026-12-23), but
`deploy/BY-HAND.md` renders the receiver from the published web image, so it keeps `INNER` and the site's plain listen on
`127.0.0.1:INNER` until an image carries the new receiver. *Decided:* the page drops `INNER`. *Plan, simplest first.* Starts only once
`claude/release-v0` holds PR 772 and `image.yml` has published the web image at that commit; else ends `blocked` saying which is
missing. Then on `claude/host-by-hand`: `INNER` and its setting line go; `page()` sets `HTTP_LISTEN="$LISTEN ssl"` and `TLS_LISTEN`
to the `$H2` and certificate lines alone, and drops the `INNER` sed; step 1's port check is 4433 alone and its name check adds
`visit_report_body`; steps 6 and §What the proof ran say one listen; §A host whose nginx another program manages says what is not
"as above": nothing for the reports (no port, no hop) and HTTP/2 where the module is missing (`H2`). `by-hand.yml`: `NEW` the image
at PR 772's merge, `inner` out of the matrix, and the ARM64 runner keeps the host's own `127.0.0.1:8765` site, now to show the
reports never reach it. Ruled out: keeping `INNER` for older images (the page names one image, `NEW`). Checked by: the proof's run
on the branch's push, all four runners green, a team's report kept on each with reports on; the mutant with `HTTP_LISTEN` still
`127.0.0.1:8765` while that port holds the host's other site shows nothing changes for the reports (no hop is made), and the
mutant with the old image's receiver red. No host, no phone.

### BY-HAND-NO-INNER-REVIEW

Blind, §Reviews.

### PR-STOP-ON-LEAVE-TRIAL (appended by EXACT-ONE-DOWNLOADER-TRIAL, 2026-12-23)

*Found:* E fails J1 against PR on every decided form (`docs/client/evidence/exact-frames-as-further-indexes.md` on
`claude/one-downloader-trial`), so U:§5's owed arm is due: PR with the exact frame's stream stopped when the reader leaves
its slice (the two-downloader advocate's). *Decides:* whether that stop takes J1 below PR's without costing the press, and at
what bytes sent for each byte needed. *Plan, simplest first.* (1) The per-ask cancel `one-connection-for-both-series.md` §3
counts, under a lab key on PR's tree: a cancel on `requestFrame`, its release in the downloader, a third outcome in
`#fetchExact`; each with a test mutated; counted in lines against PR. (2) A page pre-registered before the first counted
visit: arms PR and PR-stop interleaved (REL as reference), X and XJ, the four forms, the rig and rule of U:§5 (margin 10 % of
PR's median; rounds to 48 while wide), J1 and the bytes sent for nothing the ruled readings. (3) The verdict with its scope;
a stand-in for nothing; one container, never a phone.

### PR-STOP-ON-LEAVE-TRIAL-REVIEW

Blind, §Reviews.

### PR-STOP-ON-LEAVE-TRIAL-FIX (appended by PR-STOP-ON-LEAVE-TRIAL-REVIEW, 2026-12-23)

*Found* (`docs/queue/PR-STOP-ON-LEAVE-TRIAL-REVIEW/findings.md`, shown by its `probe-test.mjs.txt` at `ca1304563`): B1, under
`stopOnLeave` a reader who returns to a pressed slice while the slice they leave is itself being re-asked is never asked its
exact frame (`show()`'s `#askExactAhead` runs before the cancel's `#left`, which asks nothing); M1, the "never while only near"
guard's mutant survives; m1, consumer `cancel` keeping its waiter survives; m2, `#left`'s `#askedAhead` reset does nothing;
m3, m4, two wording points on the page's bytes. *Plan, simplest first.* (1) `#left` ends with `this.#askExactAhead()` and loses
its `#askedAhead` line (one line in, one out, no new flag); ruled out only if a controller test then fails: name it. (2) The
probe as a test that fails at `ca1304563`; a test that a move from 2 to 3 does not re-ask 1 (kills M1's mutant); one assert in
`consumer.test.mjs` that a cancelled index can be asked again (kills m1's); each mutated. (3) m3 and m4 corrected in place on
the page (LOSS against its own exact session; XJ's bytes as sent for each byte needed, MB after). (4) Read, and say on the page,
that the counted visits never took the changed path (one press, a jump to an unpressed slice), so no rerun; if it did, rerun
XJ on the forms it touches by the page's rule. Checked by the review's `mutants.py` rerun at the fix, all killed.

### PR-STOP-ON-LEAVE-TRIAL-FIX-REVIEW (appended by PR-STOP-ON-LEAVE-TRIAL-REVIEW, 2026-12-23)

Blind, §Reviews: B1 closed by the probe, M1 and m1 to m4 closed, `docs/queue/PR-STOP-ON-LEAVE-TRIAL-REVIEW/mutants.py` rerun at
the fix (all killed), nothing else changed. Ends "ready to merge: branch, commit" or the fix rows.

### OPENING-RUN-SENT-TWICE-FIX (appended by EXACT-ONE-DOWNLOADER-TRIAL, 2026-12-23)

*Found (measured, `claude/one-downloader-trial:lab/one-bundle/rows/count-1223.jsonl`, the release arm REL):* on LTE X the
server wrote view frame 14 (461 454 B) twice in most visits, and frames 12-14 now and then on LOSS and CLEAN: the opening
run's last frame (15) lands before 14, `fillHandlers`' `onFrame` issues the next run when `to` lands
(`client/transport/downloader.js`), `nextRun` starts at the smallest frame still wanted, 14, which is still in flight, and a
second `stream_frames` sends it again. *Decides:* whether the next run can wait for its run's frames without slowing the fill.
*Plan, simplest first.* (a) Issue the next run once no frame of the run's `from..to` is still wanted, the same one line moved
from "`to` landed" to "the run's last owed frame landed"; it removes the re-send and nothing else. (b) Exclude the running
run's frames from `nextRun`, only if (a) delays a run behind a lost frame. Checked by: a downloader test where the run's last
frame lands before an earlier one, mutated by putting the trigger back; on the rig, REL against the fix interleaved, LTE X,
12 rounds: frames written twice, bytes on the link as x sent for each byte needed, the refill end. Nothing else changes.

### OPENING-RUN-SENT-TWICE-FIX-REVIEW

Blind, §Reviews: the test mutated, the rig's rows recomputed; ends "ready to merge: branch, commit" or the fix rows.

### OPENING-RUN-SENT-TWICE-FIX-2 (appended by OPENING-RUN-SENT-TWICE-FIX-REVIEW, 2026-12-23: B1; m1)

*Found (read, `docs/queue/OPENING-RUN-SENT-TWICE-FIX-REVIEW/findings.md` B1):* `lab/next-run/README.md` builds the FIX
tree as the trial's `2f051f131` with `19cec357c`'s whole `client/transport/downloader.js`, which is `claude/release-v0`'s
downloader (184 insertions, 94 deletions against the trial's file), so REL against FIX measured two downloaders, not the
fix. *Decides:* whether the fix alone removes the re-send without slowing the refill. *Plan, simplest first.* (1) FIX tree
= `2f051f131` + `log.patch` + the fix's hunk only (`git diff 19cec357c~1 19cec357c -- client/transport/downloader.js |
git apply`, which applies cleanly); README and `fix-arm.patch`'s note say so. (2) The page corrected in place (a dated
correction under §Protocol and §Results: the 12-23 rows kept, labelled as the release's downloader with the fix against the
trial's), the rerun's protocol addition pushed before its first counted visit; REL against FIX, LTE X, 12 rounds, the same
tests and margin, rows recomputed. (3) `docs/client/design.md`'s Decided row, `docs/ARCHITECTURE.md`'s line (m2's wrap) and
the line doc carry the rerun's numbers. (4) m1: the findings' two probes as tests (a run's first frame landing last; a
second copy of a run's frame after its next run), each mutated (`owed &&` dropped; `i >= from` as `i > from`). If the rerun
still writes a frame twice under FIX, the page's third outcome holds: say so, and the code is not proposed.

### OPENING-RUN-SENT-TWICE-FIX-2-REVIEW

Blind, §Reviews: the FIX tree's downloader diffed against the trial's (the hunk only), the rows recomputed, the two tests
mutated; ends "ready to merge: branch, commit" or the fix rows.

### EXACT-ONE-DOWNLOADER-J1-TRACE (appended by EXACT-ONE-DOWNLOADER-TRIAL-REVIEW, 2026-12-23: B1; m1)

*Found (derived from the trial's rows, `docs/queue/EXACT-ONE-DOWNLOADER-TRIAL-REVIEW/findings.md` B1):* under E on DEEP18
XJ the server's window at the exact ask is 0.38 MB (≈ 0.17 s at 18 Mbit/s) and J1's asks are written within 3 ms in the
band above the exact one, yet J1 is +0.77 s over PR; the page calls the wait not traced, and CLAUDE.md §Measurement asks
the loser re-checked once for losing to its build. *Decides:* whether E lost J1 to its build or to one connection.
*Plan, simplest first.* (1) Trace, not counted: E and PR, DEEP18 XJ, 6 visits each interleaved, with the client's
last-byte and decode-start stamps for the jump's frames and the exact entry, and the server's bytes sent per stream over
time (quinn's stats or a debug line per stream finished); the wait named: path, server send order, client queue or decode.
(2) If the build's: the simplest fix under the lab key with a test mutated (and m1, a test that the exact ask takes its
band through `Media::send`, if `link.rs` is touched); then E against PR, DEEP18 and LTE XJ, by U:§5's rule as written, the
page's addition pushed before the first counted visit. (3) If the connection's: the trace into the page, the verdict
kept, the owner's paragraph naming the traced cause. One container, never a phone; a stand-in for nothing.

### EXACT-ONE-DOWNLOADER-J1-TRACE-REVIEW

Blind, §Reviews: the trace read from its rows, any rerun recomputed, any fix's test mutated; not merged.

### RELEASE-GATHER-4 (the coordinating session, 2026-12-23)

*Decides:* the commit after the next deploy's, so that fixes already reviewed do not wait one by one. *Plan, simplest first.* From
`claude/release-gather-3` at `30c3a4c3f` (PR 770, waiting for the owner), merge in, and nothing else: `claude/reports-without-loopback`
`0017a976d` (PR 772), `claude/opening-run-sent-twice` `a67b04bda` (PR 774), `claude/ws-dead-reader` `8f83250c5` (PR 779), then
`claude/ws-tunnel-dead-reader` `a17b37ca1` (PR 781), then `claude/check-windowed-series` `b60715f14` (PR 773). Known conflicts, from a scratch
merge each alone: line docs for 772 and 773; `client/transport/downloader.test.mjs` and `docs/client/design.md` for 774; `docs/WIRE.md` between
779 and 781. One that will not merge without a choice of behaviour is left out and named. The new code of 772 and 774 is judged
together with the network-switch fix: a switch during the opening run sends no frame twice. Then the gate in CI, both images built, the
viewer check on the wide series, a report kept through the compose deploy, a vanished reader's place freed on both paths.
Checked by: every check green at the pushed commit, each branch's own mutant still caught. The PR's body: what a reader sees change, in
five lines. Not merged. If PR 770 is refused, say what of this stands without it.

### RELEASE-GATHER-4-REVIEW

Blind, §Reviews. Each parent's diff against the merge: nothing lost, nothing added beside the conflicts' answers.

### CHECK-WINDOWED-SERIES-FIX (appended by RELEASE-GATHER-4, 2026-12-24)

*Found:* PR 773 (`claude/check-windowed-series` `b60715f14`) changes `client/viewer/check.mjs`'s summary to
`<name>, client <c>, <preset>: <received>/<fill> of <n> received`; `scripts/stacks_end_to_end.sh` still greps
`client ts: $n/$n received, $n exact,`, so the gate's product part is red on it (CI on `claude/release-gather-4` `b0faea90a`:
`usb_cine: not its 64 pinned frames received and exact`). Left out of RELEASE-GATHER-4 by its rule. *Decides:* what the
stacks check proves under the windowed default. *Plan, simplest first.* (1) The script reads the new line and claims the
window exact (one grep; its header and `docs/FIXTURES.md` §Stacks end to end say "the window", not "every frame"). (2) The
script runs `--preset whole-series` and claims every frame on the device, the window exact. Ruled out by: what `judge`
already enforces for each; the DBT volume's frame count against its window. On 773's tip, one commit; the mutant: the old
grep red, the new one green, a frame dropped in the window red. Checked by the gate's product part in CI on the row's branch.
Then RELEASE-GATHER-5 or a later gather takes 773 with it.

### CHECK-WINDOWED-SERIES-FIX-REVIEW

Blind, §Reviews.

### ONE-DOWNLOADER-RECOUNT (the coordinating session, 2026-12-23)

*Decides:* one downloader (E) or two with the pause (PR, and PRS, the pause with the exact transfer cancelled on leaving), the
owner's choice. EXACT-ONE-DOWNLOADER-J1-TRACE found E's late jump in how the trial was built and fixed it (`e13999f2f`): E passes J1 on
DEEP18 and LTE, but its other readings are of the build before the fix, LOSS and CLEAN are undecided, and PRS was never compared with E.
*Plan.* The trial page's protocol and margins as they are, no new rule; first, by the rows' spread, the rounds LOSS and CLEAN need to be
decided, written and pushed before the count; if that is over a day of runner time, say so and leave them named as undecided. Then REL, PR,
PRS and E interleaved on the fixed build, all of the page's readings. Bytes as sent per byte needed for each. In the Result, a table a
reader decides from: the press, the jump after it, the first picture, bytes, server CPU, and the lines of code each option adds and
removes once the pause is gone, client and server apart. Not in the release: the owner, 12-23.

### ONE-DOWNLOADER-RECOUNT-REVIEW

Blind, §Reviews.

### BBR-START-FOR-RELEASE (the coordinating session, 2026-12-23)

*Found twice the same day:* quinn-proto 0.11.19's BBR takes its unset ProbeRtt stamp for an expired one, so each new connection drops to
its smallest window at its first acknowledgements. PR 744 fixes it as `probe-rtt-clock-at-start`, for the browser (first image near 275 ms
at every open against 485 typical, on the rig, two speeds); PR 775 as `bbr-min-rtt-from-start`, for the native client. *Decides:* whether
one patch goes into the release's server, for the owner to say yes or no to. *Plan, simplest first.* (1) Read the two patches side by
side: one text that keeps what each proved, both tests on it. (2) It alone on `claude/release-v0`'s tip, nothing of either study's lab
code. (3) What it could harm, from the draft and the code: a link whose queue is already full at the start, the first min RTT sample too
high, a moved path; each with its reading. Then REL against the patch, interleaved, page and margins pushed first: the first image, the
fill, bytes as sent per byte needed, drops at the shaper, on two speeds, one of them with a shallow queue and one with loss. (4) The text for
quinn's maintainers, ready and not sent: sending it is the owner's word.
Checked by: the unpatched build fails the test. In the Result: the gain and the worst cell, one line each.

### BBR-START-FOR-RELEASE-REVIEW

Blind, §Reviews.

### BBR-START-FOR-RELEASE-FIX (found by BBR-START-FOR-RELEASE-REVIEW, 2026-12-24)

*Plan.* Appended by BBR-START-FOR-RELEASE-REVIEW (B1, `docs/queue/BBR-START-FOR-RELEASE-REVIEW/findings.md`): CI's gate on the
merge tree (`claude/release-bbr-start-for-release` 48b786e10, run 51476328867) is red in `gate (lab)`:
`server/telemetry/src/cc_trace.rs` `a_batch_writes_the_inner_window_and_mode` asserts mode `ProbeRtt` at the first batch, which
is the pause the patch removes; it now reads `Startup`. Decided: the test keeps its claim (a traced BBR writes the inner window and
its mode) and asserts `Startup`, its doc's clause "quinn's BBR enters ProbeRtt at its first batch" goes; nothing else in the crate
changes. Optional, each its own commit: m1 (the design's theory clause names Startup's overshoot starting sooner). *Checked by:*
`cargo test -p cc-classify -p server-telemetry` green; the test fails with the patch dropped from `patch_crate.sh`'s list (mutant);
the fix merged onto `claude/release-v0`'s tip and pushed to `claude/release-bbr-start-for-release`, CI's gate read on that commit,
every job green.

### BBR-START-FOR-RELEASE-FIX-REVIEW

Blind, §Reviews: CI's gate on the merge tree read, every job; the mutant redone. Ends "ready to merge: branch, commit" or fix rows.

### PATCH-APPLY-SILENT-FIX (found by BBR-START-FOR-RELEASE, 2026-12-24)

*Found (measured, 12-24):* `scripts/patch_crate.sh` applies each patch with `git -C "$src" apply`. In a build, `$src` is
cargo's `OUT_DIR` under `target/`, inside this repository's work tree, and there a patch that opens with a `diff --git`
header is skipped without a word: exit 0, the source unchanged, the server built unpatched. `--check` unpacks into
`mktemp -d`, outside the repository, so the gate's check says "applies" for the same patch. Today's four patches carry no
such header, so none is skipped; the next one written with `git diff` would be. *Decides:* nothing for the owner; a defect
with no trade-off. *Plan, simplest first.* (1) `git init -q "$src"` before the patches are applied, so `git apply` runs
at a repository's root wherever `$src` lies; it removes the trap and adds nothing to the build's output but an empty
`.git`. (2) Only if (1) cannot hold: apply with `patch -p1 --forward` and fail on any reject. *Checked by:* a test that
applies a `diff --git`-headed patch into a directory under `target/` through the script and finds it applied; it fails on
`claude/release-v0`'s script; mutated by removing the line.

### PATCH-APPLY-SILENT-FIX-REVIEW

Blind, §Reviews.

### SAFARI-DRAWS-RELEASE (the coordinating session, 2026-12-24)

*Decides:* whether the next release may go to a host that Safari readers open. RELEASE-GATHER-3's stand-in for Safari (WebKit on Linux) took
every frame and could not draw. *Plan, simplest first.* On GitHub's macOS runners, by the harness of the Safari rows already run
(`docs/queue/SAFARI-*.md`), Safari itself at each version the runners hold, opens a committed series at `claude/release-gather-4`'s tip
(PR 782), with WebTransport where that Safari has it and over the WebSocket: every frame exact and drawn, a jump, a return from another
tab. Named by version: 26.0 to 26.3 if a runner has one, else say none does. *Outcomes:* draws at every version, the release is fit for
Safari; a failure is traced to the release or to the fixture (the runners' virtual GPU) before it is called a fault. Not a phone.

### SAFARI-DRAWS-RELEASE-REVIEW

Blind, §Reviews.

### PAINTER-START-LOST (appended by SAFARI-DRAWS-RELEASE, 2026-12-24)

*Seen* (`docs/client/evidence/safari-draws-the-release.md` §4 on `claude/safari-draws-release`, run 51476198867,
`macos-15-intel`): Safari's context was lost before the first paint, and the page named its renderer "Spread syntax
requires ...iterable not be null or undefined": `start` in `client/paint/paint-worker.js` reads `MAX_VIEWPORT_DIMS` from a
context already lost, which answers null. *Decides:* nothing; the reader is told the true reason. *Plan, simplest first.*
(1) `start` names the loss as `paint` does when the context it got is already lost (`gl.isContextLost()`), the same
words, no new path; (2) only if (1) cannot hold, the limits read lazily at the first paint. The test: a stub context
whose `isContextLost()` is true and whose `getParameter` answers null; the page's error names the lost context; mutated
by removing the check. Nothing on a runner; behaviour unchanged where the context lives.

### PAINTER-START-LOST-REVIEW

Blind, §Reviews.

### PAINTER-RESTORED-LIMITS (appended by PAINTER-START-LOST-REVIEW, 2026-12-24)

*Seen* (`docs/queue/PAINTER-START-LOST-REVIEW/findings.md` M1, Node stubs, on `7145610c8` and on `claude/release-v0`): a context
lost at `start` and restored later paints every frame as "over this GPU's largest texture, 0 pixels a side": `largest` is read
once in `start`, after the loss throws, and the `webglcontextrestored` listener runs `prepare()` only. *Decides:* nothing; the
painter works again after a restore whenever it was lost. *Plan, simplest first.* (1) The limits are read in `prepare()`, which
`start` and the restore both run; `start`'s lost-context check stays before it; the line moves, nothing is added. (2) Only if (1)
cannot hold, the restore handler reads them too. The test: in `client/paint/paint-worker.test.mjs`, a stub lost at start, then
restored live, paints a small frame without error (the review's `restore-probe.mjs` is the shape); mutated by reading the limits
in `start` again. Nothing on a runner; behaviour unchanged where the context lives.

### PAINTER-RESTORED-LIMITS-REVIEW

Blind, §Reviews.

### REPORTS-IN-SERVER-DESIGN (the coordinating session, 2026-12-24)

*The owner, 2026-12-24:* nginx should serve files only, and user data be received and controlled by our server; is an endpoint of the
server's, a REST one perhaps, the right shape? *Decides:* where a visit report is received and kept. *Plan.* Nothing built. The ADR
(`docs/adr/telemetry-in-production.md` §4, §9, PR 570) judged again under this goal, from zero, each option at its best and in one frame
(what runs, what the page does, what a host must open, what is lost when the page closes, the native client, lines added and removed,
what a stranger can do to it): (1) `POST` of one report to the server's own HTTPS listener on TCP 4433, the one the WebSocket uses, its
answer 204; (2) the session's own stream, whose loss at a page closed is the reason it was refused: read again what `sendBeacon` and
`fetch` with `keepalive` promise at `pagehide` in the three engines against a stream's write; (3) nginx handing the request to the
server; (4) a receiver program of its own; (5) nginx as today (PR 772's form). For (1), read and name: whether one HTTP/1.1 library
(`hyper`, in the lock file already) can serve both the `POST` and the WebSocket's upgrade in fewer lines than two paths; the origin rule
and the admission bound the listener has; a beacon to another port of the same host (no preflight for text, the page's CSP and
isolation headers); that the page learns the address from the transport file the server writes, so a host that keeps none offers none and
the `GET` that asks goes away; validation by type in place of the regular expressions; one file a day, written by one task off the
sessions' loop; what a reader whose network lets only 443 pass loses, and how a host that wants those says so. What leaves nginx and the
entrypoint, counted. The switch, step by step, with the reports already kept untouched. Which later data would use the same door
(an exactness failure's report, `docs/adr/exactness-in-production.md` §5) and which would not. A recommendation the owner can answer yes or no.

### REPORTS-IN-SERVER-DESIGN-REVIEW

Blind, §Reviews.

### MAIN-BY-PR-BUILD (the coordinating session, 2026-12-24)

*The owner, 2026-12-24:* `main` should move by a pull request, not by a push. *Decides:* whether it can, the images included. *Plan.* The
reviewed design `docs/deploy/evidence/main-by-pr.md` (PR 578, `558d88bbf`), its option (b), as written: a job that runs when `main` moves
and, where `main`'s tree equals the release commit's whose images exist, gives those images `main`'s commit as a second name; where it
does not, it fails and says which. No image is rebuilt. The ruleset's change (a pull request required, the merge type "merge") is the
owner's click: the exact settings, one line each, in the PR's body. Shown on throwaway names, never on `main` nor on the released tags.
Checked by: equal trees copied, unequal refused, a missing image refused, each mutated.

### MAIN-BY-PR-BUILD-REVIEW

Blind, §Reviews.

### MAIN-BY-PR-CHECKS-FIX (appended by MAIN-BY-PR-BUILD-REVIEW, 2026-12-24)

*Found* (`docs/queue/MAIN-BY-PR-BUILD-REVIEW/findings.md` M1; read, and theory for a matrix leg): `scripts/gate-parts.sh` makes
`gate (lab)` and `gate (native)` only when a change touches their paths, and GitHub keeps a required check no run reports
"Pending" (its *Troubleshooting required status checks*), so PR 784's required list waits on `gate (lab)` when it is not made and
lets an unlisted `gate (native)` fail. *Plan, simplest first.* One job in `gate.yml`, `needs: [parts, gate]`, `if: always()`, failing
unless every leg's result is `success`; PR 784's item 4 names it in place of the `gate (…)` names. Nothing else in the workflow
changes. Ruled out if GitHub reports the leg-less case otherwise: then say so and only correct item 4. Checked by: the job read
on two pushes of the row's own `claude/release-*` branch (§Merges), one with a leg failed on purpose and reverted.

### MAIN-BY-PR-CHECKS-FIX-REVIEW

Blind, §Reviews.

### NATIVE-SHARED-SWITCH-PARTS (the coordinating session, 2026-12-24)

*Decides:* nothing between moving and reconnecting; it builds what both need, so that the choice costs less later.
`docs/native/evidence/switch-cases.md` (PR 762) counts seven parts both orders share: the dial, the asks owed asked again, the silence rule and
the rest it names. *Plan, simplest first.* Those seven in `client/native`, from `claude/native-nearby-depth` (PR 778, which holds the trial and
the start fix), taken from `lab/switch-client` where they are proven, no more. *nearby*'s frames held ahead as they are. What each order would
add on top, in lines, once the shared parts exist. Checked by: each part's test mutated; the trial's emulated switches run on `client/native`
itself: every frame exact, none missed, the wait against the harness's rows. No phone. Nothing in the browser's client changes.

### NATIVE-SHARED-SWITCH-PARTS-REVIEW

Blind, §Reviews.

### NATIVE-SHARED-SWITCH-PARTS-FIX (appended by NATIVE-SHARED-SWITCH-PARTS-REVIEW, 2026-12-24)

*Plan.* `docs/queue/NATIVE-SHARED-SWITCH-PARTS-REVIEW/findings.md` B1, B2, M1 to M3 and m1, on `claude/native-shared-switch-parts`
(PR 788). Simplest form for B1, M1, M2: one count of dials since a frame last arrived, raised in `redial.rs`'s `dial` itself, so a
refused dial, an accepted session that closes or stays silent and a failed bind each spend one, the sixth naming the owed asks
failed; one retry timer set from the dial's start (`redialMs` start to start); the deadline as the browser's (doubled when it ends a
dial, at most 120 s, 5 s once a session opens). It removes `failures`' separate resets and the bind's dead end; no new flag.
B2: the cause of `a_frame_slower_than_the_silence_is_no_change` failing at the tip and not at the base found and fixed, or the change
that brought it undone; tip and base interleaved, at least 8 runs each, the counts in the page. M3: the tip pushed also to a
`claude/release-*` branch so CI's gate runs on it, the run cited. m1: tests that kill the three surviving mutants. m2, n1, n2 if a
line each. Checked by: the review's `review-tests.patch` tests passing (B1, M2), each new test mutated, the trial's cells not rerun
unless the dial's path in them changes (say which). No phone.

### NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW (appended by NATIVE-SHARED-SWITCH-PARTS-REVIEW, 2026-12-24)

Blind, §Reviews: B1, B2, M1 to M3 and m1 each closed or said why not, the lab suite rerun tip and base interleaved, CI's gate read on
the tip, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### SWITCH-CLIENT-REASK-FLAKE (appended by NATIVE-SHARED-SWITCH-PARTS-FIX, 2026-12-24)

*Plan.* `lab/switch-client`'s `run::tests::the_reader_keeps_asking_on_the_old_connection_while_the_new_one_dials` fails
("run: handshake") 5 of 18 whole-suite runs at `2f8e2b6ad`, 3 of 18 at `1847dba7b`, 4 of 18 at `eac1dd580` (one cloud
container, `docs/queue/NATIVE-SHARED-SWITCH-PARTS-FIX/lab-suite-runs.tsv`). Find the cause first, as that row found the
slow-link test's (a relay dropping datagrams, `shared-switch-parts.md` §7): the test's fixture, or the client's dial under
the make-before-break arm. Simplest form: the fixture fixed if it is the fixture; a fix row of its own if the client.
Checked by: the suite 18 runs before and after, interleaved, the counts in `shared-switch-parts.md`; the fixed test
mutated against the claim it makes. Whether `cargo test -p switch-client` belongs in `scripts/gate.sh` (it is not there)
said in one line. No phone.

### SWITCH-CLIENT-REASK-FLAKE-REVIEW (appended by NATIVE-SHARED-SWITCH-PARTS-FIX, 2026-12-24)

Blind, §Reviews: the cause shown, the counts rerun interleaved, nothing else changed. Ends "ready to merge: branch,
commit" or fix rows.

### SWITCH-CLIENT-LOADED-SILENCE (appended by SWITCH-CLIENT-REASK-FLAKE, 2026-12-24)

*Plan.* `lab/switch-client`'s `run::tests::a_native_silence_dials_once_with_the_old_dropped` fails
(`count(change, silence)` 2, not 1, `run.rs:894`) 9 of 18 rounds in each arm when two whole suites run at once on one 4-CPU
cloud container, 0 of 36 alone (`docs/queue/SWITCH-CLIENT-REASK-FLAKE/reask-runs.tsv`, before `14cbe3380`, after
`223527ed5`); `a_frame_slower_than_the_silence_is_no_change` failed 3 of 72. Find the cause first: the test's 300 ms
silence against a starved runtime (the fixture), or the native client counting a second silence while it redials or
once the path is back (the client). Simplest form: the fixture made to hold under load if it is the fixture (say what it
then no longer checks); a fix row of its own if the client. Checked by: the suite 18 rounds alone and paired, before and
after interleaved, the counts in `shared-switch-parts.md` §7; the fixed test mutated against its claim. Then say in one
line whether `cargo test -p switch-client` joins `scripts/gate.sh`. No phone.
Also, from SWITCH-CLIENT-REASK-FLAKE-REVIEW: `the_native_reconnect_is_answered_what_it_owed` failed paired only, 2 of 18
before and 1 of 18 after in `reask-runs.tsv`, and 0 of 18 before and 1 of 18 after in
`docs/queue/SWITCH-CLIENT-REASK-FLAKE-REVIEW/reask-rerun.tsv`, unexplained; catch its message and say which side it is.

### SWITCH-CLIENT-LOADED-SILENCE-REVIEW (appended by SWITCH-CLIENT-REASK-FLAKE, 2026-12-24)

Blind, §Reviews: the cause shown, the counts rerun interleaved, nothing else changed. Ends "ready to merge: branch,
commit" or fix rows.

### SWITCH-CLIENT-RECONNECT-SILENCE (appended by SWITCH-CLIENT-LOADED-SILENCE-REVIEW, 2026-12-24)

*Plan.* `lab/switch-client`'s `run::tests::the_native_reconnect_is_answered_what_it_owed` fails (`run.rs:905`, `end ...
conns=3`, not 2) 4 of 36 before and 1 of 36 after in `docs/queue/SWITCH-CLIENT-LOADED-SILENCE-REVIEW/gaps-rerun.tsv` (two
suites of one arm at once, one 4-CPU cloud container): 1.3–2.8 s after conn=1's handshake a `change silence` dials a third
connection. The test dials the server directly (`Then::Force`, no relay) and runs under the lab's default `--silence-ms
300`, not the product's 3 s (`client/native/src/redial.rs` `SILENCE`). Find the cause first, from the rows the assertion
now prints: a real read gap past 300 ms on the loaded loopback (the fixture; §7.2's open client-socket drops) or the client
counting a silence it should not (the client). Simplest form: the test given the silence it does not test (the product's
3 s), saying what it then no longer checks; a fix row of its own if the client. Checked by: the review's gaps mode (the
row's `runs.py`, the reconnect test's longest wait after conn=1's handshake added as `gap.py` adds the silence test's),
18 rounds before and after interleaved, the counts in `shared-switch-parts.md` §7; the fixed test mutated against its claim
(a forced change dialling twice). Also the review's minors m1 (§7.3's RcvbufErrors range, 7 684–65 487 by `cpu-runs.tsv`)
and m2 (the row's source times) in `docs/queue/SWITCH-CLIENT-LOADED-SILENCE-REVIEW/findings.md`. No phone.

### SWITCH-CLIENT-RECONNECT-SILENCE-REVIEW (appended by SWITCH-CLIENT-LOADED-SILENCE-REVIEW, 2026-12-24)

Blind, §Reviews: the cause shown, the counts rerun interleaved, nothing else changed. Ends "ready to merge: branch,
commit" or fix rows.

### SWITCH-CLIENT-SLOW-LINK-DROPS (appended by NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW, 2026-12-24)

*Plan.* `docs/queue/NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW/findings.md` M1: `lab/switch-client`'s
`a_frame_slower_than_the_silence_is_no_change` alone still raises the kernel's UDP `RcvbufErrors` by 85–96 a run at
`14cbe3380` (450–504 before the relay's fix), and failed 1 of 12 whole-suite runs there. First find which socket drops
them (the relay's two, the client's, the server's: `ss -uam` drop counters or `SO_RXQ_OVFL` per socket). Simplest form:
the fixture fixed if it is the fixture (a larger receive buffer or a reader that never waits); a fix row of its own if
it is a product's socket. Correct `shared-switch-parts.md` §7 in place ("losing none", "0 of 18"). Checked by: the test
alone with the counter, and the whole suite 18 runs, before and after interleaved, the counts in §7; the fixed relay
mutated back. No phone.

### SWITCH-CLIENT-SLOW-LINK-DROPS-REVIEW (appended by NATIVE-SHARED-SWITCH-PARTS-FIX-REVIEW, 2026-12-24)

Blind, §Reviews: the dropping socket shown, the counts rerun interleaved, nothing else changed. Ends "ready to merge:
branch, commit" or fix rows.

### SWITCH-CLIENT-PORT-RACE (appended by SWITCH-CLIENT-RECONNECT-SILENCE, 2026-12-24)

*Plan.* `lab/switch-client`'s `a_dark_path_changes_once_per_silence` failed 2 of 180 suites run two or three at once
(`docs/queue/SWITCH-CLIENT-RECONNECT-SILENCE/gaps-runs.tsv` round 6 before, "invalid peer certificate: UnknownIssuer";
`triple-runs.tsv` round 10 after, "run: handshake ... timed out", `run.rs:708`). `run.rs` `serve` binds a probe
`UdpSocket` to port 0, drops it, and the server binds that number later, so another suite's server or relay can take it
(*derived*, not shown). Show it first: the failing run's port against the other suites' (print each `serve`'s port and
the process), or a forced collision. Simplest form, simplest first: the server bound on port 0 with its address read
back, if `series_server` gives it; the probe socket handed to the server; else a fix row naming what the server lacks.
It removes the probe. Checked by: three suites of one arm at once, 18 rounds, before and after interleaved
(`SWITCH-CLIENT-RECONNECT-SILENCE/runs.py BIN OUT 1 3`), the counts in `shared-switch-parts.md` §7.4; the fix mutated
back. No phone.

### SWITCH-CLIENT-PORT-RACE-REVIEW (appended by SWITCH-CLIENT-RECONNECT-SILENCE, 2026-12-24)

Blind, §Reviews: the race shown, the counts rerun interleaved, nothing else changed. Ends "ready to merge: branch,
commit" or fix rows.

### SERVER-BOUND-ADDRESS (appended by SWITCH-CLIENT-PORT-RACE, 2026-12-24)

*Plan.* `series_server::run_server` binds its endpoint inside and returns only when it stops, so an in-process caller
cannot bind port 0 and read the address back; `lab/switch-client`'s `run.rs` `serve` and `client/native`'s
`transport.rs` tests probe a port, drop it, and pass the number. SWITCH-CLIENT-PORT-RACE showed the race
(`docs/queue/SWITCH-CLIENT-PORT-RACE/forced.txt`: the port taken by another server, `UnknownIssuer` 3 of 3; by a plain
socket, the handshake timed out 3 of 3). Simplest form: the server bound before it serves, its address read back (one
function that binds and returns the bound endpoint's address with a future that serves, or the same split however the
code reads simplest; `main.rs` unchanged in behaviour), port 0 accepted. Removes both in-process probes. Say what
`--websocket` binds when the port is 0 (the QUIC endpoint's port, or refused). `server/tests/probe.rs` runs the server
as a child process: its probe stays unless the banner's line already names the bound port (say which). Structural:
the PR proposes it in its body (`CLAUDE.md` §Code). Checked by: server tests and gate; `lab/switch-client` and
`client/native` tests pass; a test that binds port 0 and dials the address read back, mutated (the address not
read back fails it). No phone, no lab host.

### SERVER-BOUND-ADDRESS-REVIEW (appended by SWITCH-CLIENT-PORT-RACE, 2026-12-24)

Blind, §Reviews: the form the simplest that gives the address, `main.rs`'s behaviour unchanged, every in-process probe
gone, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### SERVER-TEST-PORTS (appended by SERVER-BOUND-ADDRESS, 2026-12-24)

*Plan.* `server/src/transport/server.rs`'s test `Fixture` still takes `free_port_for_both()` and its tests wait with
`until_bound` or dial with retries (`dial`, `connect_tcp`): the race SERVER-BOUND-ADDRESS closed for the native client and
the switch-client, left there to keep that row's diff to the API. Simplest form: one test helper that calls
`BoundServer::bind` with `wt_port: 0` and returns the bound port with the spawned `serve`; the tests dial that port.
Removes `free_port`, `free_port_for_both`, `until_bound` where the server is the binder, and the dial retries whose only
cause was the port not yet bound. A test that needs a known port before the server starts (a held TCP port, the
"QUIC bound before the key was read" check) holds its own socket on port 0 and passes that port: no race, since it is
held. Checked by: server tests with each feature set the gate runs, three runs each, no new flake; the gate; one removed
retry mutated back to a sleep-free single dial to show it is no longer needed. No phone, no lab host.

### SERVER-TEST-PORTS-REVIEW (appended by SERVER-BOUND-ADDRESS, 2026-12-24)

Blind, §Reviews: every probe and port-only retry in the server's tests gone, no test's claim weakened, nothing else
changed. Ends "ready to merge: branch, commit" or fix rows.

### SWITCH-CLIENT-SLOW-LINK-LOADED (appended by SWITCH-CLIENT-PORT-RACE, 2026-12-24)

*Plan.* `lab/switch-client`'s `a_frame_slower_than_the_silence_is_no_change` counts a change where there is none
(`run.rs:955`, `count(change) == 0`) under three suites at once: 4 of 54 in
`docs/queue/SWITCH-CLIENT-PORT-RACE/show-runs.tsv` (one arm, at `9926a3b53` with a port-printing patch), 4 of 108 in
`SWITCH-CLIENT-RECONNECT-SILENCE/triple-runs.tsv`, 1 of 18 whole-suite runs in `shared-switch-parts.md` §7.2, where its
cause is "not located". Find the cause first: a read gap past the lab's 300 ms silence on a starved runtime, as §7.3
and §7.4 found for two other tests (the fixture; print the reader's longest wait between media reads as `gap.py` does),
or the stall trigger counting a silence while bytes arrive (the client). Simplest form: the fixture held under load if
it is the fixture, saying what the test then no longer checks; a fix row of its own if it is the client. Checked by:
three suites of one arm at once, 18 rounds, before and after interleaved (`SWITCH-CLIENT-RECONNECT-SILENCE/runs.py BIN
OUT 1 3`), the counts in `shared-switch-parts.md` §7.2 corrected in place; the fix mutated against the test's claim.
No phone.

### SWITCH-CLIENT-SLOW-LINK-LOADED-REVIEW (appended by SWITCH-CLIENT-PORT-RACE, 2026-12-24)

Blind, §Reviews: the cause shown, the counts rerun interleaved, nothing else changed. Ends "ready to merge: branch,
commit" or fix rows.

### RELEASE-GATHER-5 (the coordinating session, 2026-12-24)

*Decides:* whether the reviewed simplifications go in as one batch. From `claude/release-gather-4`'s tip: PR 750 (`c359e3427`, the wire's
asks trimmed), PR 751 (`e7fc1e539`, the page messages nobody reads), PR 752 (`e51f8915c`), PR 760 (`aea4cd3fa`), and the deploy pages PR 758 and
PR 769 at their tips; nothing else. A conflict that asks for a choice of behaviour leaves its branch out, named. The Result: lines and message
kinds removed, client and server apart. Checked and written as RELEASE-GATHER-4. Not merged.

### RELEASE-GATHER-5-REVIEW

Blind, §Reviews.

### VISIT-RECORDS-SWITCHES (the coordinating session, 2026-12-24)

*Decides:* reconnect first or move first, by how often each case happens: `docs/native/evidence/switch-cases.md` §2 has one 2016 study and
seven cells "not known", and names this record as what would tell. *Plan, simplest first.* In the report a user chose to send, one short
list: each end of a session or change of network with its time, its cause as the page can know it (the close's code, silence, `online`/`offline`,
the connection type's change, a return from hidden with the time away), whether a frame was owed, and the wait until the next picture. Within
the report's 16 KiB. The ADR's §8 names each field; no address, no network name. What a page cannot tell from another cause is said as such.
Checked by: the emulated drops of `viewer-across-drops` each give the right cause; each field mutated. Whether users are asked their yes again
is the owner's: say what changed in the words they agreed to.

### VISIT-RECORDS-SWITCHES-REVIEW

Blind, §Reviews.

### VISIT-RECORDS-SWITCHES-FIX (appended by VISIT-RECORDS-SWITCHES-REVIEW, 2026-12-24)

*Plan, simplest first.* From `docs/queue/VISIT-RECORDS-SWITCHES-REVIEW/findings.md`. B1: a series with an optimal-quality pair runs two
sessions and both post `ended`, so one drop is two breaks. Only the view's downloader reports its ends: drop `onEnded` from
`connectExact` in `client/view/view-worker.js` (it removes code, adds no field); ADR §8 says the exact series' session is not recorded and
why. A test that a pair's two sessions ending on one drop give one break, mutated (the exact client's `onEnded` restored must fail it);
one round of `lab/redial-after-drop`'s drops on a lossy AV1 pair series, Chrome, `removed-3s`, its rows committed, behaviour only, added
to `breaks-by-cause.md` as a dated section. m1 to m4 as the findings word them. Push the tip to a `claude/release-*` branch for CI's gate
too; if refused, quote the refusal.

### VISIT-RECORDS-SWITCHES-FIX-REVIEW

Blind, §Reviews: B1 closed (the new test fails with the exact client's `onEnded` back), the pair round's rows what the page says,
m1 to m4 handled, nothing else changed, CI's gate read where it ran. Ends "ready to merge: branch, commit" or fix rows.

### APP-CHANGE-WITH-FRAME-OWED (the coordinating session, 2026-12-24)

*Decides:* what is still owed in the app routes' frame (`docs/app/README.md`, *not known, the cheapest settlement*): every way was seen at a
network change with nothing left to fetch. *Plan.* On the Android 16 emulator, the change made while a frame is on the wire, for the ways
whose trials exist: the page kept with the port, the scheme's or loopback's part, the WebView's own HTTP/3, Compose (it stands for the ways
with no web view, one Rust session under all three). Each: the frame arrives exact, once; what the reader would see meanwhile; the bytes sent
again. Behaviour, no ranking by an emulator's times. The table's cells then moved in place. iOS: said not possible on a simulator, once.

### APP-CHANGE-WITH-FRAME-OWED-REVIEW

Blind, §Reviews.

### APP-CHANGE-WITH-FRAME-OWED-FIX (appended by APP-CHANGE-WITH-FRAME-OWED-REVIEW, 2026-12-24: M1; m1-m6)

*From* `docs/queue/APP-CHANGE-WITH-FRAME-OWED-REVIEW/findings.md`. *Decided:* text only, on `claude/app-change-frame-owed`
(PR 806); no run, no code. *Plan.* The simplest form: correct in place, a retraction where a claim goes
(`docs/adr/disk-access.md` §2's model). M1: the port's 1.000 at Wi-Fi's loss is the relay's writes into the emulator's NAT on the
runner, which a dead link would not carry; the page's §The port, its Verdict row and the line doc's mention say so, and that
what a phone's network carries after the loss is not measured (theory: bounded by the server's window and timers). m1-m6 as the
findings name them (README's Compose cell *theory*; 251-320 KiB at the change; 0.26-0.31 MB; the dialog in every shot; run
`51294237620`'s branch and path; React Native, Flutter and Compose said once, *inferred*). Ruled out: rerunning anything.
*Checked by:* each finding's place read against its rows; the comment budget and the line-doc size on a scratch merge onto
`claude/app-options`.

### APP-CHANGE-WITH-FRAME-OWED-FIX-REVIEW

Blind, §Reviews: M1 and m1-m6 closed in place against the rows, nothing else changed. Not merged.

### TRUNCATED-FRAME-OWED (appended by APP-CHANGE-WITH-FRAME-OWED, 2026-12-24)

*From* `docs/app/evidence/change-with-frame-on-wire.md` §The port on `claude/app-change-frame-owed` (PR 806): at Wi-Fi's loss,
6 of 6, the frame on the wire ended `truncated: 262136 of 1262421 bytes` when the link died, and the downloader failed it
(`client/transport/downloader.js:546`, `lost(...)` false, then `fail`) instead of owing it to the re-dial; not asked again,
the view black. *Plan.* The simplest form: a stream that ends short is the session's loss when the session goes with it, so
the frame is owed as `aDeadSessionNamesWhatItOwed` owes it; a short stream on a live session stays a failure
(`docs/CLIENTS.md` §A truncated frame is a failure, unchanged for it). Options, simplest first: (a) the catch waits on the
session's `closed` for a bound before choosing `fail`; (b) the session rejects an ask whose stream ended with the session
itself as the loss it is. Ruled out: a new wire field. Say whether the native client (`client/native`) has the same path,
from its code. *Checked by:* a downloader rig test, a stream ended short then the session closed: the frame asked again on the
next session, delivered once (mutated: the old path back fails it); the existing truncation clauses still pass; the gate; the
port's change visit rerun with `lab/app-change-frame/shell_change.sh` on the fixed tree, 6 pairs: slice 20 painted exact.

### TRUNCATED-FRAME-OWED-REVIEW

Blind, §Reviews.

### TRUNCATED-FRAME-OWED-FIX (appended by TRUNCATED-FRAME-OWED-REVIEW, 2026-12-24: B1)

*Plan.* From `docs/queue/TRUNCATED-FRAME-OWED-REVIEW/findings.md` B1: `scripts/check_links.py` fails PR 810's tree on
`docs/CLIENTS.md:359`, a backticked `docs/app/evidence/change-with-frame-on-wire.md` that is not on `claude/release-v0`.
The simplest form: the page's commit beside the path (on `claude/app-change-frame-owed`), so the checker reads it as
history; nothing else changes. Ruled out: a new `PATHS_AS_WRITTEN` entry or any change to the checker. On
`claude/truncated-frame-owed` (pulled first), pushed to PR 810. *Checked by:* `scripts/check_links.py` reports no
`docs/CLIENTS.md` line (a shallow clone's `docs/cloud-queue.md` and `docs/av1/queue.md` lines are not this change's);
the diff is that one line. A session that wrote neither the work (s3ZiR2hP) nor its review (WpXAVErv).

### TRUNCATED-FRAME-OWED-FIX-REVIEW

Blind, §Reviews: B1 closed, nothing else changed; the downloader test and the contract clause still pass.

### OLD-SESSION-CLOSED (appended by APP-CHANGE-WITH-FRAME-OWED, 2026-12-24)

*From* `docs/app/evidence/change-with-frame-on-wire.md` §Compose on `claude/app-change-frame-owed` (PR 806): with frames on
the wire, the fill exact but 1.37–1.49 bytes sent for each byte needed, the excess after Wi-Fi's return; *theory from the
code*: `sessions` (`lab/compose-app/core/src/lib.rs:333`, the same in `lab/rn-app` and `lab/flutter-app`) aborts the old
downloader 2 s after the new session asks again, never closing the old connection, which the server goes on filling.
*Plan.* The simplest form: the old connection closed (an application close) when its downloader stops, in the one loop the
three trials copy; nothing added. Confirm the cause first by the server's per-connection bytes, else stop and say what sends
them. Also say, from the rows, whether an idle session's end and re-dial every ~30 s (the plain twins) is wanted. *Checked
by:* a core test that a network word leaves one connection open after the grace (mutated: no close fails it); Compose's
change pairs rerun with `lab/app-change-frame/compose_change.sh`, 3 pairs: change ÷ twin at most 1.06; the gate.

### OLD-SESSION-CLOSED-REVIEW

Blind, §Reviews.

### IDLE-SESSION-REDIAL (appended by OLD-SESSION-CLOSED, 2026-12-24)

*From* `docs/native/evidence/old-connection-after-change.md` §Counted run, *Beside the question* (PR 813): in every plain
twin the idle session ends by QUIC's idle timeout and the trial core (`sessions`, the same loop in `lab/compose-app/core`,
`lab/rn-app/core`, `lab/flutter-app/core`) dials again at once, every 30.5 s, each new connection 10–12 datagrams, asked
nothing, ended by the server as "accept control bidi: timed out": a handshake every 30 s the server pays for a reader
who is not reading. *Plan, simplest first.* (a) After a session ends, dial again only once the want holds a frame not
held (the loop waits on `want.changed()`); (b) keep the one session with quinn's keep-alive (`TransportConfig::keep_alive_interval`
under the idle timeout) in `client/native/src/transport.rs`. Theory: (a) costs nothing idle and a handshake on the next
ask; (b) one small packet each way per interval and no handshake. Decided by the reader: the next ask's wait after 60 s
idle, (a) against (b), on the emulator interleaved, behaviour only (no time quoted as a phone's); the simpler wins a tie.
*Checked by:* a core or `native-client` test that an idle viewer makes no new connection in 3 idle timeouts (mutated:
the old loop fails it) and the next ask is answered; Compose's plain visits rerun with `.github/workflows/change-old-connection.yml`'s
`sessions.py`: no "accept control bidi: timed out" session; the gate.

### IDLE-SESSION-REDIAL-REVIEW

Blind, §Reviews.

### WINDOW-IDLE-SESSION (appended by IDLE-SESSION-REDIAL-REVIEW, 2026-12-24)

*From* `docs/queue/IDLE-SESSION-REDIAL-REVIEW/findings.md` §Outside the brief: the desktop window (`client/native/src/window.rs`)
runs `download` on one session from `dial_bounded(.., 1)` in `on_thread`, which ends the process on an error; after the server's
idle timeout `download` returns `Err("connection lost: timed out")` (measured in a scratch test), so by reading the window exits
about 30 s after its reader last asked. *Plan, simplest first.* First confirm it: a `native-client` test (window feature off if it
can be) that a viewer idle through the server's idle timeout (`--max-idle-timeout-ms 300`) is still answered on its next ask;
it fails on today's window path. Then (a) the window's downloader dials again on a session's end once the want is not empty, by
reusing `view::sessions` (from `claude/idle-session-redial`, PR 814, start from that branch) if it can take the window's cache and
asks for fewer lines than a loop of its own; (b) otherwise that loop in `window.rs`. A flag or a keep-alive is not the fix (§Rules
of this file, a fix by its design). Not confirmed: end `done` saying so, nothing changed. *Checked by:* the test, mutated to one
session it fails; the gate's native part.

### WINDOW-IDLE-SESSION-REVIEW

Blind, §Reviews.

### WANT-MESSAGE-TRIAL (the coordinating session, 2026-12-24)

*Decides:* whether the messages proposal's C (`docs/design/protocol.md`, PR 763) is as small in code as it says; the team decides the
messages, this gives them a real count in place of a derived one. *Plan, simplest first.* Under a lab key, from `claude/release-v0`'s tip: the one
`want` message, the server walking it, `request_frame` kept and always answered with the frame (`docs/design/protocol.md` as MESSAGES-COMPLETE leaves it: what the server skips is what that page says, no more); the downloader's translation into asks and runs not
used under the key. Counted: lines added, lines that would go, client and server apart. Then a jump, a turn back and a steady scroll on
two links, interleaved with today's: the wait, messages and bytes up, bytes as sent per byte needed. A page with its margins pushed before
the count. No default changes. If the owner chooses one downloader meanwhile, say in one paragraph how the exact frames sit in it.

### WANT-MESSAGE-TRIAL-REVIEW

Blind, §Reviews.

### WANT-MESSAGE-TRIAL-FIX (appended by WANT-MESSAGE-TRIAL-REVIEW, 2026-12-24)

*Decides:* whether C (the want on the wire) lost to its build: CLAUDE.md's re-check of a loser, once. From
`docs/queue/WANT-MESSAGE-TRIAL-REVIEW/findings.md`. *Plan, simplest first.* (B1) An addendum to `want-on-the-wire.md`, pushed
before its runs, with its predictions: one new arm **C+**, C with (1) the server's bytes ahead bounded by the existing lab
lever `--send-window-follows-cwnd` (or `--send-window-bytes` at one frame plus the link's BDP, whichever the addendum
argues, named before the run) and (2) the client leaving out of the want the frames whose head has arrived (the server
finishes every stream it wrote); nothing else changes, and (2) adds the fewest lines it can, counted. Arms A, C, C+, and A
under the same server lever (so C+ is not credited for the lever), interleaved by `lab/order.mjs`, RETURN and SCROLL on r40
and r150, 4 rounds (64 visits), the existing rig and fixture. Reported as the page does: x, waits, the steps over 3 s,
messages up. If C+'s x is within §7's bound (1.05 / 1.17) the verdict and plain words change to say C lost to its build; if
not, the withdrawal stands with C at its best. (M1) The page states what the rows show (bursts of 9.4–13.1 MB about every 6
steps) and gives the cause only as the rerun separates it. Minors m1–m3 in place. Checked by: `summary.py` on the new rows,
a test of `ranges`, each new line mutated, the comment budget. No default changes.

### WANT-MESSAGE-TRIAL-FIX-REVIEW (appended by WANT-MESSAGE-TRIAL-REVIEW, 2026-12-24)

Blind, §Reviews: B1 and M1 closed against the findings, the addendum pushed before its runs, the verdict recomputed from
the rows, nothing else changed. Not merged.

### SIMPLIFY-SEARCH-12-24 (the coordinating session, 2026-12-24)

*Decides:* the next simplifications of the product, by design and not by patches. *Plan.* From zero at `claude/release-gather-5`'s tip, reading the
census of the surface (PR 677) and the names' proposal (PR 688) only afterwards: each program and module in one line (what it is for, what
would break without it), then the parts that exist for a need no longer there, two mechanisms that do one job, settings no deployment sets,
messages nobody reads. Ranked by parts removed at run time first, lines second, risk third; the five best each with its design in ten
lines, its test, and what it would cost a reader. One page; nothing built.

### SIMPLIFY-SEARCH-12-24-REVIEW

Blind, §Reviews.


### CINE-LOG-ON-ASK (appended by SIMPLIFY-SEARCH-12-24, 2026-12-24)

*From* `docs/proposals/next-simplifications.md` §3 item 2 on `claude/simplify-search-1224`: `Cine.log` (`client/view/clock.js:9,34`) keeps one
object a painted frame for the whole cine, read only by the lab's `view.cine()` (`lab/viewer/levers.js:89`); derived about 6–11 MB of the
view worker's heap an hour at 30 fps, not measured. *Plan.* The simplest form: `Cine` takes `log` as an option, `null` by default, and `tick`
pushes only into an array; `view-worker.js` passes one only when the lab's cine call was asked at `play` (the door `design/api-v0.md` D2 picks,
else the existing `cine` intent). Removes the per-paint allocation from every reader's cine; adds no flag. *Checked by:* `clock.test.mjs`, 1 000
ticks with no log hold nothing and with one hold 1 000 (mutated: pushing unconditionally fails); the lab's levers page still reads its draws;
the gate; the heap of one 10-minute cine before and after, interleaved, on the gate's Chromium, quoted as a container's (behaviour, not a phone's).

### CINE-LOG-ON-ASK-REVIEW

Blind, §Reviews.

### SIMPLIFY-SEARCH-12-24-FIX (appended by SIMPLIFY-SEARCH-12-24-REVIEW, 2026-12-24)

*From* `docs/queue/SIMPLIFY-SEARCH-12-24-REVIEW/findings.md` B1, m1–m6. *Plan.* The page only; nothing built. Item 3 rewritten in one whole form, simplest first: (a) no pair
route — the `exact` service, the `pair` profile, the `EXACT_*` variables and nginx's exact locations go, the lab's `pair` mode
becomes `host` with `EVERY_SERIES=1`, `check_equivalence.sh` checks the pair through the `--root` tree; ruled out if a lab
measurement still needs a pair on two servers (name it); else (b) the service to a lab overlay with nginx's locations kept.
Every reader B1 lists named with its change; the single-series branch of `server-start.sh` left out of item 3 (a question of
its own, cited); lines recounted. m1–m6 corrected in place. *Checked by:* each new citation read at the page's commit;
`check_links.py` back to the parent's count; the line doc's size on the tree merged onto `claude/release-gather-5`.

### SIMPLIFY-SEARCH-12-24-FIX-REVIEW

Blind, §Reviews: B1 and m1–m6 closed, every citation read, nothing else changed.

### LAB-STAMPS-OUT (appended by SIMPLIFY-SEARCH-12-24-REVIEW, 2026-12-24)

*From* `docs/proposals/next-simplifications.md` §3 item 1 on `claude/simplify-search-1224`, with `docs/queue/SIMPLIFY-SEARCH-12-24-REVIEW/findings.md` m2, m3. *Plan.* The
simplest form: `downloader.js:322` goes; the downloader's existing `telemetry` reply gains `mediaReads` (read from the session
when asked) and `boot` (the record it already fills; `downloader.js:225-226`'s carriage on the first frame goes). Its readers
move to that reply: `controller.js` `ledger`, `view-worker.js:134`, `lab/viewer/levers.js:57`, `lab/downloader-cost/page.js:88`.
Removes a per-frame object and a per-frame field from every reader's downloader; adds no flag and no new door (D2's stays the
owner's). *Checked by:* `downloader.test.mjs`, a fake session's `stats()` not called per frame and frames carrying neither
field (mutated: line 322 back fails it); `controller.test.mjs` and the lab's row tests on the new source; the gate.

### LAB-STAMPS-OUT-REVIEW

Blind, §Reviews.

### TLS-READ-ONCE (appended by SIMPLIFY-SEARCH-12-24-REVIEW, 2026-12-24)

*From* `docs/proposals/next-simplifications.md` §3 item 5, with `docs/queue/SIMPLIFY-SEARCH-12-24-REVIEW/findings.md` m5. *Plan.* The simplest form: the PEM pair parsed once in
`run_server` into a chain and key; `Identity` and the WebSocket's `rustls` config built from them (`websocket.rs:102-115`'s
second parse goes); one bind fallback helper for TCP and UDP, carrying the UDP side's dual-stack flag; the banner's
`ws_user_timeout_ms=` line, `websocket::user_timeout` and `WIRE.md:432-434`'s mention go. Ruled out for the helper if the two
binds share fewer than their fallback order: then only the PEM parse and the banner line. *Checked by:* the existing user-timeout
tests pass; a new test that starts both listeners from one PEM pair and reads one fingerprint on both; a test that a bad key
path fails once with its path named (mutated: a second parse of a different path fails it); the gate.

### TLS-READ-ONCE-REVIEW

Blind, §Reviews.

### ONE-SERVER-PAIR (appended by SIMPLIFY-SEARCH-12-24-FIX-REVIEW, 2026-12-24)

*From* `docs/proposals/next-simplifications.md` §3 item 3, form (a), on `claude/simplify-search-1224` `413fb5533`, with
`docs/queue/SIMPLIFY-SEARCH-12-24-FIX-REVIEW/findings.md` n1–n3. *Plan.* The simplest form, as the page designs it: the
`exact` service, the `exact-transport` volume, the `pair` profile, the `EXACT_*` variables, the entrypoint's check and the
template's exact locations go; a pair is served by the one `--root` server under `EVERY_SERIES`; `lab/host/deploy.sh` loses
`pair` and its `up` gains `--remove-orphans`; each reader the page names changes as it says. Also: R5's nginx arm
(`lab/proposals/r5_cells.mjs:53-74`) writes the exact's `metadata.json` and `dev-transport.json` into `${T}/wt/<exact id>/`
in place of `exact-wt` (n1); the dead `${EXACT_SERIES}` substitutions in `lab/page-open/{run,list-click,list-warm,manifest-preload}.mjs`
and `lab/visit-report/check.mjs` go (n2); n3's words. Left out: `server-start.sh`'s single-series branch. Removes a
container, a port, a volume, two locations and a check; adds nothing. Ruled out if a run of R5's nginx arm cannot be made
whole by n1's two files: then stop and say why. Cross-cut: PR 795 changes the `exact` service's reports; rebase on whichever
lands first. *Checked by:* `compose_test.py` (one server service, `--websocket`; mutated: `exact` back fails it);
`check_equivalence.sh --local` and the gate's deploy-image check through the `--root` tree, the CSP naming one origin
(mutated: the template's `/wt/<id>/` location removed fails it); `runner_test.py` (`deploy.sh <commit> pair a b` exits 2);
R5's nginx arm rendered and its exact paths answered 200 (behaviour only, no time quoted); `git grep` for `EXACT_SERIES`,
`EXACT_WT`, `exact-wt` and `profile pair` empty outside dev-server's `--exact-*` and history; the gate.

### ONE-SERVER-PAIR-REVIEW

Blind, §Reviews.

### WS-CSP-PORT-443 (appended by REPORTS-IN-SERVER-DESIGN, 2026-12-24)

*Found* (derived, not run; `docs/adr/telemetry-in-production.md` §10.2 on `claude/reports-in-server`): with `WT_PORT=443`, `host-setup.sh` writes
`WT_URL=https://$DOMAIN/` and `WS_URL=wss://$DOMAIN:4433/`, and `deploy/nginx/entrypoint.sh` builds `connect-src` from `WT_URL` alone, so the
page's `?client=ws` dial to `:4433` would be refused by its CSP. *Plan.* First show it: the template's nginx with those values, the page with
`?client=ws`, the console's CSP refusal. Then the simplest form: the entrypoint adds `WS_URL`'s origin when web is given it (compose passes it),
nothing else; its `entrypoint_test.sh` case, mutated. If it is not refused, the Result says why and nothing changes.

### WS-CSP-PORT-443-REVIEW

Blind, §Reviews.

### WS-CSP-PORT-443-FIX (appended by WS-CSP-PORT-443-REVIEW, 2026-12-24)

*Plan.* `docs/queue/WS-CSP-PORT-443-REVIEW/findings.md` B1, on `claude/ws-csp-port-443` (PR 791). Decided: one `check` in
`deploy/server_start_test.sh`, beside its `compose.host.yml` server check, that the web service carries `WS_URL: "${WS_URL:-}"`;
nothing else in code. Checked by: the check fails with that line deleted from `compose.host.yml` and passes with it. m1 in the README's
sentence if it costs a clause; the line doc's line within 12 288 bytes (m2, merged-tree size step).

### WS-CSP-PORT-443-FIX-REVIEW (appended by WS-CSP-PORT-443-REVIEW, 2026-12-24)

Blind, §Reviews: B1 closed (the mutant redone), nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### REPORTS-IN-SERVER-DESIGN-FIX (appended by REPORTS-IN-SERVER-DESIGN-REVIEW, 2026-12-24)

*Plan.* `docs/queue/REPORTS-IN-SERVER-DESIGN-REVIEW/findings.md` B1 and B2, on `claude/reports-in-server` (PR 783), corrected in place;
nothing built. B1: option (3) at its best in §10.1's frame, with `UDP-PORT-REACH.md`'s H2 and H3 as the hop in host mode (what each adds
to compose, the template and ufw, as that page counts them; whether a proxying `location` meets the owner's "nginx serves files only"),
and §10.6's question restated so the owner chooses between (1) with the 443-only loss and (1) with the H2 hop, or says why H2 is not
offered. B2: the upgrade's lines counted like for like (the origin check, the WebSocket config's `MAX_FOD_LEN`, the deadline) or the
claim withdrawn; the config named as owed in §10.4 step 1. m1 to m3 if they cost a line each. Checked by: the review rereading the frame.

### REPORTS-IN-SERVER-DESIGN-FIX-REVIEW (appended by REPORTS-IN-SERVER-DESIGN-REVIEW, 2026-12-24)

Blind, §Reviews: B1 and B2 closed in place, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### WS-TUNNEL-ONE-ADDRESS (appended by REPORTS-IN-SERVER-DESIGN-FIX, 2026-12-24)

*Found* (derived, not run; `docs/adr/telemetry-in-production.md` §10.1 (3) on `claude/reports-in-server` `316903e9e`): in published mode
nginx's `/id/` tunnel dials `server:4433` itself, and `websocket.rs:116` admits `peer.ip()`, so every reader's WebSocket counts against one
address: 16 at once host-wide, and from 8 each must prove its address (`admission.rs` `crowded`). *Decides:* whether the per-address bound
holds behind the tunnel. *Plan, simplest first.* First show it: 17 WebSocket sessions through the template's nginx, the 17th refused (or
the Result says why not and nothing changes). Then the simplest form the read allows: (1) nginx sends the reader's address
(`proxy_set_header X-Real-IP $remote_addr`) and the server takes it only from a peer it is told is its proxy; (2) the tunnel's peer
exempt from the per-address bound, the 256 in all kept; name what each removes and adds, and pick by §Rules' "better by its design".
*Checked by:* the 17-session case before and after, mutated; the origin check unchanged.

### WS-TUNNEL-ONE-ADDRESS-REVIEW

Blind, §Reviews.

### WS-TUNNEL-ONE-ADDRESS-FIX (appended by WS-TUNNEL-ONE-ADDRESS-REVIEW, 2026-12-24)

*Found* (`docs/queue/WS-TUNNEL-ONE-ADDRESS-REVIEW/findings.md` on `claude/work-ledger`): PR 792 at `ef73c46ce` is ready to
merge, no blocker; merging it first does not wait on this row. m1: mutant M4 (without `--websocket-behind-proxy`, a place taken
for `X-Real-IP` as well as the socket's) survives the tests. n1: "TLS handshakes in flight are bounded by nginx's upstream
connections" (`deploy/README.md`, `admission.md` §2026-12-24) is theory, unlabelled. *Plan, simplest first.* On
`claude/ws-tunnel-one-address`: (1) one test, or the existing `a_named_reader_is_ignored_unless_behind_a_proxy` extended,
with two places in all and two dials naming one reader without the flag, both admitted (tried by the review: green on
`ef73c46ce`, red under M4); its doc comment states the claim. (2) n1's sentence labelled *theory* with the bound named
(the nginx image's default `worker_connections` per worker, two a tunnel, and the handshake deadline), in both places.
Nothing else. *Checked by:* M4 redone and killed, the other tests green, CI's gate on `claude/release-ws-tunnel-one-address`.

### WS-TUNNEL-ONE-ADDRESS-FIX-REVIEW

Blind, §Reviews.

### BBR-START-UNDER-BOUND (found by BBR-START-FOR-RELEASE, 2026-12-24)

*Found (measured, `docs/transport/evidence/bbr-clock-at-start.md` §5 on `claude/bbr-start-for-release`, run 51472440463):*
against the release, the clock-at-start patch gives the first image ~200 ms and the fill 20 % sooner on `1000-40-q10` and
`300-40-l1`, but sends 1.387× and 1.398× the bytes needed against the release's 1.275× and 1.369×: its Startup overshoots
sooner, and quinn's BBR does not leave Startup on loss. Both builds already resend a quarter to a half. *Decides:* whether
the patch goes into the release under the controller option that bounds that overshoot (`bbr-bound`, BBRv3's loss bound),
or the overshoot is the controller's question (T1) and the patch waits for it. *Plan, simplest first.* (1) No new code but
an arm's server flag: on the run branch, arms REL, FIX, REL-B and FIX-B (the two builds with `--congestion bbr-bound`),
`run.mjs` passing an arm's extra server arguments. (2) A new section of the page, pushed before the first counted run:
the same two cells, rig, seed form, readings and six tests, FIX-B against REL-B and FIX-B against REL; predictions from §5.
(3) Smoke, then the counted run; the section's verdict, the design's line, the line doc. *Checked by:* `read.py`'s tests
extended to four arms and mutated; the bound's arms' banners read `congestion=bbr-bound`. In the Result: the bytes for each
byte needed per arm and cell, one line, and the first image's gain under the bound, one line.

### BBR-START-UNDER-BOUND-REVIEW

Blind, §Reviews.

### BBR-START-UNDER-BOUND-FIX (appended by BBR-START-UNDER-BOUND-REVIEW, 2026-12-24)

*Found* (`docs/queue/BBR-START-UNDER-BOUND-REVIEW/findings.md` M1, M2): `loss_bound.rs` capped a FIX-B visit at its
4-packet floor on one lost 46-byte packet in a 1 301-byte first round, reading `in_flight` from the previous ack batch
(46 B against 196 956 B); `300-40-l1`'s losses arrive as ~11-packet bursts, not independent packets, so §8's mechanism, its
"theory refuted", its "46 packets" and the design line's "17 % slower fill at 1 % loss" are wrong or unscoped; the bytes
test's +0.026 sits in an interval of −0.17 to +0.29, so "not gone" is not shown. *Decides:* nothing about the clock patch
(it waits for T1 by §7's rule either way); whether the bound's evidence for T1 is the bound's or its code's.
*Plan, simplest first.* (1) The page and the line, no code: §8 corrected in place (`disk-access.md` §2's form) with the
review's numbers (bursts, bytes, the bytes intervals), the design line rescoped ("under ~11-packet burst loss"; bytes
undecided under the bound), the line doc. (2) The code, on `claude/bbr-bound-first-round` from `claude/release-v0`'s tip:
the simplest form that stops one small loss before a full round from capping the window, read against BBRv3's draft
(quoted verbatim in the bound's evidence page, dated): a round's loss judged only once the round carries real flight, and
`in_flight` taken where the cap is set, not one batch late; the fix names what it removes, not one more flag. A unit test
replaying the traced first round (one 46-byte loss in 1 301 B) that fails on today's code, mutated. (3) No rerun owed here:
the bound's cost under burst loss, with the fixed code, is T1's. *Checked by:* the gate on both branches; the review's
`recompute.py` and `bursts.py` reproduce the corrected numbers.

### BBR-START-UNDER-BOUND-FIX-REVIEW

Blind, §Reviews: the corrections against the rows (`bursts.py`, `recompute.py`), the test fails on the parent, the mutants
redone, nothing outside `loss_bound.rs`, the page, the design line and the line doc changed. Ends "ready to merge: branch, commit" or fix rows.

### E-LOSS-J1-TAIL-TRACE (appended by ONE-DOWNLOADER-RECOUNT, 2026-12-24)

*Decides:* whether E's J1 tail on LOSS (ONE-DOWNLOADER-RECOUNT: about a third of 48 visits at 1.4-1.8 s, the rest 0.62-0.98,
PRS's 0.67-1.12; `exact-frames-as-further-indexes.md` §The recount's result) is one connection's (the exact frame's losses
recovered on the cwnd the jump shares) or E's build (a send order, a rank), and so whether LOSS can decide E against PRS.
*Plan.* The trace of §J1 traced (`lab/one-bundle/trace.patch`), E and PRS, LOSS XJ, 12 visits each interleaved, not counted, on
`claude/pr-stop-on-leave` `3c720971d` with `log.patch`: for the tail visits against the rest, frame 48's first byte against
the exact frame's last, the losses and `congestion_events` over the jump, the send order. A build cause gets its fix, tested and
mutated, and LOSS's J1 rerun pre-registered first; a cause in one connection is written as the reason with nothing to fix.
*Correction (ONE-DOWNLOADER-RECOUNT-REVIEW, 2026-12-24 M1):* the rows give E's LOSS J1 as 29 of 48 at 0.62-0.98 s and
19 of 48 at 1.23-2.23 s (PRS 0.67-1.16 s), not a third at 1.4-1.8; split the tail at 1.2 s, and correct the page's tail
sentences and §For the owner in place (with M2 there: LOSS's press not decided, −20 [−70, +116])
(`docs/queue/ONE-DOWNLOADER-RECOUNT-REVIEW/findings.md`).

### E-LOSS-J1-TAIL-TRACE-REVIEW

Blind, §Reviews.

### E-LOSS-J1-TAIL-TRACE-FIX (appended by E-LOSS-J1-TAIL-TRACE-REVIEW, 2026-12-24)

*Decides:* nothing new; the page's text made true to its rows. From `docs/queue/E-LOSS-J1-TAIL-TRACE-REVIEW/findings.md`.
*Plan, simplest first,* on `claude/one-downloader-trial`, in place as `docs/adr/disk-access.md` §2 corrects: (B1) the tail
split at 1.2 s, E 29 of 48 at 0.62-0.98 s and 19 of 48 at 1.23-2.23 s, PRS 48 of 48 at 0.67-1.16 s, in §The recount's
result, §E's LOSS J1 tail traced's *Why* and §For the owner, and "no later on the lossy one" made "not decided" (the press
−20 [−70, +116]); (M1) the mechanism sentences (§The check's result, §The verdict): the cwnd at the exact frame's write is
already 0.44-0.98 MB in E's and ES's burst visits and PRS's view connection reaches 0.49-1.11 MB without the exact frame, so
the overshoot is the controller's on the visit's earlier transfers, and under E the exact frame's 2 MB is sent at it on the
jump's connection (theory where not read); `press.py` and `press.txt` beside the rows if quoted; (M2) PRS's loss counts
named as its view connection's, its exact connection at most 40 over the jump; m1 the heading without the row name; n1 if
one clause. `design.md`'s line only if it moves. Ruled out: any new run, any product code. Checked by: each corrected
figure recomputed from the rows; the line-doc size on the tree merged onto `claude/one-connection-trial`.

### E-LOSS-J1-TAIL-TRACE-FIX-REVIEW (appended by E-LOSS-J1-TAIL-TRACE-REVIEW, 2026-12-24)

Blind, §Reviews: B1, M1, M2 closed against the findings, each figure recomputed from the rows, nothing else changed. Ends
"ready to merge: branch, commit" or fix rows. Not merged.

### REPORTS-IN-SERVER-BUILD (the coordinating session, 2026-12-24)

*The owner said yes to PR 783's design (12-24).* *Decides:* whether the visit report's receiver moves from nginx into the server in the next release.
*Plan.* Build the design as reviewed, on `claude/release-v0`'s tip, `claude/reports-in-server`'s page merged in: the endpoint on TCP 4433, its address from the
transport file, absent = the option is never shown to the reader; one file a day; the whole report kept, nothing trimmed. The nginx pass-through on 443, for a
reader whose network lets only 443 out, is an option of the host's site file, described in the guide and off by default. nginx then only serves the page: delete
its report parts and their tests in the same branch. A reader's yes stays the only switch. *Checked by:* the design's test list, each mutated; the end-to-end
script; the lines added and removed, product and tests apart, against the design's count. No host is deployed. In the Result: what a host already running with
nginx's receiver does to change over, step by step, and that a page older than the server loses no report.

### REPORTS-IN-SERVER-BUILD-REVIEW

Blind, §Reviews.

### REPORTS-IN-SERVER-BUILD-FIX (appended by REPORTS-IN-SERVER-BUILD-REVIEW, 2026-12-24)

*Plan.* `docs/queue/REPORTS-IN-SERVER-BUILD-REVIEW/findings.md`, on `claude/reports-in-server-build` (PR 795). Decided: B1, B2, m1-m6 as
the findings word them. Simplest first: **B1** `server-start.sh` keeps reports only when asked (`${VISIT_REPORTS:-0}`; compose's `server`
the one place that asks), which removes the exact server's receiver; **B2** `lab/phone/viewer_cells_dry.sh`'s servers keep reports under
`$OUT/reports` and the check reads that folder, `--visit-reports` gone; m3 `time`'s date in place of the hand-written one, if it adds no
crate to the lock, else say so. *Checked by:* each new or changed test failing on `77ada80fa` or on a mutant, then passing; the server
tests, the deploy tests and the dry run once (or its prerequisite named where this container lacks it); `docker compose --profile pair
config` showing exact without `--reports`'s switch. Nothing else changes.

### REPORTS-IN-SERVER-BUILD-FIX-REVIEW (appended by REPORTS-IN-SERVER-BUILD-REVIEW, 2026-12-24)

Blind, §Reviews: B1, B2 and m1-m6 closed as the findings word them, the new tests failing on `77ada80fa`, the mutants redone, nothing
else changed. Ends "ready to merge: branch, commit" or fix rows.

### NEARBY-SMALL-WINDOW (the coordinating session, 2026-12-24)

*The owner, 12-24: "nearby is not working correctly"; the fault is theirs to show, and they see it with the memory held small.* *Decides:* what of
*nearby* is wrong when the window is smaller than the series, and its fix. *Known (measured, one container, the release `f893d7743` in Chromium with
`VIEW_MEMORY` in `client/view/controller.js` replaced):* at 2 MiB, 8 frames of a 64-frame ultrasound cine, a step, ten quick steps and four back each ended
with 8 frames in memory; a `g` 8 tomosynthesis series at 256 MiB holds 16 of 50, two groups, so nothing behind the reader's own group once it has crossed one.
No fault found, over few gestures. *Plan, simplest first.* (1) A lab address option for the window in frames (`lab/viewer/levers.js`, passed to the
`Controller`'s existing `budget`), so a phone can use it on a host that serves `lab/`; nothing in the product's image. (2) On the product's viewer, windows of
4, 8, 16 and 32 frames, `g` 1 and `g` 8, optimal and exact-only series: a slow scroll, a fast one, a turn, a jump by the slider, a play to the end and over the
loop, *lossless* pressed near the window's edge, a hidden tab returning, over each transport and a slow link. After each: the frames held are the ones
`wantOrder` names; none is asked twice while on its way; none let go is painted as another; none stays *coming* for ever; no wait on a frame that the order
would have had; bytes for each byte needed. (3) Read the code for what these do not reach: the store's trim against decodes in hand, the hold after a turn,
exact frames counted in the same budget, a window of fewer than two groups. Each fault gets a failing test, then the simplest fix by design in this branch, or
its own row if large. Say plainly what is as designed but may look wrong to a reader (at `g` 8, 16 frames: how many are ready ahead at each place in a group).

### NEARBY-SMALL-WINDOW-REVIEW

Blind, §Reviews.

### NEARBY-SMALL-WINDOW-FIX (appended by NEARBY-SMALL-WINDOW-REVIEW, 2026-12-24)

*From* `docs/queue/NEARBY-SMALL-WINDOW-REVIEW/findings.md` B1, M1. *Decides:* whether a want overtaken by an ack re-asks a group
in a browser, and its fix. *Plan, simplest first.* (1) A test in `client/view/window.test.mjs` where `live()` is pending (a
session resuming after a silence, the transport's connect held) while steps outrun the frames and acks land: run it on this
branch's harness. It fails: the simplest fix by design (the want set at once, only the serving waiting on the session, or the
handler's messages kept in order), mutated, and the page's *Read in the code* says it. It passes: the page says what was tried and
that no re-ask is shown in a browser's order. (2) The burst test made to fail on the harness before `a8531222d` (steps faster than
the frames land: a decode delay, a step a microtask apart), or its "fails on the old harness" corrected in place. (3) A dated
rerun section: the exact series alone over `serve.sh`'s link at 4 Mbit/s, windows 4 and 16, `ts`, twice each, pre-registered and
pushed before its first run. Ruled out if (1) needs the downloader restructured: then its own row. Checked by: the tests failing
on the parent, the mutants named, the rows recomputed.

### NEARBY-SMALL-WINDOW-FIX-REVIEW

Blind, §Reviews: the new test fails on `2ef69c294` or the page says why not; the mutants redone; the rerun's page pushed before
its rows. Ends "ready to merge: branch, commit" or fix rows.

### APP-ROUTES-JUDGED (the coordinating session, 2026-12-24)

*The owner, 12-24: are the app routes deeply investigated; can all of the current client but the transport be kept in each; which transports and which apps
are most efficient; resources, risks, maintenance, who maintains what we would use, security.* *Decides:* nothing alone: the team chooses with it. *Plan.* On
`docs/app/README.md`'s frame, one comparison with a row per route **and sub-option** (none dropped, none ranked by its label) and these columns: what of our client
is kept (files and lines, read) and what is written again; the transport it can have, and what that transport costs in CPU and memory (cite NATIVE-LOAD-RUN and its
fixture's limits; "not measured" where so); copies and thread hops from socket to screen, and what bounds decode there; what survives a network change; each
outside dependency with its licence, its maintainers, its last release, how many people commit, its security record and how fixes reach our users; what the
platform's store demands; the attack surface (a web view with a native bridge, a local scheme, certificate checks in our own stack); what breaks it (an OS update,
a WebView update) and what has to be tested each release; two code bases or one. Every claim about others cites an official source, quoted; ours cites its
page. Assume the two latest iOS versions. Then for each of the owner's questions a two-line answer, and which cells are theory. A measurement that would change a
choice and that a runner can make gets its own row; a phone's is listed for the owner.

### APP-ROUTES-JUDGED-REVIEW

Blind, §Reviews.

### APP-ROUTES-JUDGED-FIX (appended by APP-ROUTES-JUDGED-REVIEW, 2026-12-24: blockers B1–B3, m1–m6)

*Plan.* From `docs/queue/APP-ROUTES-JUDGED-REVIEW/findings.md`. Decided: `docs/app/evidence/routes-compared.md`, README's
paragraph and the line doc only; no run. Simplest first: (B1) one column in §1's or §2's table, "copies and threads,
socket to screen; what bounds decode", each cell *WA* §5's own with its label and section, no new count; (B2) §3 cites
`a5e352555` and gives the process-only ratio as the ceiling beside process + core 0's softirq, and answer 3, README's
paragraph and the owner's paragraph say both bounds (no "6–13 ×" alone); (B3) every queue-row name replaced by the page
it points to. Minors in the same commit: m1 the files counted listed or the count corrected, m2–m4 one line each, m5
the per-version OSV query added to `packages.py` and its output committed, m6 answers cut to two lines. Ruled out:
anything that rewrites *WA*. Checked by: `grep -E '\b[A-Z]{2,}(-[A-Z0-9]+)+\b'` empty of row names on the page, the
gate's line-doc, comment-budget and link steps, PR 707's body in step.

### APP-ROUTES-JUDGED-FIX-REVIEW

Blind, §Reviews: B1–B3 closed against the findings, nothing else changed, the ratios recomputed from `a5e352555` §7.

### APP-CLIENT-COST-EMULATED (appended by APP-ROUTES-JUDGED, 2026-12-24)

*Decides:* whether the page kept costs the phone enough more than no web view to weigh in `docs/app/README.md` §Open 5
(`docs/app/evidence/routes-compared.md` §3: the phone's cost is not measured for any way). *Plan.* Three arms on one
Android emulator on one GitHub Linux runner, the same visit of `dbts_a1`: the page kept over the scheme or message port
(`lab/viewer-shell`, `claude/app-trial-no-socket`), Compose with no web view (`lab/compose-app`, `claude/app-trial-compose`),
and the shipped viewer in Chrome on the emulator; the series server on the runner. Read for each visit: the total PSS of
every process the arm runs (the app's, the WebView's renderer and GPU processes, Chrome's) by `dumpsys meminfo`, at
peak and after the visit, and their processor time from `/proc/<pid>/stat`; every frame exact by its digest. Arms
interleaved in a seeded order, at least 7 rounds; quoted only as ratios between arms on that runner, never as a phone's.
Predictions (*theory*, by APP-ROUTES-JUDGED, which will not run it): PSS of the page kept at least 1.5 × Compose's, a
web view's renderer being most of it; processor time of the page kept at least 1.3 × Compose's (WASM decoders against
native ones, `docs/native/README.md` M2). Refuted if the page kept is within 1.2 × on either. If refuted, memory and
processor drop out of the family choice; if they hold, the phone's own check goes to the owner's list. The page,
decision, outcomes and predictions pushed before the first counted run; the job as this file's §Rules' CI rule says;
fixtures and limits named; misses reported.

### APP-CLIENT-COST-EMULATED-REVIEW

Blind, §Reviews.

### EXACT-IN-ITS-OWN-FILE (the coordinating session, 2026-12-24)

*The owner, 12-24: not one custom file holding optimal and exact frames. The team has already agreed on several standard containers, such as MP4 for AV1 and MXF
for HTJ2K; following the standard completely is not practical now, "but I think at least we should have separate files".* *Decides:* the form of one downloader
on the server's side. *Plan.* Start from the goal, not from the page's earlier recommendation: one session and one downloader for the reader, the exact frames in
their own file. (1) Compare, simplest first: today's two bundles opened as one series by the server (entry N + *i* is frame *i* of the exact file); the same with
names and a manifest that already say which file is which; MP4 and MXF as the stored files with an index the server reads or builds once. For each: lines on the
server and in ingest, what proves that the two files are one series (the page's pair check and digest: is there a simpler proof, for instance the source
fingerprint both already carry), deploying a series, a missing or replaced exact file, and what later changes when a file becomes standard. (2) Does anything
built or measured for E (PR 771) depend on one file? State what stands and what would be counted again. (3) Where optimal and exact are told apart in the code
today and after (file and function), and whether it can be one place; the clinical rule stays: *lossless* is shown only on a frame whose digest matched. (4)
Correct the recommendation in place, saying what it was and why it changed. If the build is small, append its row, held for the owner. The release is not changed.

### EXACT-IN-ITS-OWN-FILE-REVIEW

Blind, §Reviews.

### EXACT-IN-ITS-OWN-FILE-FIX (appended by EXACT-IN-ITS-OWN-FILE-REVIEW, 2026-12-24)

*Decides:* what one downloader with the exact frames in their own file costs against today, so the owner's call on the
held build rests on the whole count. *Plan* (`docs/queue/EXACT-IN-ITS-OWN-FILE-REVIEW/findings.md`). Docs only, on
`claude/one-downloader-design`, in `one-downloader-design.md`, nothing built or run. (1) B1: §6.1 gains a net-against-today line for
(a), (b) and (c) in §3's terms (removed: the instance's 30, `pairFetched` kept; added: E's 28 client and 31 server, then §6.1's
own), the run-time parts beside it (workers, sessions, admission places, fetches at load); §3's E column filled from it; the
page's decision answered under separate files in one sentence (simpler at run time, not in code, if the count says so); §For
the owner states the net, not only the increment over E. (2) M1: §6.1's (b) column says it needs `--root`, and under
`--series` names the exact file by (a)'s flag, with its count and what `?exact=` under `--series` does. (3) m1, m2: the
container verdict labelled *proposed* as its page labels it; (c)'s case for the AV1 view's file is the packer and the
parser, MP4's open being a tie. `design.md`'s line and the transport line doc follow if a number they carry moves.

### EXACT-IN-ITS-OWN-FILE-FIX-REVIEW

Blind, §Reviews: each count recomputed from §3 and §6.1, the `--series` case read in `server.rs`, nothing else changed.

### EXACT-OWN-FILE-BUILD (appended by EXACT-IN-ITS-OWN-FILE, 2026-12-24; the owner's yes 2026-12-24)

*Decides:* whether E read from two files, as ingest writes them, keeps E's verdict at about 28 server lines. *Plan* (the design:
`docs/client/evidence/one-downloader-design.md` §6 on `claude/one-downloader-design`, form (b)). (1) The session's URL carries the
exact series' path as `?exact=`, found as the view is; under `--series`, the same by `--exact-series PATH` only if the deploy needs
it before the tree. (2) The pipeline reads an entry `≥ N` from the exact store at `i − N` through a reader of its own; N is the
view store's frame count, replacing `--exact-from`; the planner counts N + M; a missing exact file serves the view and refuses
each ask `≥ N`. (3) The page adds `?exact=` on the dial under the lab key `oneDownloader`; nothing else in the client. (4) Tests,
each mutated: an exact ask reads the exact file; `?exact=` naming another series' file shows no frame *lossless*; a missing file
serves the view and refuses asks `≥ N`. (5) Pre-register, then run E one-bundle against E two-files interleaved on CLEAN and LOSS,
the press and the first picture, by the recount's rule; a tie is predicted (theory). Release defaults unchanged; the gate on the
branch; fixtures and limits named.

### EXACT-OWN-FILE-BUILD-REVIEW

Blind, §Reviews.

### EXACT-OWN-FILE-DIAL-FIX (appended by EXACT-OWN-FILE-BUILD, 2026-12-24)

*Plan.* *Decides:* how the page names the exact file on its dial with no fetch before it. *Found* (measured,
`exact-frames-as-further-indexes.md` §E from two files: the result, `claude/exact-own-file` `ca2ff97ff`): under `oneDownloader`
the page waits for the pair's two fetches before it dials, so E's and EF's first picture is +0.10 s behind REL on LOSS
(+104 [+93, +109] ms), where the recount's E, dialling at once, tied it. *Options, simplest first:* (a) `?exact=` carries the
view's metadata's `exactSeries` (ingest writes it as the exact file's stem beside the view, `ingest/from-parser/same.py:69`),
and the server finds it in the view's own study folder as the view is: no fetch, no new field, the `pairing` wait removed;
ruled out if `exactSeries` is not a coded UID the tree accepts under `--root`, read in ingest first. (b) ingest writes the
exact series' path beside `exactSeries` in the view's metadata: one ingest line, a second statement of the pair. (c) the dial
unchanged and the exact file named by a control message after it: a wire change. The fix names what it removes (the dial's
`await` on `pairing`) and leaves the code simpler by its design, not by a flag. Tests, each mutated: the dial leaves before
the pair's fetches settle; the exact ask still reads the exact file. Then E's first picture against REL on LOSS and CLEAN,
interleaved, the rule of §E from two files (`FIRST=REL`), pre-registered; predicted a tie (theory). Release defaults unchanged;
the gate on the branch; fixtures and limits named.

### EXACT-OWN-FILE-DIAL-FIX-REVIEW

Blind, §Reviews.

### EXACT-OWN-FILE-REDIAL-FIX (appended by EXACT-OWN-FILE-BUILD-REVIEW, 2026-12-24)

*Plan.* *Decides:* how every session of a paired view reads the exact file, not only the page's first WebTransport dial.
*Found* (`docs/queue/EXACT-OWN-FILE-BUILD-REVIEW/findings.md` B1): a re-dial takes the transport file's `wt_url`, which has
no `?exact=` (`downloader.js:871`, shown in the downloader's test world), and the WebSocket and raw QUIC sessions build the
pipeline with no exact store (`websocket.rs:172`, `server.rs:332-335`, read): each exact ask there is refused, where E as
built served it on every link. *Options, simplest first:* (a) the server pairs alone: at each session's open it reads the
view store's own `exactSeries` and finds that series in the view's study folder as the view is, so `?exact=`, its parsing
and the page's `withExact` go and every link is served; ruled out if the view's `.sbnd` header does not carry `exactSeries`
(read ingest's `pack` first) or it is not a name the tree accepts. (b) the downloader keeps the first dial's query across
`followTransportFile`, the WebSocket URL carries it, and `websocket.rs` reads it as `server.rs` does: a few client lines
and one server line; raw QUIC stays without. The fix names what it removes. Tests, each mutated: a re-dial after a lost
session still serves an ask `≥ N`; a WebSocket session of a paired view serves an ask `≥ N`. No timed run unless the dial
changes (then the first picture against REL on LOSS, interleaved, pre-registered). Release defaults unchanged; the gate on
the branch; fixtures and limits named.

### EXACT-OWN-FILE-REDIAL-FIX-REVIEW

Blind, §Reviews.

### EXACT-OWN-FILE-REDIAL-TEST (appended by EXACT-OWN-FILE-REDIAL-FIX-REVIEW, 2026-12-25)

*Plan.* *Decides:* nothing new; closes M1 of `docs/queue/EXACT-OWN-FILE-REDIAL-FIX-REVIEW/findings.md`. *Found:* the first
dial's WebSocket URL (`downloader.js:979`, `wsUrl: keepExact(cfg.wsUrl, m.url)`) has no test; its mutant `wsUrl: cfg.wsUrl`
passes. *Simplest first:* (a) one check in `aRedialKeepsTheExactFile`, its world started with a `wsUrl`, that the first dial's
WebSocket URL carries `exact=`; (b) a test of its own only if (a) would change what the existing checks see. No code change.
Mutated: the line's mutant fails the new check. The evidence's §Every session of a paired view, its Tests line, says it; the
gate on the branch.

### EXACT-OWN-FILE-REDIAL-TEST-REVIEW

Blind, §Reviews.

### MESSAGES-COMPLETE (the coordinating session, 2026-12-24)

*The owner, 12-24, of the messages proposal:* is a jump the same message as the list or better one of its own; the server must not become a way to lose a frame
("if a request is done again, it gets the frame sent again"); everything is measured and tracked in the first version; the list shown to them left out the lossless
ask. *Decides:* the messages the team is shown. *Plan.* (1) **Every message, today and proposed**, both directions, in one table each: the address's opening ask, the
list, one frame now, the exact ask, end of stream, end of session, the refusal, the frame's own header, closes and their codes; who sends it, when, its bytes, what
answers it. Read in the code, not from memory. (2) **A frame asked again is always sent again**, by any message: write the rule, and judge simplest first whether the
server should remember what it sent at all: *no memory* (the client asks for exactly what it lacks, a frame on its way is left out by the client, as today); *memory for the
reports only*; *memory that skips*, with each way a frame could end up missing (lost with its decoder, let go by the cache, cut by a reset, a reconnect) and what
repairs it. Bytes for each byte needed for each. Recommend the one with no way to lose a frame unless the numbers say its cost matters. (3) A jump: the same
message against one of its own: cases, lines, what either cannot say. (4) What is tracked in the first version, by whom, and what it answers. (5) The same table if
one downloader is chosen: the exact ask is then the one-frame ask. Amend the page in place; a summary the team can read on one screen at the top.

### MESSAGES-COMPLETE-REVIEW

Blind, §Reviews.

### MESSAGES-COMPLETE-FIX

*Plan.* From `docs/queue/MESSAGES-COMPLETE-REVIEW/findings.md` B1 and M1; docs only, amended in place. Decided: what the
page says of today's code and which memory it recommends. B1: PR 774 is in `claude/release-v0` since `f28f488eb` (in the
`8d8f81d40` the page read), so the summary's "today (read)" column, §7's table and *For the owner* give the opening at
1.002 × (measured, PR 774) as today's, name one live cause of a frame sent twice (a jump during a list) and one fix still
to merge (`fill_ended`, PR 667). M1: the recommended column is *memory for the reports only* ("no memory that changes what
is sent"), §7's table and the owner's question say so. m1 to m3 may ride along. Checked by: each changed sentence against
`git merge-base --is-ancestor f28f488eb 8d8f81d40` and PR 774's body; the recommendation unchanged; the link and line-doc
steps on the branch.

### MESSAGES-COMPLETE-FIX-REVIEW

Blind, §Reviews: B1 and M1 closed, nothing else changed; not merged.

### RECONNECT-CASES-HOW-OFTEN (the coordinating session, 2026-12-24)

*The owner, 12-24: whether a reconnect is needed, and is not rare, apart from standing in for a moved connection, "has to be investigated".* *Decides:* how much
work the reconnect deserves in the native client, and whether it comes first. Start from `switch-cases.md` and `switches-how-often.md` on `claude/switch-cases`, which
leave these **not known** for a reader; do not redo the Wi-Fi to mobile rates. *Plan.* One table, a line a case that a move cannot serve: a pause longer than the idle
timeout with the app in front; the app away longer than the system lets it run (Android and iOS, their two latest versions); a server restart, planned or a crash; an
unreachable address family; a network that blocks UDP. For each: how often in a reading hour (a range, quoted, its population and date: reading times and pauses in
radiology and image review, phone session and app-switch studies, our own deploy cadence), what the reader waits, with and without the frames around them held, and
**whether something cheaper removes the case**, a client keep-alive for the pause first, with its cost in battery and data. The visit reports already kept hold each
step and its time: say what a pause over 30 s would look like there, and give the script that counts them, tried on synthetic lines; the reports themselves are the
owner's to run it on. End with the cases ranked by seconds lost an hour, which of them the first native version must serve, and what stays unknown. No product code.

### RECONNECT-CASES-HOW-OFTEN-REVIEW

Blind, §Reviews.

### RECONNECT-CASES-HOW-OFTEN-FIX

*Plan.* From `docs/queue/RECONNECT-CASES-HOW-OFTEN-REVIEW/findings.md`. Decided: B1, corrected in place on
`claude/reconnect-cases`: [Y24] gives medians for three of four kinds (179 of 225), so the pause rate past 30 s is 2.1 to 5.2
an hour (*derived*), not 2.6 to 5.2, in the answer, §1's table, the owner's paragraph ("many", not "most") and
`docs/native/design.md` Open 2's line; the seconds-an-hour bound and the ranking unchanged. m1 to m4 ride along (the screen
lock's split of the pause, two test assertions each mutated, the populations of rank 1, the latest OS versions if cheap).
Simplest form: the sentences and two test lines; nothing else. Checked by: each changed number against [Y24]'s words; the
mutants m2 names killed; CI's gate on the branch.

### RECONNECT-CASES-HOW-OFTEN-FIX-REVIEW

Blind, §Reviews: B1 closed, m1 to m4 taken or said why not, nothing else changed; not merged.

### REPORT-ASKS-AGAIN (the coordinating session, 2026-12-24)

*The owner, 12-24: yes.* The breaks PR 798 adds (when the connection ended or changed, why, and its type) are outside the words people agreed to. *Plan.* On
`claude/visit-records-switches`, `claude/release-v0` merged in first (it now holds the reports in the server, PR 795, which conflicts in the page's telemetry, the receiver's
schema bounds and their tests). (1) The question names the new thing in plain words: when the connection broke or changed, and whether it was Wi-Fi or mobile. (2) A
new key, so a *Send* kept under the old words is asked again and sends nothing until answered; a *Don't send* stands. (3) The server's receiver takes the new schema.
(4) The ADR's open line becomes a decision, dated. *Checked by:* tests of an old *Send*, an old *Don't send* and no answer, each mutated; CI's gate. In the Result, the
words exactly as shown, for the owner to read.

### REPORT-ASKS-AGAIN-REVIEW

Blind, §Reviews.

### MEMORY-BUDGET-FROM-DEVICE (the coordinating session, 2026-12-24)

*The owner, 12-24: a fixed number for the memory of the decoded frames is wrong; it has to follow what the device has available at that moment, other applications
included, and count what we use ourselves in decoding, transport and painting.* *Decides:* the memory rule of the native client, and what of it a browser can have. A
design, no code. Start from `memory-window-by-device.md` on `claude/view-memory-by-device` (PR 801): a browser tells a page neither its free memory nor a warning; an app is
told both. *Plan.* (1) The signals on Android, iOS, Windows, macOS and Linux, each quoted from its official page: free now, this app's own limit, the warning, and what
the system does when it is ignored. (2) Our own use, by part: transport buffers, coded frames held, decoder pools, decoded frames, the painter's textures, the page and
its web view if one is kept; from the code and the rows on file, and what is not known named with its cheapest measurement. (3) The rule, simplest first: the budget at
the start, when it is read again, how it shrinks on a warning and grows back without swinging, its floor (the design asks 8 frames; a group is decoded whole) and what
happens when even the floor does not fit. (4) The browser: the least change worth making, or none. (5) The test that would refute the rule: a real device filled by other
applications. Written so a reader who knows none of this can follow it.

### MEMORY-BUDGET-FROM-DEVICE-REVIEW

Blind, §Reviews.

### MEMORY-BUDGET-FROM-DEVICE-FIX (MEMORY-BUDGET-FROM-DEVICE-REVIEW, 2026-12-24)

*Plan.* Decides: the evidence page's count of our own use, which the rule budgets against. B1 of
`docs/queue/MEMORY-BUDGET-FROM-DEVICE-REVIEW/findings.md`: (a) the AV1 path's second `Vec<i32>` (`decode.rs` `payload`, 4P per
AV1 decoder while it decodes) goes into §2's table and §3's `U` and floor; (b) the floor's sum recomputed from §2's own terms
(the review finds 374 MiB plus a coded frame, not about 340, plus 4P for one AV1 decoder); (c) coded frames K + N, not K. Then
"about 400 MiB", "a sixth", `docs/native/design.md` Open 6 and the page's §7 rechecked and moved with them. Simplest form: the
page names the copy as a waste the rule's build removes (mapped straight into `narrow`, as the HTJ2K path does), beside the
scratch in "What it removes"; no code (the native path is paused, the owner, 2026-11-15). The minors m1 to m4 may be taken in the
same commit if each is a line. Checked by recomputing every number on the page from the code at the branch tip; line doc
updated; check_links unchanged from base.

### MEMORY-BUDGET-FROM-DEVICE-FIX-REVIEW

Blind, §Reviews: B1 closed, each number recomputed, nothing else changed.

### REDIAL-FILL-ONCE (the coordinating session, 2026-12-24)

PR 799 is not adopted (the owner, 12-24), but its commit `f04c01ae3` fixes something else: steps taken while the session re-dials made the downloader issue the same
list once a waiting command, so a frame was asked up to 12 times. *Plan.* First show it on `claude/release-v0` with no other change of 799: a test that steps while a
re-dial is held, frames in groups and alone. Not shown there: write so, open no PR, end. Shown: that fix alone, or a simpler one, its test mutated; the bytes sent for
each byte needed before and after.

### REDIAL-FILL-ONCE-REVIEW

Blind, §Reviews.

### SWITCHES-HOW-OFTEN (the coordinating session, 2026-12-24)

*The owner, 12-24: how common the cases are "will determine whether it's something worth or not, and then if so whether reconnect goes first".* *Decides:* whether
moving a live connection is worth building after reconnecting, or before it. *Plan.* SWITCH-CASES-WEIGHED found one 2016 study (2.53 switches an hour, 89 Android
users). Search widely for what else is published, official or peer-reviewed first, each quoted with its population and date: Wi-Fi to cellular and back in a
session; address changes while on one network; NAT rebinding of idle UDP; how long foreground sessions last; how often a switch falls inside a transfer; what large
operators of QUIC migration or MPTCP published of its use and gain; hospital Wi-Fi roaming (does the address change between access points). Then a table by case: how
often (a range, its source), what reconnecting costs the reader there and what moving costs, what each cannot cover, so the seconds a reader would save per hour of
use, as a range with its assumptions. Say what our own visit reports could settle and what they cannot (VISIT-RECORDS-SWITCHES records it), and how many visits
would be enough. End with what value of the unknown would change the order. No code.

### SWITCHES-HOW-OFTEN-REVIEW

Blind, §Reviews.

### NEARBY-STRIP-AGAINST-DESIGN (the coordinating session, 2026-12-24)

*The owner, 12-24:* what *nearby* holds in memory, seen with `?strip=1`, does not follow what was designed. *Decides:* the window's rule at its edges and what keeps the
frames ahead decoded; its fix. *Known (measured, one run each, the release `f893d7743` in Chromium with software graphics; the strip's cells read beside the frames
`want()` names):* with 16 frames of a 64-frame ultrasound cine (`g` 1), 20 quick steps, a turn, End and Home all ended with exactly the window wanted; during a
play 2 to 4 of the 16 were owed. With a 50-frame tomosynthesis series at `g` 8 (window 15, so two groups): (a) **at the series' end** the last group is 2 frames,
so two groups are 10, not 16, and 6 far frames of an earlier place (10 to 15) stay held in their stead; (b) **a play outran the decoded frames**: at frame 19 the window held 1 to 16,
the frame shown was not held and 15 of the 16 wanted were owed, all in the device's cache; after 20 steps at 100 ms the window was 13 frames behind, right again within 1.5 s of rest;
(c) by design, **on a group's first frame nothing behind it is held**, and on its last frame only 8 are ahead: never the 3 ahead for 1 behind that the design promises. *Plan, simplest first.*
Write the rule a reader is promised (how many ready ahead and behind, at every place, `g` 1 and `g` 8), then print it beside what is held at every frame, both directions, at every window
size from 4 to the series, in a node test: each mismatch named fault or design. For (b): where the time goes (cache read, hand-over, decode, the ack, the order in which owed groups are
asked), on a machine whose decode is faster than the play; frames already behind the reader must not be decoded before those ahead. For (a) and (c): the window as the groups
that fit by **frames**, not by a count of groups; whether a group may be held in part once decoded (it is let go whole today only so that it is not fetched twice, and with the device's
cache a second fetch costs a decode, not the link). One rule for `g` 1 and `g` 8 is worth more than two. Each fault: a failing test, the simplest fix, the strip after it. NEARBY-SMALL-WINDOW runs beside this
row and owns transports, *lossless* and lost frames: read its branch, take nothing of its scope, use its window option if it is there.

### NEARBY-STRIP-AGAINST-DESIGN-REVIEW

Blind, §Reviews.

### NEARBY-PLAY-TIME (appended by NEARBY-STRIP-AGAINST-DESIGN, 2026-12-24)

*Decides:* whether a play under *nearby* that outruns the decoded frames (the owner's (b): at frame 19 the window held 1 to 16, 15 of 16 owed, all in the device's
cache) is decode-bound, so nothing in the order is to fix and the answer is the window or the decoders, or a fault in the order, the hand-over or the ack, so it
gets its fix row. *Known (derived, `docs/client/evidence/nearby-window.md` §3 on `claude/nearby-strip-design`):* in the node stand-in (no cache, no hand-over, no
paint) no step's frame went unheld and none was decoded behind the reader whenever the decoders' rate beat the play's; below it, the reader outran by the same on the
release and the fix. *Plan, simplest first.* (1) Write the page's decision, outcomes and predictions and push it before the first counted run. (2) On the product in
Chromium (the viewer, `?preset=nearby&held=15&strip=1&telemetry=1`, a 50-frame tomosynthesis series at g 8 and its g 1), every frame of the device's cache, a play at
100 and 200 ms a step, the release and this branch interleaved in a seeded order: per frame, the cache read, the hand-over, the decode, the ack, the paint, and the
order owed groups are asked, from the downloader's and the controller's own stamps. (3) First, the decode rate alone on the same machine: a cell whose decode does not beat
the play says so and times nothing past it. A fault: a failing test, the simplest fix, the strip after it.

### NEARBY-PLAY-TIME-REVIEW (appended by NEARBY-STRIP-AGAINST-DESIGN, 2026-12-24)

Blind, §Reviews.

### NEARBY-PLAY-TIME-FIX (appended by NEARBY-PLAY-TIME-REVIEW, 2026-12-24)

*Decides:* whether the release's late play at G 1 on one core at 200 ms (decode 2× the play) is the release's alone, and the
verdict's form. From `docs/queue/NEARBY-PLAY-TIME-REVIEW/findings.md`. *Plan, simplest first.* (B1) `play-outruns-decode.md`:
P3 refuted as written (row 3, release G 8 100 ms 1 core, 2 frames handed over behind the reader), the two frames named with
their group's frames still ahead, the exception stated as made after the data (`3af24714e`), outcome C declined only with the
check that their chain needed them, else its fix row. (B2) The G 1 lateness is not the queue (`wholeGroups` is the identity at
G 1 on both trees): correct the Result, the verdict, the plain words' "a sixth of a second because the release queues whole
groups", and `design.md`'s line ("no tick or step was late, release or fix") in place; then an addendum pushed before its
runs: the two cells `release g1 200 1` and `branch g1 200 1`, at least 12 runs each, seeded and interleaved, the clock's due
time against its fired time recorded (in the tap, not the product), which says whether the branch differs; a fault found
gets its fix row and review. (M1) the order owed groups are asked, from the `want`s already in the rows, and whether a
one-core run showed the owner's state, or say not read. (M2) the plain words: the owner's cause as the explanation these
runs are consistent with, and the measurement that would show it. Minors m1, m2 in place. Checked by: `summary.py` on the
rows, the comment budget, a mutant of any new count.

### NEARBY-PLAY-TIME-FIX-REVIEW (appended by NEARBY-PLAY-TIME-REVIEW, 2026-12-24)

Blind, §Reviews: B1, B2, M1, M2 closed against the findings, the addendum pushed before its runs, nothing else changed. Not merged.

### NEARBY-STRIP-AGAINST-DESIGN-FIX (appended by NEARBY-STRIP-AGAINST-DESIGN-REVIEW, 2026-12-24)

*Decides:* nothing new in the code; the verdict's form. From `docs/queue/NEARBY-STRIP-AGAINST-DESIGN-REVIEW/findings.md`. *Plan, simplest first.*
(B1) `window.test.mjs` keeps the promise written first (`30a0ae86c`'s `promised`, 3:1 at every group length, no `least` branch); the downward split in
groups the fix leaves (1 153 places at g 8 by the review's rerun) is an expected list named **design**, its count asserted, so a change in it fails;
`nearby-window.md` §1 and §2 corrected in place (what was written first, what matches, what is design), and `design.md`'s Decided line: 3:1 reading up, not
reading down in groups, its measured tie scoped to the window counted in groups (m2). (M1) `controller.test.mjs`'s g 4 scripted session: re-derive its
expectation from a compute-on-every-landing variant of the new controller, or restate its claim as recorded at the fix and its reference gone; the simpler
that is true. (m1) `windowOf`'s `toward <= 0`: drop to `toward < 0` unless a test shows the still case matters. No change to the window's behaviour beyond m1.
Checked by: the four test files, the comment budget, links, a mutant of each changed assertion.

### NEARBY-STRIP-AGAINST-DESIGN-FIX-REVIEW (appended by NEARBY-STRIP-AGAINST-DESIGN-REVIEW, 2026-12-24)

Blind, §Reviews: B1 and M1 closed against the findings, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### VIEW-MEMORY-BY-DEVICE (the coordinating session, 2026-12-24)

*The owner, 12-24:* why is the window's memory fixed at 256 MiB, and not dynamic, by what is available and all else that runs, other apps in the background and our own work, which
can get heavy; is there an investigation, is there data? *Known:* the number is **assumed**, not measured (`docs/client/evidence/what-a-view-asks-for.md`, *M, the budget*); `navigator.deviceMemory` was named
as an input and never built; that page says a frame let go is freed only at a collection, so the tab's real memory was not bounded by it: check whether that still holds. *Decides:* fixed, fixed by device
class, or adapting while it runs, in the browser and in an app. *Plan.* (1) **What can be known**, official sources quoted, per browser (Chrome on a computer and Android, Safari on the two latest iOS versions, Firefox): the device's
memory; memory free now; a pressure signal; a tab's own use; what the browser does to a tab over its limit, and what the page can see before and after. The same for an app: iOS's
available memory and its warning, Android's trim levels, a web view inside an app. (2) **Where our memory goes**, counted on the product: decoded frames, frames in decode, the decoders'
WASM heaps, the GPU's copies, the cache's buffers, one downloader against two; at rest, in a play, after a jump; so that the budget is the whole tab's and not only the store's. (3) **Data**:
the product in Chromium under memory limits of 512 MiB, 1, 2 and 4 GiB with a load beside it, windows of 64 MiB to 1 GiB, the largest tomosynthesis series: the tab's real memory, a failure and what the reader sees, and the wait on a scroll and a
jump at each window, so what more memory buys is known (the coded frames are already on the device: how much is a decoded frame worth against decoding it in time?). A container's limit is not a phone's: say so, and write
the shortest phone check, on several series, for the owner. (4) Forms, simplest first: the constant; by device class; shrink when an allocation fails, when the tab is hidden or when the system warns, grow back slowly. For each:
lines, what it cannot see, how it can go wrong (a window that shrinks and grows in turn). (5) What a visit's report should add so real devices answer it. A recommendation; a build only as an appended row.

### VIEW-MEMORY-BY-DEVICE-REVIEW

Blind, §Reviews.

### VIEW-MEMORY-REPORT (appended by VIEW-MEMORY-BY-DEVICE, 2026-12-24)

*Plan.* Decides nothing; makes real devices answer `docs/client/evidence/memory-window-by-device.md` (on `claude/view-memory-by-device`) §5. Add to
the load report: `navigator.deviceMemory` where offered, the memory window in frames and MiB, a decoded frame's bytes, `document.wasDiscarded`, and on
Chrome at the load's end `measureUserAgentSpecificMemory()`'s total. Simplest form: fields read where the report is assembled, no new module, nothing
stored. **Not** the `sessionStorage` flag of §5: the owner's choice against "no stored identifier". A test per field, each mutated; the report's page
(`what-a-load-report-sends.md`) lists them. If the review of VIEW-MEMORY-BY-DEVICE finds the fields wrong, follow it.

### VIEW-MEMORY-REPORT-REVIEW

Blind, §Reviews.

### RELEASE-GATHER-6 (the coordinating session, 2026-12-24)

*Decides:* the next batch, for one word from the owner. From `claude/release-gather-5`'s reviewed tip (or `claude/release-v0`'s if that is merged): every branch whose review ended "ready to merge" since 12-24 02:00 UTC with base
`claude/release-v0`, smallest first. **Left out, named with why:** anything that waits for a choice by the owner (one downloader, the BBR start patch, the messages trial, the Safari hand-off, the network-change work), anything with a finding
open. A conflict that asks for a choice of behaviour leaves its branch out. Then the whole gate, the viewer check over both transports, and bytes for each byte needed against the release. The PR's body is a table: what a reader or a host notices, lines out and in. Not merged.

### RELEASE-GATHER-6-REVIEW

Blind, §Reviews.

### GATHER-6-LEFT-OUT (appended by RELEASE-GATHER-6, 2026-12-24)

*Found:* four branches reviewed "ready to merge" conflict with `claude/release-gather-6` (PR 816) in code, so RELEASE-GATHER-6 left them out (its Result): 805's
telemetry fields `mediaReads`, `boot` against 751's `resumedAt`, `recycledAt` in `consumer.js`, `downloader.js`, `controller.js`, their tests and
`lab/downloader-cost/page.js`; 798's report fields against 807's (both call it schema 5); 795 in 19 files against 811, 791, 807, 804; 799's
`decodedCount` renamed `windowOf`, which 802's new tests call. *Decides:* whether each can follow PR 816 as reviewed. *Plan, simplest first.* For each,
in its own branch, `claude/release-gather-6` merged in (no rebase, no force-push), both sides kept: the union of fields; one schema number for 798 and 807's
fields together, the next one; 795's report receiver with 811's single server; 802's tests on `windowOf`. A conflict that asks a choice of behaviour stops that
branch, named. *Checked by:* each branch's own tests and its review's mutants redone on the merged tree; CI's gate at each tip. Then a later gather takes them.

### NEARBY-WINDOW-ON-GATHER-6 (appended by GATHER-6-LEFT-OUT, 2026-12-24)

*Found* (GATHER-6-LEFT-OUT): `claude/release-gather-6` `f177083f8` merged into `claude/nearby-strip-design` `abd422761` conflicts in text only (the
import line of `controller.test.mjs`: the union `decodedBytes, memoryWindow, openingWant, wantOrder, windowOf`; design.md's *nearby* row; `client.md`),
but on the merged tree `client/view/window.test.mjs` fails twice, each side alone green. (1) 802's "a want held by a re-dial asks no acknowledged
frame again", W = 16: frame 24 on the wire 12 times. Read with a probe: `connect()` in `downloader.js` runs `if (!opening) issueFill()` once for each
command that waited on the dial, so 12 wants held by one dial with no run riding it issue 24–27 twelve times, each ending the last; 799's want ending
at its last index (`wholeGroups(…, true)`) is what leaves the dial without a run. Moved inside the shared `dialling` promise, that test passes (tried,
not committed). (2) 799's census (the file's last test, "g 8 split" 1153 places) also finds g 1 split 2670, g 1 not-here 742, g 1 strays 640, g 8
not-here 813, g 8 strays 727 places, with or without (1)'s change: the census was counted on the harness before 802's (each message its own task)
and before its want set before the wait. *Decides:* whether 799's window in frames holds on the release's downloader. *Plan, simplest first.* Merge
`claude/release-gather-6` in (no rebase, no force-push), the import union; fix (1) so a dial issues its fill once (what it removes: the per-caller
issue); then rerun the census on the merged tree and name each new place's cause: the harness's message timing, so the expectation changes with
the reason in the test's doc comment; or behaviour, so its fix in the simplest form, or a stop named for the owner. *Checked by:* window, controller,
presets, view and downloader tests; 802's and 799's reviews' mutants redone; (1)'s test fails before the fix (as found); CI's gate on a
`claude/release-*` mirror of the tip (the gate runs on push only there).

### NEARBY-WINDOW-ON-GATHER-6-REVIEW

Blind, §Reviews.

### REPORTS-BEHIND-TUNNEL (appended by GATHER-6-LEFT-OUT, 2026-12-24)

*Found* (GATHER-6-LEFT-OUT): merged into `claude/reports-in-server-build` `b2fd25117`, 19 files conflict. `server.rs`'s are fields only (both kept:
`reports`, `websocket_behind_proxy`), but `websocket.rs` asks a choice. 816 (#792) has nginx tunnel every WebSocket on 443 to the server's listener,
which takes a reader's admission place at the upgrade by `X-Real-IP` (`--websocket-behind-proxy`); 795 serves that listener on hyper, takes reports
there with a rate per TCP peer, and removes nginx's receiver. Merged as is, behind the tunnel every report counts as nginx's one address (the flaw #792
fixed for admission), and neither side says whether the page's `reports_url` goes through the tunnel or to 4433. *Decides:* where a report is received
under the tunnel. *Plan, simplest first.* (a) The report rides the tunnel as the WebSocket does: under `--websocket-behind-proxy` the report's rate
counts `X-Real-IP` (a report naming none refused 400, as a dial is), `reports_url` on the page's own origin; one address rule for both. (b) Reports
straight to 4433: ruled out where only nginx reaches 4433, #792's condition. Merge `claude/release-gather-6` in (no rebase, no force-push), both sides
kept elsewhere (compose without `exact` per 811, the entrypoint tests, the gate's lists, the docs). A choice past (a) stops for the owner, named.
*Checked by:* `cargo test -p series-server`, 795's report tests and one new (behind the proxy, two readers' reports counted apart; fails before);
795's review's mutants redone where the merge touched; the deploy tests; CI's gate on a `claude/release-*` mirror of the tip.

### REPORTS-BEHIND-TUNNEL-REVIEW

Blind, §Reviews.

### BY-HAND-REPORTS-IN-SERVER (appended by REPORTS-BEHIND-TUNNEL, 2026-12-24)

*Found* (REPORTS-BEHIND-TUNNEL): `deploy/BY-HAND.md` (PR 758) renders the web image's `deploy/nginx/visit-report.conf` into the host's
nginx site and checks `GET /visit-report` 204; PR 795 removed that file, the `GET` and the dev host's receiver, so on the merged tree
(`claude/reports-in-server-build` `8c14ea0d5`) the page's steps 5 to 7 and `.github/workflows/by-hand.yml`'s report checks fail, and
`docs/design/deploy-from-zero/server-alone.md` describes the removed receiver. *Decides:* where a by-hand host keeps reports. *Plan,
simplest first.* (a) As compose does: the server container runs with `VISIT_REPORTS` and a host folder at `/reports`
(`server-start.sh` passes `--reports` and names `reports_url` where the certificate is supplied); the site keeps no receiver, its `INNER`
hop, `visits.log` and the reports' worker-user folder go; the page's check posts to the URL the transport file names. (b) Keep nginx's
receiver on by-hand hosts only: ruled out, two receivers with two rules for one report (the owner's §10 choice). The site tunnels
`/id/` only if the page already does; if it does, the server runs `--websocket-behind-proxy` only where its TCP is not reachable
directly. *Checked by:* `by-hand.yml` on both runners on the row's branch (a `claude/release-*` mirror if it runs only there), the
mutant: a server started without `--reports` fails the report check.

### BY-HAND-REPORTS-IN-SERVER-REVIEW

Blind, §Reviews.

### BY-HAND-REPORTS-IN-SERVER-FIX (appended by BY-HAND-REPORTS-IN-SERVER-REVIEW, 2026-12-24)

*Found* (B1, `docs/queue/BY-HAND-REPORTS-IN-SERVER-REVIEW/findings.md`): PR 818 merged onto `claude/reports-in-server-build` `6280cb2bf`
(`7876a9ae2`, pushed to `claude/release-by-hand-reports-review`) is red in CI's gate (run 51595189866, `gate (product)`):
`scripts/check_links.py` "PATH docs/design/deploy-from-zero/server-alone.md:230: `deploy/nginx/visit-report.conf`", a removed file
named on a line with no commit or removal word (`HISTORICAL` in that script). *Decides:* whether 818 can merge. *Plan, simplest first.*
On that line, say the file was removed (e.g. "which the image no longer holds (removed by PR 795)"), so the checker reads it as history;
nothing else. Ruled out: a change to the checker. *Checked by:* `python3 scripts/check_links.py` on the merge onto the build's tip
reports no line of `server-alone.md`; CI's gate green on a `claude/release-*` mirror of that merge. What it gives a reader: nil; the gate
green. The run's results stand (no page or workflow line changes).

### TO-DECIDE-12-24 (the coordinating session, 2026-12-24)

One page for the owner to review, accept and continue: `docs/queue/TO-DECIDE-12-24.md`. Read every status file changed since 12-24 02:00 UTC. In plain words, most useful first, at most two screens: **(1) decisions**, each with
what it changes for a reader or for us, the numbers with their limits, the recommendation and its cost, the full address of its PR, and the words that say yes; **(2) done and needing nothing**, a line each; **(3) blocked or
still running**, a line each with why. What disagrees between two rows is said. No new claim, nothing about hosts, people or dates of meetings. No review row.

### VISIT-RECORDS-MACOS-BUILD (appended by GATHER-6-LEFT-OUT-REVIEW, 2026-12-24)

*Found* (GATHER-6-LEFT-OUT-REVIEW, B1): on `claude/visit-records-switches` `7a282b7b8` (816 merged in), `python3 lab/safari-session/macos_build.py` exits 1:
"the code to replace is not in …/server/src/transport/websocket.rs once: SockRef::from(listener).tcp_user_timeout().ok().flatten()". 798's `9051a7608`
added two `websocket.rs` swaps; 816 (#792, `9fb71d88b`) removed `user_timeout()`, the second swap's target, and the merge kept the swap without a conflict. So
the branch's own `breaks-pair-drop` workflow fails at its build step (run 51563505106, macOS job, before any row), and every macOS lab job on the tree
would. On the parent `11a9709bf` it exits 0 ("4 Linux-only calls replaced"); on the merge with that one swap dropped, 0 ("3 … replaced"), tried, not
committed. The gate does not run this script, so CI's gate is green there. *Decides:* whether 798 can follow 816 as reviewed. *Plan, simplest first.* Drop the
stale swap (what it removes: a swap with no target); in `docs/transport/evidence/safari-session.md` §The server on macOS, say that the job also replaces
the listener's `TCP_USER_TIMEOUT` call, where it says nothing in `server/src/transport/` changes. Nothing else. *Checked by:* the script exits 0 on the
tip and leaves only the swapped lines changed (`git diff --stat`); the branch's `breaks-pair-drop` run on the push gets past its build step (behaviour only,
no row from it quoted); 798's tests and the eight killed mutants of GATHER-6-LEFT-OUT-REVIEW; CI's gate on the `claude/release-g6-left-out-798` mirror.
What it gives a reader: nil; the lab's macOS jobs build again on 816's tree (816's own `macos_build.py` lacks the `TCP_USER_TIMEOUT` swap that 798 brings).

### VISIT-RECORDS-MACOS-BUILD-REVIEW

Blind, §Reviews.

### WEB-HOST-TUNNEL-READER (appended by REPORTS-BEHIND-TUNNEL-REVIEW, 2026-12-24)

*Found* (derived, not run; `deploy/compose.web-host.yml` and `deploy/README.md` §Visit reports on `claude/reports-in-server-build`
`6280cb2bf`): with `WEB_HOST_NETWORK=1` nginx on the host's network tunnels `/id/` to `PUBLISH_ADDR:4433`, which readers also reach
directly, so `--websocket-behind-proxy` stays off and every tunnelled reader's WebSocket and report count as one address: 16 sessions
and one report rate host-wide for exactly the readers that option exists for. Held until the owner answers ADR telemetry §10.6 with (b).
*Decides:* whether the per-address bound and rate hold for a tunnelled reader in host mode. *Plan, simplest first.* (1) The boolean
flag becomes the proxy's address (`--websocket-proxy ADDR`): `X-Real-IP` is read only on a connection whose peer is ADDR (published:
the web container's, resolved; host mode: `PUBLISH_ADDR`, which no reader can send from), every other peer counted as itself; one rule
for both modes, the boolean removed. (2) Leave host mode host-wide and say so on the owner's page, if (1) costs more than it removes.
*Checked by:* a test that a peer other than ADDR naming `X-Real-IP` is counted at its own address and one from ADDR at the named one,
each mutated; #792's and REPORTS-BEHIND-TUNNEL's tests kept; compose and deploy tests; CI's gate on a `claude/release-*` mirror.

### WEB-HOST-TUNNEL-READER-REVIEW

Blind, §Reviews.

### NATIVE-TRANSPORT-DECISION (the coordinating session, 2026-12-24)

*The owner:* a basic decision of the product, to be written down with its pros and cons at every step, theory first, still open to change. *The direction under study:* the network part native; our page kept for the asking, the
decoders and the paint, so that WebTransport can come back when Safari and Chromium migrate it; no second transport kept for a reader who has only a browser; phones first. *Decides:* whether to build it, and what would change the answer.
*Plan.* One page, `docs/app/decision.md`, one frame for every step: how it works, what it needs, pros, cons, what is known (measured, source, theory) and what would refute it. Reuse *WA*, `routes-compared.md`, `native-migration.md`,
`connection-migration.md`, `candidate-discovery.md`, `memory-that-follows-the-device.md` and `claude/app-client-cost` (unreviewed: say so); repeat none.
(1) **Why native at all.** Each benefit apart, never one number for all: migration (a half-received frame, the asks still owed and the server's place kept; the congestion window only where the path allows; no new handshake), noticing the change
(kept apart from migration: Chromium's page has a signal, Safari's none found), opening the new connection before the old one dies, 0-RTT, a keep-alive, our own receive window, the choice of network, both networks at once, memory signals. For each: does
the platform give it, does a library, or do we build it; its size in code; what the browser can do of it today.
(2) **What QUIC does by itself and what is ours.** The server follows a client's packet from a new address; a client that only receives sends none, so 78 of 80 fills never finished. So: noticing, choosing the network, the socket, the first packet.
Say why Chromium does this for an HTTP/3 request in flight and closes an idle connection, from its source and design documents; what has no stated reason is labelled our reading.
(3) **0-RTT.** What it saves at the open and at a reconnect, what the server must change (it refuses it today), the replay risk with every message a read, and what is left of its value once the connection migrates.
(4) **Where native stops**, on Android and iOS apart: the network only with our page kept; the decoders too; no page at all. The page's cost in memory and processor, the copy across the local link, what of the page's decoders an iPhone's web view runs,
what each choice leaves to rewrite on the way back to the browser.
(5) **What we lose.** Installing and updating an app, the stores, computers (an app there too, or not served), networks that block UDP (4.4 % of clients in one 2016 count: does the page's own WebSocket serve them from inside the app?), two platforms to build, sign and
test, the language nobody here has written.
(6) **The way back.** What must hold for the page's transport to be swapped again without touching the rest, and which vendor signal would start it.
(7) One table: each step, the recommendation, how sure, the cheapest thing that would change it. At the top, half a page in plain words for the owner. *Checked by:* every claim about a platform quoted from its source with its address;
each number with its fixture; a skeptic's section that argues for staying in the browser and for a complete native app. No code. What is owed on a phone goes to PHONE-PLAN-NATIVE's list by name.

### NATIVE-TRANSPORT-DECISION-REVIEW

Blind, §Reviews. Attack first the claim that the page kept is cheap enough on an iPhone, and any benefit credited to migration that a connection opened early also gives.

### MESSAGES-BY-METRICS (the coordinating session, 2026-12-24)

*The owner's proposal:* at each gesture the page sends one ask, an ordered list of frame indexes; the server keeps that one list as its queue (the same one that names the disk's next reads) and decides the pace; a new list always discards
the last; the list has a cap; fewer asks go up; the server is protected because it holds one bounded list a session. *And:* our own metrics for the best protocol, theory first, then the ideal one built; a design is not judged by the faults of one build of it.
*Decides:* which messages the product has. *Plan.*
(1) **The metrics, before any candidate is scored**, each with its unit, how it is computed and why a reader or we care: round trips to the first frame; the wait at a step, at a jump and at the open; can the link go idle while frames are still wanted; bytes sent for each
byte needed; messages and bytes up a gesture; where frames queue and how long what is already written delays a jump; what the server holds a session and its bound; what happens when a list, a frame or the connection is lost or crosses another; what the server
knows ahead for its reads; the kinds of message, states and lines on each side; how it reads to a newcomer; the same over WebTransport, raw QUIC and WebSocket. Say which decide and which only break a tie, and why.
(2) **The candidates at their best:** today's; the owner's list; the list as ranges (C+, already built); one queue with frames asked ranked first (`--fill-resumes-after-asks`); the reader's position with the server computing the order. Any other that dominates one of these.
(3) **The hard points of the list, each with its simplest answer or none:** a frame half sent when the new list comes (left out by the client, or known to the server as the one it is writing); the pace (a server that runs ahead makes a jump wait behind what it wrote; the bounded
window cost r150's scroll 14 %, cause not known: explain it); **the cap against an idle link** (a list shorter than a round trip's bytes runs dry unless the page sends again before the end, so "one ask a gesture" does not hold for *whole series*: give the smallest safe cap by link and
frame size, and compare it with ranges); a list that crosses frames landing; several gestures in one round trip; a re-dial (the list said again is the whole state). (4) **What the four-asks limit costs today:** 4 frames a round trip when the wanted frames are not consecutive, by frame size and round trip.
(5) **What the build already said:** C+ added 50 lines and would remove 142 in the client, 41 and 117 in the server; it tied today's under the same window; it sent more messages, not fewer, on RETURN (27 against 20): say when the owner's "fewer asks" holds.
Computing the list costs little (*measured*, 12-24, node 22 on one desktop core, `wantOrder` with the first 64 written as JSON, median of 400: 0.015 ms at 50 frames, 0.48 ms at 2 000, groups of 1; 0.13 ms at 2 000 in groups of 8; not on a phone).
(6) **The ideal one, written out**: the message on the wire, the server's loop and the page's in at most a screen each, the metrics it should meet, and the smallest trial that could refute it (protocol only; the build is its own row, after the owner reads this). At the top half a page in plain words, with a table of candidates against the deciding metrics.
*Checked by:* every number traced to its page or derived in full; a section by an advocate of today's messages. No product code.

### MESSAGES-BY-METRICS-REVIEW

Blind, §Reviews. Attack first the metric weights (were they chosen after the winner?) and the cap against an idle link.

### READERS-DEVICES (the coordinating session, 2026-12-24)

*The owner:* the iPhone seems the most common phone among readers, by one person's impression; computers may be mostly macOS; Android is probably a large share too. Asked before and never queued. *Decides:* which phone is tried first and whether an iPhone's limits rule a design out.
*Plan.* Public sources only, each quoted with its address, date, country and sample: surveys of physicians' and radiologists' phones and tablets; the phone systems' shares by region (several regions, none singled out); what reading workstations run; the share of iOS versions in use.
Keep apart physicians in general, radiologists, and people at large; say what no source covers. Then what the visit reports already record of the browser's kind, and the one command that counts it on a deployment's reports (written and tested on synthetic lines if none exists), since that is the only count of our own readers.
Two or three plain sentences at the top: how likely iOS leads, and what follows for the order of work if it is 30 %, 50 % or 70 %. No name of a customer, place or person.

### READERS-DEVICES-REVIEW

Blind, §Reviews.

### REPORT-APPLE-DEVICES (READERS-DEVICES, 2026-12-24)

*Found* (`docs/app/evidence/readers-devices.md` §Our own readers, on `claude/readers-devices`, *theory* from two quoted Apple sources and the code): `deviceOf` in `client/viewer/telemetry.js` counts an iPad as `macos` and not mobile (Safari on iPad sends the Mac's user agent), and Safari on iOS 26 as `webkit 18` (its user agent's OS version is frozen at the last before 26), so the one count of our own readers misplaces Apple's. *Decides:* whether that count can be read without a caveat.
*Plan, simplest first.* (1) On iOS take the major from `Version/(\d+)` where the agent has it (Safari's own version, the system's on iOS), else from `OS (\d+)_` as now; (2) a Mac agent with `navigator.maxTouchPoints > 1` is `ios`, mobile (no Mac has a touch screen: say where that is sourced, or label it theory). Both in `deviceOf` alone, its one argument already the navigator; nothing added to the report. Rules out: reading `userAgentData` (not in WebKit). *Checked by:* `client/viewer/telemetry.test.mjs` with agents quoted from their sources, each new test failing on the code before and on one mutant; `deploy/visit_devices.py`'s line in the evidence page corrected in place. Remove the evidence page's caveat for the case fixed.

### REPORT-APPLE-DEVICES-REVIEW

Blind, §Reviews. Attack first whether a desktop browser with a touch screen (a Windows tablet's Chrome, a touch Linux laptop) can now be counted as `ios`.

### PHONE-PLAN-NATIVE (the coordinating session, 2026-12-24)

*The owner:* long sittings are possible now; a result that could not show the thing asked is not valid. *Decides:* what the phone is used for next, in what order. *Plan.* Rewrite the order of `docs/queue/PHONE-SITTING-3-SHEET/page.md` for the native direction and long sittings, pointing at the protocols that exist. First, what decides the native direction:
the local link between a page and a native part (P), native reconnect against migration (N) with 0-RTT if it can run, the page's memory and processor inside an app, the decoders inside a web view. **Repair the network-change cell:** *nearby*'s 10 of 10 is **not valid** for a fill in flight, since the 23.2 MB series had most likely all arrived before the loss in nine of ten opens; the new cell
uses a series that cannot have finished at the loss, by its size and the link's rate, with a check in the rows that frames were still owed at that moment, and a round without them is void. Say of each sitting: what it decides, its outcomes and what each leads to, minutes, mobile data (about 24.5 GB left), what must be built first and by which row, whether anything on it is Android only
(no Apple device is at hand: name what stays unknown for iPhones). Browser-only cells go last or are dropped, each with its reason. Append the rows that build what is missing, with their reviews.

### PHONE-PLAN-NATIVE-REVIEW

Blind, §Reviews. Attack first whether each cell can show what it says it decides.

### PHONE-PLAN-NATIVE-FIX (appended by PHONE-PLAN-NATIVE-REVIEW, 2026-12-24)

*Found:* `docs/queue/PHONE-PLAN-NATIVE-REVIEW/findings.md`: B1 (at `t` ≤ 0.67 s from the first picture the 10-frame window had arrived before the loss in 9 of 10 of cell S's opens, 0.73–0.94 s after the first picture plus the 0.31 s the link outlives the command; and the check is read at the command, not the loss), B2 (A3 has no bound that rules a route out, voids a kill, and runs one series), M1 to M5, m1 to m4. *Decides:* that every cell of the page can show what it says it decides.
*Plan, simplest first.* Correct the page in place, each change dated and labelled: (1) §B1 as the findings' B1 form (disable at the first picture; `view` polled about every 100 ms into the row; the void read at Wi-Fi's address removal; the `2 × r_max × t` rule removed) and M1 (the recovery, first rise of `view.bytes` after the loss, and the margin per round); (2) §A3 with a phone decision table whose bound the decision page (`docs/app/decision.md` §4 on `claude/native-transport-decision`) will act on, a kill counted as the refuting outcome, the fixture a study's series; (3) M2, M3 (`F` beside `D1`, or the rule re-registered, the GB recomputed), M4 (§From the decision page filled: each of its five items placed or dropped with its reason), M5 (V's decision or its drop), m1–m4. Rewrite no protocol of another page.
*Checked by:* each change against the finding it closes; every total recomputed. Ends with the plain-prose explanation for the owner.

### PHONE-PLAN-NATIVE-FIX-REVIEW

Blind, §Reviews. Attack first whether B1's corrected cell can still count a round with every wanted frame on the phone at the loss.

### PHONE-PLAN-NATIVE-FIX-2 (appended by PHONE-PLAN-NATIVE-FIX-REVIEW, 2026-12-24)

*Found:* `docs/queue/PHONE-PLAN-NATIVE-FIX-REVIEW/findings.md`: B1 (B1's void rule `held = window` reads frames decoded into the store, not arrived, so a round with the whole window on the phone and a frame still decoding counts; "inside the 0.73 s" is the fill decoded, `fillView.at`; the poll gap and the clock join unnamed; and the page restates a design other than the one PHONE-SWITCH-FRAMES-OWED pushed at `4a952a94b`), M1 (the margin counts decoded frames), m1–m3. *Decides:* that B1 names one design for its cell and that it cannot count a round with every wanted frame on the phone at the loss.
*Plan, simplest first.* Correct the page in place, dated and labelled: (1) B1 points at the pre-registration (`4a952a94b` §2–3, or its later pushed commit) as the cell's design, keeps its *Decides*, outcomes and the recovery and margin to report, drops its own void rule and timing, and lists for PHONE-SWITCH-FRAMES-OWED-REVIEW each point where the first review's B1 form differs; "inside the 0.73 s" restated as the decode's time; (2) M1, the margin from frames arrived, or labelled decoded only; (3) m1, m2. Rewrite no protocol of another page. *Checked by:* each change against its finding; every total recomputed. Ends with the plain-prose explanation for the owner.

### PHONE-PLAN-NATIVE-FIX-2-REVIEW

Blind, §Reviews. Attack first whether B1, as now written, names one design and whether that design can count a round with the window arrived at the loss.

### DOCS-MOBILE-FIRST (the coordinating session, 2026-12-24)

*Found:* an agent reading our pages learns "computers first and phones last" (`docs/lines/native.md` §Goal), "fails 'desktop first'" (`docs/native/README.md`), "desktop first" (`docs/native/quic.md`), and no page says the product's rule, which is phones first. *Plan, simplest first.* (1) State it once, in `docs/ARCHITECTURE.md` §The product: phones first, computers second; the direction under study (the network
part native, our page kept, no product for a browser alone), dated and marked open. (2) One line in `CLAUDE.md` pointing there: the draft PR is how the owner accepts it. (3) Correct every current page that says otherwise, in place and dated; dated history (`docs/av1/queue.md`) stays. (4) List in the Result each conclusion that was *drawn* from "desktop first" (a library, a platform or a candidate ruled out, `docs/native/README.md`'s table of frameworks first)
and may fall now: reopen none here, append a row for one that could change the native direction. *Checked by:* a search for the old order in every current page, its command in the Result; `scripts/check_links.py`; the line documents' size.

### DOCS-MOBILE-FIRST-REVIEW

Blind, §Reviews. Read as a new agent would: from `README.md` and `CLAUDE.md` only, say which platform comes first.

### APP-SHELL-PHONE-FIRST (appended by DOCS-MOBILE-FIRST, 2026-12-24)

*Found:* `docs/native/evidence/app-shell-options.md` recommends Tauri 2 as "the only shell found whose official pages name both phones and computers", ranking Capacitor and the system WebViews used directly below it for naming no desktop; with phones first (`docs/ARCHITECTURE.md` §The product, PR 824) that reason weighs less, and the shell carries the direction under study.
*Plan, simplest first.* (1) Re-read the page's comparison with phones first, every claim at its source pin: which ranking holds once desktop is not a criterion, Tauri 2 against Capacitor against the system WebViews directly (Android WebView, WKWebView), on what each needs for the page's isolation, the local link, the QUIC part's language and binding, iOS's update rule and the app's size; nothing measured, theory and sourced labelled. (2) The outcomes: Tauri 2 stays (say what now carries it), or another shell leads (say what would confirm it on a phone, and append that row and its review). Reopen nothing else.
*Checked by:* each quote found at its source; the page's verdict states its scope (no phone run). Ends with the plain-prose explanation for the owner.

### APP-SHELL-PHONE-FIRST-REVIEW

Blind, §Reviews: every quote at its source; any shell ranked below its best once desktop is dropped.

### APP-SHELL-PHONE-FIRST-FIX (appended by APP-SHELL-PHONE-FIRST-REVIEW, 2026-12-24)

*Found:* `docs/queue/APP-SHELL-PHONE-FIRST-REVIEW/findings.md` B1: the page ranks Tauri 2 below its best on Android. `tauri-plugin-localhost` 2.4.0's `on_request` hook ("add or override headers on the Response") serves over loopback and sets `Document-Isolation-Policy`; `register_uri_scheme_protocol` returns an `http::Response` of ours. On reading, the plain WebViews and Tauri are level for phones; the remaining difference is that only one was built.
*Plan, simplest first.* The page corrected in place, each correction marked and dated (`docs/adr/disk-access.md` §2's form): §The answer and the Result's verdict (the plain WebViews and Tauri 2 level on reading, Capacitor third, the order left to APP-SHELL-TAURI-ARM and `quic.md` §5 item 1); §1's Android isolation and serving cells and §2's Android line with Q1 and Q2 quoted; P3's caution named for both loopback servers; §3's predictions and refutations as the findings give them; m1 and m2 folded in; the plain-words paragraph rewritten to match. Nothing else reopened.
*Checked by:* Q1 and Q2 found at their sources; no line of the page still says Tauri's documented mechanisms miss an Android step. Ends with the plain-prose explanation for the owner.

### APP-SHELL-PHONE-FIRST-FIX-REVIEW

Blind, §Reviews: B1, m1, m2 closed as the findings state; nothing else changed; no shell still ranked below its best.

### APP-SHELL-TAURI-ARM (appended by APP-SHELL-PHONE-FIRST, 2026-12-24)

*Found:* `docs/queue/APP-SHELL-PHONE-FIRST/page.md` (ledger `0abbe678b`) ranks the system WebViews used directly above Tauri 2 for phones on reading alone: Tauri's header list has no `Document-Isolation-Policy`, and on Android it serves every request through `shouldInterceptRequest`, where `viewer-in-app-shell.md` setup run 5 could not start the decoders. No Tauri build has run, so Tauri may be losing to its absence (`CLAUDE.md` §Measurement).
*Plan, simplest first.* (1) A best-effort Tauri 2 app holding the product's viewer page exactly as `lab/viewer-shell` does (guard relaxed, the same relay), written to pass, on the same CI fixtures as `viewer-in-app-shell.md` (the iOS 26.2 simulator, the x86_64 Android 16 emulator with its two WebViews); behaviour only. (2) Pre-register before the first counted run, from that page's passes and verdict rules unchanged: Android on Tauri's default protocol, then with the page served by the localhost plugin or a protocol of ours; on Android the allowlist from a Kotlin plugin and the header from our protocol (`AS` §9.4 I1's checks); iOS on Tauri's scheme. (3) Count the app code each shell needs beside the shared relay, Tauri against `lab/viewer-shell`. The predictions and what refutes them are the page's §3.
*Checked by:* the protocol's commit before the counted run; the rows and `verdict.py` as written; the Result names which shell leads and states the QUIC-part decision (`quic.md` §5 item 1) it still waits on. Ends with the plain-prose explanation for the owner.

*Amended by APP-SHELL-PHONE-FIRST-REVIEW, 2026-12-24, before this row's build:* Tauri's best Android arm is the page served by `tauri-plugin-localhost` with the `Document-Isolation-Policy` header from its `on_request` hook (`docs/queue/APP-SHELL-PHONE-FIRST-REVIEW/findings.md` Q1), the allowlist from a Kotlin plugin; Tauri's default protocol is run beside it as the page's prediction. The predictions are the corrected page's §3 (APP-SHELL-PHONE-FIRST-FIX).

### APP-SHELL-TAURI-ARM-REVIEW

Blind, §Reviews: whether the Tauri arm is its best effort (a failure Tauri's docs or wry's source show a way round), and whether any emulator or simulator time is quoted as a phone's.

### APP-SHELL-TAURI-LOCALHOST-STALL (appended by APP-SHELL-TAURI-ARM, 2026-12-25)

*Found:* `docs/native/evidence/viewer-in-tauri.md` §Rerun (`claude/app-shell-tauri-arm` `7132991fe`): the localhost arm's page never loaded in 2 of 18 visits on stock WebView 133 (0 of 18 on 162); the trace shows `tauri-plugin-localhost` 2.4.0 serving 33 files and then nothing in that process. *Derived, not shown:* the plugin writes every response from its one `incoming_requests()` loop thread, so one write that does not finish stalls the app's every later request; the plain shell's `AssetServer.kt` answers each connection on its own thread. *Decides:* whether Tauri's best Android arm is level with the plain shell on behaviour (`viewer-in-tauri.md` §Which shell leads).
*Plan, simplest first.* (1) In `lab/viewer-tauri`, the plugin's loop changed in the smallest way that answers each request on its own thread (a patched copy of the plugin's `build`, or `[patch.crates-io]` on 2.4.0 with one `std::thread::spawn` round `respond`); what it removes: the serial write; nothing else changes. (2) Pre-registered on the page before the run: Android only, stock 133 and the snapshot, the localhost arm alone, the protocol's visits until 36 on stock; predicts no stall; refuted by one stall, which then names the stalled write from a trace of each response's end (served and written). (3) If it holds, say whether the fix belongs upstream and append nothing else.
*Checked by:* the page's commit before the run; the rows and `verdict.py` as written; a mutant (the serial loop restored) shown to stall or said not shown at this count. Ends with the plain-prose explanation for the owner.

### APP-SHELL-TAURI-LOCALHOST-STALL-REVIEW

Blind, §Reviews: the change is only the plugin's threading; no emulator time quoted as a phone's; the verdict's scope.

### VIEWER-START-STALL (appended by APP-SHELL-TAURI-LOCALHOST-STALL, 2026-12-25)

*Found:* `docs/native/evidence/viewer-in-tauri.md` §The plugin answering each request on its own thread (`claude/app-shell-tauri-arm` `2dce165c0`, run 51701275023): 10 of 97 visits of the Tauri app's localhost arm never loaded, on both WebViews (stock 133 and the snapshot), with the plugin threaded or not; in each, every response served was written and the page's own resource list shows each ended; the last files are always the decoders' (`htj2k.js`, `xxh3.js`, `wasm-glue.js`, `openjph.js`/`.wasm`, `xxh3.wasm`), and the page never asks `/client/view/view-worker.js`, which every visit that loads asks next. *Theory, not shown:* a step between does not finish: the digest check (`client/decode/wasm-glue.js` `pinned`, `crypto.subtle.digest`) or the decoder's WebAssembly start. *Not known:* whether the plain shell (`lab/viewer-shell/android`, 0 of 9 per WebView) shows it at a larger count. *Decides:* whether the reader's page can stop at its start on Android's WebView, and Android's line of `viewer-in-tauri.md` §Which shell leads.
*Plan, simplest first.* (1) Name the step: a lab-only trace in the page under `?check=1` (the lab hooks; no product change) of each start step's begin and end from the decoders' fetch to the view's worker, written to `progress.json` as it is; Tauri's localhost arm on the same fixture (stock and snapshot, the serial plugin as shipped) until 3 stalls or 60 visits, and the plain shell's Android arm interleaved in the same job at the same count. Pre-registered on the page before the run. (2) The fix, simplest by its design (Rules: no flag): the step that does not finish named, the product's code changed so it cannot wait forever or does not need the step, what it removes named; rerun both arms to 60 visits each; predicts no stall; refuted by one. (3) If the plain shell never stalls in 60 and Tauri does, say so: the cause is Tauri's, and the page's trace names where.
*Checked by:* the page's commit before each run; the rows and `verdict.py` as written; the fix's test mutated (the old code restored, the test fails); no emulator time quoted as a phone's. Ends with the plain-prose explanation for the owner.
*Note (APP-SHELL-TAURI-LOCALHOST-STALL-REVIEW, 12-25):* `lab/viewer-tauri/android/run.sh` (lines 82-83) and `lab/viewer-shell/android/run.sh` (line 100) stop a way of serving after one first visit that never reports; the stalls are intermittent (about 1 in 8), so with that rule neither arm reaches 60. Count past a stall, the change said on the page before the run (`docs/queue/APP-SHELL-TAURI-LOCALHOST-STALL-REVIEW/findings.md` M1).

### VIEWER-START-STALL-REVIEW

Blind, §Reviews: the step named from the trace, not assumed; the fix by its design and only the product change it needs; the plain shell counted at the same visits; no emulator time quoted as a phone's.

### PHONE-SWITCH-FRAMES-OWED (appended by PHONE-PLAN-NATIVE, 2026-12-24)

*Found:* cell S's *nearby* verdict ("10 of 10: longest wait 16–21 ms, none unpainted") is not valid for a fill in flight: in nine of ten opens the series had most likely all arrived before the loss (`docs/queue/PHONE-SITTING-1-READ/read.md` §2 a). *Decides:* whether the default reader rides out a loss with frames still owed, and what *on demand* pays for an ask in flight at the loss (§2 b). The design is `docs/queue/PHONE-PLAN-NATIVE/page.md` §B1.
*Plan, simplest first.* (1) In `lab/phone/viewer_cells.py`, one new cell beside S (S kept as run): the switch timed from the first picture (*nearby*, `t` ≤ 0.67 s on `dbts_b1-q8-g8`, from window bytes ≥ 2 × 44.2 Mbit/s × `t`) and from frame 8's ask + 0.1 s (*on demand*); the report's `view` read once at the `svc wifi disable` command, giving the frames wanted and the frames held; a round with no frame owed, or whose own fill rate puts its window's arrival before `t`, marked void in the rows and in `--read`. If the report holds no per-frame arrival at that moment, say so and add the smallest client field that gives it, nothing more. What it removes: the "frames held" of `across_switch`, which counts painted steps, not frames (§2 a), for this cell. (2) The page, `docs/client/evidence/` beside cell S's, pre-registered and pushed before any counted run: decision, outcomes, predictions, the void rule, until 10 valid per arm or 14 pairs, 0.65 GB upper. (3) A behaviour run on the Android emulator (a new workflow file, this file's §CI machines) showing a void round and a valid one, and a mutant of the void rule failing the test.
*Checked by:* the void rule tested and mutated; no time from the emulator quoted. Ends with the plain-prose explanation for the owner.

*Amended by PHONE-PLAN-NATIVE-REVIEW, 2026-12-24 20:55, before this row's build:* its findings B1 and M1 replace the timing and the check above. *Nearby*'s disable issued at the first picture, not at `t` ≤ 0.67 s (in cell S's rows the window was whole 0.73–0.94 s after the first picture and Wi-Fi's address goes 0.31 s after the command returns); the report's `view` polled about every 100 ms into the row; the void read at Wi-Fi's address removal in the phone's events, not at the command; the browser's recovery (first rise of `view.bytes` after the loss) and the margin held at the loss in each row. The `2 × r_max × t` rule goes.

*Amended by PHONE-PLAN-NATIVE-FIX-2-REVIEW, 2026-12-24 21:30, before any counted run* (`docs/queue/PHONE-PLAN-NATIVE-FIX-2-REVIEW/findings.md` B1, M1): cell O at `dd95330fa` still follows none of the 20:55 amendment (one read after the command; the loss as its return + 0.31 s; no recovery, no margin), and its rule 5 can count a round whose owed frames came before Wi-Fi went: 44.2 Mbit/s is the window's bytes over the dial-to-decoded `fillMs`, while the link's own per-frame rate in cell S's rows averages up to 48.0 Mbit/s (four of nine opens above 44.2); 0.31 s is one switch under battery saver. Rule 5 takes the round's own loss from the phone's events (the clock join and its error named) and a rate that bounds the link from above (twice the fastest per-frame rate, or the phone's reported Wi-Fi link speed); `LOSS_AFTER_RETURN_S` goes. If this row ends before reading this, its review holds it as a blocker.

### PHONE-SWITCH-FRAMES-OWED-REVIEW

Blind, §Reviews. Attack first whether a round the rule calls valid can still have had every wanted frame on the phone at the loss.

### PHONE-SWITCH-FRAMES-OWED-FIX (appended by PHONE-SWITCH-FRAMES-OWED-REVIEW, 2026-12-24)

*Found:* `docs/queue/PHONE-SWITCH-FRAMES-OWED-REVIEW/findings.md` B1, B2, m1: cell O at `eff81710d` follows neither the 20:55 nor the 21:30 amendment of PHONE-SWITCH-FRAMES-OWED; its rule 5 can count a round whose owed frames came before Wi-Fi went. *Decides:* whether cell O can be run on the phone's sitting as pre-registered.
*Plan, simplest first.* (1) B2: the view polled about every 100 ms from the command into the row; Wi-Fi's address removal read in the phone's events (`phone_net.py`'s `ip -timestamp`), its clock join to the page's and the join's error named; *nearby*'s disable at the first picture; each row gives the recovery (first rise of `view.bytes` after the loss) and the margin at the loss. (2) B1, the simplest form that bounds: what was owed is `linkOwed` at the first poll after the loss with `bytes` unchanged since the last poll before it, if the socket-buffer residue can be bounded and named; else rule 5 with the loss from (1) and twice the fastest per-frame rate or the phone's reported link speed. What it removes: `LOSS_AFTER_RETURN_S`, `FASTEST_FILL`, the single read. (3) m1: a test at rule 5's boundary. (4) The page's §2–3 amended in place, dated, before any counted run; say what the bound does to *on demand*'s valid rounds (derived). An emulator behaviour run of the new form (§CI machines).
*Checked by:* each new rule tested and mutated; no time from the emulator quoted. Ends with the plain-prose explanation for the owner.

### PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW

Blind, §Reviews. Attack first whether a round the new rule calls valid can still have had every wanted frame on the phone at the loss, and whether the clock join's error is inside the margin it claims.

### PHONE-SWITCH-FRAMES-OWED-FIX-2 (appended by PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW, 2026-12-24)

*Found:* `docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-REVIEW/findings.md` B1, M1, m1 to m4: at `f84ca683c` rule 5 voids a round when a frame lands within the 0.4–0.65 s around the loss, so it drops fast recoveries, the outcome the verdict measures, and may leave *nearby* no valid round on the phone; an inverted loss interval (`lo > hi`) passes as valid. *Decides:* whether cell O can be run on the phone's sitting as pre-registered.
*Plan, simplest first.* (1) B1: rules 5 and 6 become one, no rate: valid iff `linkOwed(before) − (linkFrames(after) − linkFrames(before)) > 0`, the polls as `around_loss` picks them; each row gives that bound as the frames owed at the loss, at least. What it removes: "bytes came across the loss" as a void reason. (2) M1: void when the interval is inverted, or when the clock checks either side of the removal disagree on the offset beyond their spreads. (3) m1, m2: a test each that kills the review's two surviving mutants; m3, m4 in the page in place. (4) The page's §3 amended in place, dated, before any counted run, with what the bound does to each arm (derived); run 4's rows read again by the new rule, not rerun.
*Checked by:* each new rule tested and mutated; no time from the emulator quoted. Ends with the plain-prose explanation for the owner.

### PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW

Blind, §Reviews. Attack first whether the count bound can call valid a round whose owed frames were all on the phone at the loss, and whether any void reason left still follows the outcome.

### PHONE-SWITCH-FRAMES-OWED-FIX-3 (appended by PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW, 2026-12-25)

*Found:* `docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-2-REVIEW/findings.md` B1, M1, m1 to m3: at `0f89aa534` an open that fails after the loss (an `error:` status, an uncaught error, a step not painted, the loss's poll unanswered) leaves `owed_rule` and `owed_enough`, and its polls and switches are dropped, so the worst outcome never counts against *rides out*; a stale `after` view (`view.telemetry()` rejected, the last answer reused) inflates the bound. *Decides:* whether cell O can be run on the phone's sitting as pre-registered.
*Plan, simplest first.* (1) B1: `run_open` keeps the loss's join in a failed row; a cell O open that failed after the `disable` was issued counts in its arm (*nearby*: not riding out; *on demand*: a step unpainted), listed by its failure; one that failed before it is a miss, listed by reason in the arm's line; `owed_enough` counts the former. What it removes: the one exclusion that follows the outcome. (2) M1: rule 5 voids a round whose `after` poll's `openMs − view.at` exceeds that poll's span. (3) m1 to m3 in the page in place. (4) The page's §3–4 amended in place, dated, before any counted run; runs 4 and 5 read again, not rerun.
*Checked by:* each new rule tested and mutated; no time from the emulator quoted. Ends with the plain-prose explanation for the owner.

### PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW

Blind, §Reviews. Attack first whether any open that saw the loss can still leave the verdict without counting, and whether the freshness check can void a round by its outcome.

### PHONE-SWITCH-FRAMES-OWED-FIX-4 (appended by PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW, 2026-12-25)

*Found:* `docs/queue/PHONE-SWITCH-FRAMES-OWED-FIX-3-REVIEW/findings.md` B1, m1, m2: at `670823ab1` the run stops after 4 failed opens in a row (both arms), and `owed_rule` gives no verdict under 10 counted, so an outcome that breaks the page in both arms reads "no verdict" though 2 counted opens not riding out already decide *pays*; the rule reads `9 * n / 10` over up to 14 counted, where the page says 9 of 10. *Decides:* whether cell O can be run on the phone's sitting as pre-registered.
*Plan, simplest first.* (1) B1: *nearby*'s verdict on its first 10 counted opens in run order; fewer than 10 counted: *pays the loss* once 2 of them did not ride out, else no verdict; the 4-in-a-row stop kept. What it removes: the threshold that moves with `n`, and the worst outcome read as no verdict. (2) m1: a test of a failure read at the open's end (no exception) after the loss, counted, mutated by deleting the end stamp. (3) m2 in the page's §3 in place. (4) The page's §4 amended in place, dated, before any counted run; runs 4 and 5 read again, not rerun.
*Checked by:* each new rule tested and mutated; no time from the emulator quoted. Ends with the plain-prose explanation for the owner.

### PHONE-SWITCH-FRAMES-OWED-FIX-4-REVIEW

Blind, §Reviews. Attack first whether a run that stops early can still read *rides out* or no verdict when the counted opens already decide *pays*, and whether the first-10 cut can be chosen by the outcome.

### APP-NETWORK-CALLBACK-TIMES (appended by PHONE-PLAN-NATIVE, 2026-12-24)

*Found:* `docs/native/evidence/first-version.md` §1–2 (on `claude/native-shared-switch-parts`) sets the native nearby depth by `D_os`, the time an app's network callback comes after the OS's default moves, and has "no row" for it: `k = 1` while `D_os` < 0.19 s, `k = 2` above. *Decides:* `k` for the first version on Android.
*Plan, simplest first.* (1) The smallest Android app that logs `onAvailable`, `onLost` and the capabilities change of the default-network callback and of a Wi-Fi callback, with `SystemClock.elapsedRealtimeNanos`, in a foreground service, beside the OS's address and route events (`ip monitor` through adb, as `phone_net.py` reads them) on the same clock; the existing `lab/viewer-shell` or probe app if adding it there is fewer lines. (2) A reader that gives `D_os` per switch and marks void a switch with no OS event or with the app neither in front nor in its service. (3) Its page (what it decides, outcomes, void rule) pushed before any run; a behaviour run on the emulator (§CI machines). On the phone it runs beside PHONE-PLAN-NATIVE §B1's switches, no minutes of its own. iPhone: name what stays unknown.
*Checked by:* the reader tested on hand-made lines, mutated. Ends with the plain-prose explanation for the owner.

### APP-NETWORK-CALLBACK-TIMES-REVIEW

Blind, §Reviews. Attack first whether the two clocks are the same clock.

### APP-NETWORK-CALLBACK-TIMES-FIX (appended by APP-NETWORK-CALLBACK-TIMES-REVIEW, 2026-12-24)

*Found:* `docs/queue/APP-NETWORK-CALLBACK-TIMES-REVIEW/findings.md` B1, M1, m1 to m3. *Decides:* whether the reader can be run on the phone's sitting as pre-registered.
*Plan, simplest first.* (1) B1: for a move to no network, the default `onLost` within `LOSS_BEFORE_S` before the line counts as heard (its `d_os_s` may be negative), kept out of `k`; nothing else in `switches()` changes. (2) M1: one check, no flag: the reader voids the sitting ("the log's clock is not the app's wall clock") when a `clock` row's logcat stamp minus its `wall_ms` is outside 0 to a few ms (the emulator's 111: 0 to 1 ms); the test's `app()` gives the logcat stamp a delay so the app's own read is what `D_os` uses; the page's §On the phone records `ro.build.version.sdk`, `persist.logd.timestamp` and `ro.logd.timestamp`, and cites Android 11's `android_log_clockid()` beside main's `CLOCK_REALTIME`. (3) m1 and m2 in the page in place (the second line is system_server's; `D_os` is anchored on the first line, the gap to the second printed by the reader); m3's three mutants killed by a test each. The page's decision, prediction and table do not change; the emulator rows are read again, not rerun.
*Checked by:* each new test fails on `33bb68470` and on its mutant. Ends with the plain-prose explanation for the owner.

### APP-NETWORK-CALLBACK-TIMES-FIX-REVIEW

Blind, §Reviews: B1, M1 and m1 to m3 closed as the findings ask, the mutants redone, the page's decision unchanged, nothing else changed.

### APP-SHELL-PHONE-CELL (appended by PHONE-PLAN-NATIVE, 2026-12-24)

*Found:* the product's viewer in an app shell (`docs/native/evidence/viewer-in-app-shell.md`) and the app's memory and processor against Compose and Chrome (APP-CLIENT-COST-EMULATED, `claude/app-client-cost` `10d5d65d8`, blocked at its PR, unreviewed) ran on an emulator only; the first says "a real phone should be checked". *Decides:* PHONE-PLAN-NATIVE §A1, §A3 and §A4's WebView arm.
*Plan, simplest first.* (1) The arm64 APKs of both from CI (a new workflow file on this branch, §CI machines), SHA-256 given. (2) The commands for a phone over adb, each protocol run as written with the phone in place of the emulator, the frames from the lab host's `series-server --raw-quic` through `lab/loopback-relay` where `viewer-in-app-shell.md` says so; no protocol rewritten, a step the phone changes said as such. (3) One arm more: `middle-phone-bench` cell 1's static form loaded in the shell's WebView beside Chrome, interleaved, with its own short pre-registration pushed first. (4) The void rules: a visit not exact by digest, frames not through the relay, a sample past a kill. Behaviour run once on the emulator. Since APP-CLIENT-COST-EMULATED is unreviewed, say which of its claims this row leans on.
*Checked by:* the phone's commands dry-run against the emulator; nothing timed quoted. Ends with the plain-prose explanation for the owner.

*Amended by PHONE-PLAN-NATIVE-REVIEW, 2026-12-24 20:55:* its findings B2 and M2. The memory and processor run gets a phone decision table pushed before it runs, with the bound `docs/app/decision.md` §4 would act on; a kill of the page is counted as the refuting outcome, not voided; the fixture a study's series, named with its limit. In the WebView arm a false `crossOriginIsolated` is reported as a result with the WebView's version, not a void.
*Amended by PHONE-PLAN-NATIVE-FIX, 2026-12-24 21:20:* the page's §A3 holds the phone decision table (a kill counted as refuting; above 2.5 × Compose's peak PSS refutes "as the emulator"; 2.12 × or under stands), run on `dbts_a1` as written, then on the largest demo series named with its frames and bytes. One cell more, §A5 (the decision page's item 5): the shell's page with the server's UDP port dropped at the lab host for the cell, 5 visits, void when a QUIC session reached the server; say whether the shell lets the page fall back to its WebSocket at all. Past its build, its review appends the row for A5.

### APP-SHELL-PHONE-CELL-REVIEW

Blind, §Reviews. Attack first any step where the phone's run would differ from the protocol as pushed.

### APP-SHELL-PHONE-CELL-FIX (appended by APP-SHELL-PHONE-CELL-REVIEW, 2026-12-24)

*Found* (`docs/queue/APP-SHELL-PHONE-CELL-REVIEW/findings.md`): B1, §A5 not built; B2, the page kept's samples and `kills`
take every `com.google.android.webview…` process, other apps' included (measured in the dry run's rows: 7.4 % of the
`dbts_a1` peak; 3.5–4.1 % in the counted emulator run); M1, the frames from the laptop where the plan and the brief say
the lab host; M2, A3's table against the plan's bound, a processor bound the plan rules out, two outcomes for one result.
*Plan, simplest first.* (1) B2: pids of the arm's prefixes alive after the force-stops and before the launch are not the
arm's, in `sample.py`'s rows or `costs.py`; a kill by package counts only the arm's own package, the web view's processes
by pid only; one test each, mutated; the emulator's counted ratios recomputed from their rows with the rule, said on the
page beside the bounds that lean on them. (2) M2: one table, one outcome per result, the PSS bound named against the
plan's 2.5 × with its reason, processor reported without a bound unless the plan is amended in the same push. (3) M1: the
commands take the lab host's server as the plan says, or the plan's §A is corrected with the reason in the same push;
nothing else moves. (4) B1: §A5's commands as the plan writes them (the shell as in A1, the server's UDP port dropped by
a firewall rule added and removed by the commands, 5 visits, void when the server's lines show a QUIC session), and
whether the shell lets the page fall back to its WebSocket, read in the code and run once on the emulator with UDP
dropped. (5) m1, m2 if small; the dry run rerun in CI; the gate read (a push to a `claude/release-*` name, or said
owed). *Checked by:* the dry run's rows; nothing timed quoted as a phone's. Ends with the plain-prose explanation.

### APP-SHELL-PHONE-CELL-FIX-REVIEW

Blind, §Reviews: B1, B2, M1, M2 closed against the findings; the new tests mutated; nothing else changed; ends "ready to
merge: branch, commit" or fix rows.

### APP-SHELL-WEBSOCKET-FALLBACK (appended by APP-SHELL-PHONE-CELL-FIX, 2026-12-25)

*Found* (`docs/native/evidence/viewer-in-app-shell.md` §A network that drops UDP, on `claude/app-shell-phone-cell`, read
in the code): the shell's page cannot fall back to a WebSocket to the server: its transport file names `client ws` to the
loopback relay (the viewer gives a fallback to `ts` only), the relay's leg to the server is QUIC, its CSP's `connect-src`
admits `ws://127.0.0.1:*` only, and its server has no `--websocket`. So the plan's A5 fails by construction and says
nothing of the decision page's §5 claim. *Decides:* whether A5 can be sat as a test of the claim.
*Plan, simplest first.* (1) A `LINK=fallback` form of the shell, the fewest lines: `serve.sh` writes the product's `ts`
client, `wt_url` and `ws_url` the server's own, the server started with `--websocket`; the shell's `connect-src` names the
server's origin for that form only; argued from the code whether the shell's `onReceivedSslError` covers a `wss:` with
the lab's certificate, else the form's cost said. (2) `udp_dropped.sh` runs that form; the void rule unchanged; 5 visits.
(3) Run once on the emulator in the phone cell's workflow, with and without the rule: without it WebTransport, with it the
WebSocket (`overWebSocket` in the result), each exact. (4) The plan's A5 names the form, in the same push as the page.
*Checked by:* the emulator's rows, behaviour only; no time quoted as a phone's. Ends with the plain-prose explanation.

### APP-SHELL-WEBSOCKET-FALLBACK-REVIEW

Blind, §Reviews: the form gives the claim's path and no other change; the emulator's two runs read from their rows; ends
"ready to merge: branch, commit" or fix rows.

### APP-SHELL-PHONE-CELL-FIX-2 (appended by APP-SHELL-PHONE-CELL-FIX-REVIEW, 2026-12-25)

*Found* (`docs/queue/APP-SHELL-PHONE-CELL-FIX-REVIEW/findings.md`): B1, the plan's A3 table (`docs/queue/PHONE-PLAN-NATIVE/page.md`)
keeps "2.12 × or under | the emulator's figure stands" and quotes 1.98 × (1.78–2.12), 1.56 × after, where the page that says
it is that table gives 2.05 × from the recomputed rows: a phone median in (2.05, 2.12] has two outcomes; M1, the mutant
`int(f[1]) in pids or …` → the package clause alone survives `costs_test.py`, so an `am_kill` of the shell's sampled web
view renderer is unguarded; m1, `kills`' `":" not in` clause is dead; m2, a web view process of another app started during
the visit is still counted.
*Plan, simplest first.* (1) B1: the plan's A3 table and its emulator quote corrected in place, dated, to the recomputed
1.90 × (1.71–2.05) at peak and 1.49 × after (`docs/app/evidence/client-cost-emulated.md` §Recomputed), its derived bound's
margin restated against 2.05; the page's table and the plan's then read the same; nothing else in the plan moves. (2) M1:
one test, an `am_kill` of a sampled `…webview:sandboxed_process0…` pid with reason `cached` counts; the mutant above
redone and killed. (3) m1: the dead clause removed, the docstring's one line kept. (4) m2: one line in the page's §What is
the arm's naming the limit (*theory*). *Checked by:* `costs_test.py`, the mutant, the gate read on PR 844 (or said owed).
Ends with the plain-prose explanation.

### APP-SHELL-PHONE-CELL-FIX-2-REVIEW

Blind, §Reviews: B1 and M1 closed against the findings; the plan's A3 and the page give one outcome for every result; the
new test mutated; nothing else changed; ends "ready to merge: branch, commit" or fix rows.

### APP-SHELL-WEBSOCKET-FALLBACK-FIX (appended by APP-SHELL-WEBSOCKET-FALLBACK-REVIEW, 2026-12-25)

*Found* (`docs/queue/APP-SHELL-WEBSOCKET-FALLBACK-REVIEW/findings.md`): B1, the fallback row's step (4) undone: the plan's
A5 (`docs/queue/PHONE-PLAN-NATIVE/page.md`) still reads "*Form:* the shell as in A1" and its *Not checked* asks whether
the shell falls back at all; the viewer page's A5 command block (`docs/native/evidence/viewer-in-app-shell.md` §A network
that drops UDP, first `bash` block) still runs the `ws` APK and `sessions.py` on the relay's log, which with
`udp_dropped.sh`'s new default sits the failing form. m1 to m3 there, none blocks.
*Plan, simplest first.* (1) The plan's A5 corrected in place, dated: *Form* the shell's fallback form
(`viewer-in-app-shell.md` §The fallback form), its APK built at the sitting with `SERVER_HOST` the laptop's Wi-Fi address,
the no-rule arm (`DROP=0`) then the rule, 5 visits each; *Not checked* replaced by the emulator's answer (run
51725595071) with its scope; the minutes restated if the build adds any. (2) The page's first A5 block replaced by a
pointer to §The fallback form's commands, or marked superseded in place with the date; nothing else moves. (3) m2 and
m3 said in a clause each on the page, if the row judges them worth it. No code change.
*Checked by:* the plan and the page give the same commands for A5; ends with the plain-prose explanation.

### APP-SHELL-WEBSOCKET-FALLBACK-FIX-REVIEW

Blind, §Reviews: B1 closed against the findings, the plan's and the page's A5 the same form and commands, nothing else
changed; ends "ready to merge: branch, commit" or fix rows.

### NATIVE-FIRST-VERSION-PHONE-ARM (appended by PHONE-PLAN-NATIVE, 2026-12-24)

*Found:* sitting N's reconnect arm `D1` (`lab/switch-client/phone.py`) is a plain reconnect on the OS's signal; the first version that would ship also keeps the old connection until the new is ready at Wi-Fi's return (`first-version.md`, on `claude/native-shared-switch-parts`). *Decides:* that N tests what would be built (PHONE-PLAN-NATIVE §B3).
*Plan, simplest first.* (1) Arm `F` in `phone.py`, the first version's flags on the switch client as `first_version.py` runs them in emulation; whether `F` replaces `D1` or sits beside it argued from the code (the page proposes in place, the same 2.4 GB). (2) The aarch64 client from CI with its SHA-256. (3) `phone_rows.py` (PR 745) reads `F`'s rows, tested on hand-made rows. (4) The short-sitting page §Sitting 3's commands with `--arms F,E-os`, run once against the fake adb.
*Checked by:* tests mutated; emulation behaviour only. Ends with the plain-prose explanation for the owner.

*Amended by PHONE-PLAN-NATIVE-REVIEW, 2026-12-24 20:55:* its finding M3. `F` in place of `D1` changes `native-migration.md` §5.3's Wi-Fi-appears rule (E-os − D1) into a comparison no page pre-registered: `F` sits beside `D1`, or the rule is re-registered before the run, said in the row's page.
*Amended by PHONE-PLAN-NATIVE-FIX, 2026-12-24 21:20:* `F` beside `D1` (the page's §B3: the rule is not re-registered). One arm more for the decision page's item 2: `E-os` with a QUIC keep-alive, its interval stated with its reason, reported beside `E-os` with no rule of its own. N's arm costs 1.2 GB (two arms at 2.4 GB, the 12-23 sheet §N), not the findings' 0.6. Past its build, its review appends the row for the keep-alive arm.

### NATIVE-FIRST-VERSION-PHONE-ARM-REVIEW

Blind, §Reviews. Attack first whether arm `F` on the phone is the code `first-version.md` §5 ran.

### NATIVE-KEEP-ALIVE-ARM (appended by NATIVE-FIRST-VERSION-PHONE-ARM-REVIEW, 2026-12-24)

*Found:* B3 of `docs/queue/PHONE-PLAN-NATIVE/page.md` asks for `E-os` with a QUIC keep-alive (the decision page's item 2) and the switch client has no keep-alive; and at `09deceb9c` the first version's arm `F` is `D1` flag for flag (`docs/queue/NATIVE-FIRST-VERSION-PHONE-ARM-REVIEW/findings.md` M1), so `F` beside `D1` would run one arm twice. *Decides:* that N's arms are the three that differ.
*Plan, simplest first.* (1) A `--keep-alive-ms` flag on the switch client setting quinn's `TransportConfig::keep_alive_interval` (off by default, so no other arm changes), its interval stated with its reason from `docs/native/evidence/quic-part-levers.md` §1.6 (under both peers' 30 s idle timeout; what it buys on a change is a packet on the new path while nothing is asked); the simplest form, nothing else. (2) Arm `E-os-ka` = `E-os` plus that flag in `phone.py`, bound like `E-os`, and `phone_test.py`'s first-version test extended to hold it equal to `E-os` but the flag. (3) The aarch64 client from CI with its SHA-256, and §5.3's build line moved to it (m1 of the findings: the phone's binding named as §5 never ran it). (4) B3 corrected in place: `F` is `D1` at the build; three arms (`D1`, `E-os`, `E-os-ka`), 3.6 GB and about 143 min (*derived*/*theory* from B3's per-arm figures); the short-sitting page's §Sitting 3 command given `--arms D1,E-os,E-os-ka`, run once against the fake adb.
*Checked by:* a switch-client test that a connection idle past the interval sends a PING (mutated: no flag, no PING); the phone test mutated; emulation and stub behaviour only. Ends with the plain-prose explanation for the owner.

### NATIVE-KEEP-ALIVE-ARM-REVIEW

Blind, §Reviews. Attack first whether `E-os-ka` differs from `E-os` by the keep-alive alone, and whether the interval's reason holds against the server's idle timeout.

### NATIVE-KEEP-ALIVE-ARM-FIX (appended by NATIVE-KEEP-ALIVE-ARM-REVIEW, 2026-12-24)

*Found* (`docs/queue/NATIVE-KEEP-ALIVE-ARM-REVIEW/findings.md`): M1, quinn-proto 0.11.19 arms the keep-alive only on a packet received and fires it once, so `native-migration.md` §5.3's "bounds the quiet after a change … to about 1.5 s before a packet leaves on the new path" is wrong; M2, the keep-alive's own cell (`quic-part-levers.md` §1.6: C0 with a keep-alive on a fill at Wi-Fi lost, emulated, against C0 and E-err) has never run, while N's arm `E-os-ka` is predicted from source to tie `E-os` at 1.2 GB. *Decides:* which keep-alive arm N runs, if any.
*Plan, simplest first.* (1) §5.3's sentence corrected in place with the findings' source lines (M1); the prediction kept. (2) §1.6's emulated cell as §1.6 writes it, on this branch's build: its page (the decision, each outcome, predictions and what refutes them) pushed before the first counted run; C0, C0 with `--keep-alive-ms 1500` and E-err interleaved in a seeded order on `lab/switch-client/emulate.sh`, behaviour and order only, no time quoted as a phone's. (3) By its outcome: if C0 with the keep-alive survives the fill where C0 dies, N's keep-alive arm becomes `C0-ka` (C0 and the flag, unbound as C0) in place of `E-os-ka`, held to C0 but the flag by `phone_test.py`, mutated; if not, `E-os-ka` is dropped from Sitting 3's `--arms` (1.2 GB and about 48 min less) unless the page names what it would still decide. PHONE-PLAN-NATIVE B3 and PHONE-SHORT-SITTING §Sitting 3 corrected in place to match. (4) m1–m3 a clause each: the split doc comment in `run.rs`, the fake adb's `state.json` written by `os.replace`, the pace check's round trip.
*Checked by:* the emulated rows committed with their page's commit cited; the tests mutated; the line-doc size step on the merged tree. Ends with the plain-prose explanation for the owner.

### NATIVE-KEEP-ALIVE-ARM-FIX-REVIEW

Blind, §Reviews. Attack first whether the emulated cell is §1.6's as written, and whether N's arm follows from its rows.

### NATIVE-KEEP-ALIVE-LATE-ROUTE (appended by NATIVE-KEEP-ALIVE-ARM-FIX, 2026-12-24)

*Found* (`docs/native/evidence/client-keep-alive.md` on `claude/native-keep-alive-arm`): on `emulate.sh` the route via b
comes back 0–0.3 ms after the change, so C0 lived in 16 of 20 (its owed ACK leaves from b, *theory*) and the cell chose no
arm by its pre-registered table; in the 4 C0-ka runs its own traffic did not move, the keep-alive moved it at 1.50–1.51 s,
and every C0 not moved by itself died (read after the run). *Decides:* whether N gets `C0-ka` (C0 and `--keep-alive-ms
1500`, unbound as C0), the decision page's item 2 "against migration with a keep-alive".
*Amended by NATIVE-KEEP-ALIVE-ARM-FIX-REVIEW (12-24, its M1, `docs/queue/NATIVE-KEEP-ALIVE-ARM-FIX-REVIEW/findings.md`):* the page's
reason, the route back later in the netem emulation, is contradicted by that emulation's `lost-0` rows (route back at once,
C0's fill dead in 38 of 40). First correct that sentence of `client-keep-alive.md` in place; then choose, before the page,
between this knob and the simpler form, §1.6's three arms on `emulated.py`'s `lost-0` fill (one `ARMS` entry, a runner
with netem by *CI machines*), where C0 already dies; the knob only if a source shows the route's timing is the cause.
*Plan, simplest first.* (1) One knob on `emulate.sh`, the route via b added a stated delay after a's address goes (above
quinn's 25 ms ACK delay and a round trip; its value with its reason), default 0 so no other cell changes. (2) Its page
pre-registered and pushed before the first counted run: the same three arms, 20 rounds, a seeded order, the same
table of outcomes (C0 dies in at least 11 and C0-ka ends `done` in at least 11: `C0-ka` joins N in `phone.py`, held to C0
but the flag by `phone_test.py`, mutated, and PHONE-PLAN-NATIVE B3 and PHONE-SHORT-SITTING §Sitting 3 corrected in place
at +1.2 GB and about +48 min; else nothing joins). (3) The rows and `runs.tsv` by `keep_alive_rows.py`.
*Checked by:* the knob's default leaves `cells.sh` as it was (run once); the tests mutated; emulation behaviour only, no
time quoted as a phone's. Ends with the plain-prose explanation for the owner.

### NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW

Blind, §Reviews. Attack first whether the delay makes every C0 round the case §1.6 means, and whether the arm follows.
*Noted by NATIVE-KEEP-ALIVE-LATE-ROUTE (12-25):* no delay was built; the row took the amendment's simpler form (`emulated.py`'s
`lost-0` fill on a netem runner). Attack instead whether that choice followed the amendment, and whether the third row follows.

### NATIVE-KEEP-ALIVE-LATE-ROUTE-FIX (appended by NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW, 2026-12-25)

*Found* (B1, `docs/queue/NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW/findings.md`): `client-keep-alive-netem.md` compares resumes
timed from each arm's own `change` row (C0's the new route at 1.4–1.7 ms, E-err's its send error at 67–96 ms after Wi-Fi
lost); from the first `del_route` row the three arms tie at 241–279 ms. Its "first datagram from `cell` left 109–134 ms"
is when it reached the router (`tcpdump -i r-srv`, after `cell`'s 40 ms), so it left about 69–97 ms (*derived*).
*Plan, simplest first.* (1) `keep_alive_rows.py`: one column, the resume in ms from the first `netlink` row after the
warm-up (the client sees Wi-Fi go); `keep_alive_rows_test.py` extended, mutated. (2) `runs.tsv` regenerated for both
cells' rows. (3) In place, each with its *was*: the page's resume column and E-err's prediction line on the one origin;
the capture paragraph's times as reaching the router, the client's send derived, the bytes named as IP length.
(4) `client-keep-alive.md`'s "E-err … below C0-ka's in 14 of 20" read on the same origin from its rows, corrected only if
it moves. Minors m1 and m2 may be taken; nothing else. *Checked by:* the new column recomputed by hand for one run of
each arm; the verdict line unchanged; the line doc within 12 288 B on the merged tree. Ends with the plain-prose
explanation for the owner.

### NATIVE-KEEP-ALIVE-LATE-ROUTE-FIX-REVIEW

Blind, §Reviews: B1 closed (the column's origin is the client's view of Wi-Fi lost for every arm, the numbers recomputed
from the rows), nothing else changed. Ends "ready to merge: branch, commit" (not merged) or fix rows.

### NATIVE-C0-FILL-MOVES (appended by NATIVE-KEEP-ALIVE-LATE-ROUTE, 2026-12-25)

*Found* (`docs/native/evidence/client-keep-alive-netem.md` on `claude/native-keep-alive-late-route`): on `emulated.py`'s
`lost-0` loss-0 fill, the cell where C0 died in 19 of 20 at `b76b09bcc` (12-22), C0 moved by itself in 20 of 20 at
`b231eb140`, its first datagram from `cell` 109–134 ms after Wi-Fi lost (a probe, *theory*). *Decides:* whether the
phone's sitting N runs C0 fill rounds again (`native-migration.md` §5.3 runs none, on `migration-arms-emulated.md`'s
"C0 is a dead arm during a fill"), and that finding's scope.
*Plan, simplest first.* (1) A page pre-registered and pushed before the first counted run: C0 alone on that cell, two
builds interleaved on one runner in a seeded order, 20 rounds — the client and server at `b76b09bcc` against both at
`b231eb140` (one workflow, two `--bin` directories). (2) If they differ, the server's quinn-proto patch (`ad291e2c1`)
alone: the new client against the server with and without it; else the client's commits halved until one moves C0.
(3) The verdict changes the one line of `migration-arms-emulated.md` and of *NM* §5.3 it moves; if C0's fill now moves by
itself on the build N runs, C0 fill rounds return to N's schedule (`phone.py`, held by `phone_test.py`, mutated, and
Sitting 3's GB and minutes corrected in place). *Checked by:* the old build reproduces 12-22's deaths first (else the
runner is the cause, said so); a capture of who sent first; emulation behaviour only, no time quoted as a phone's.
Ends with the plain-prose explanation for the owner.
*Amended by NATIVE-KEEP-ALIVE-LATE-ROUTE-REVIEW (12-25, B1):* the 109–134 ms is when the datagram reached the router (`tcpdump -i r-srv`, after
`cell`'s 40 ms); it left the client about 69–97 ms after Wi-Fi lost, with E-err's first send error (*derived*). Time a send from the client's side.

### NATIVE-C0-FILL-MOVES-REVIEW

Blind, §Reviews. Attack first whether the old build reproduced the deaths on the same runner, and whether the change named is the cause and not the machine.

### NATIVE-C0-FILL-MOVES-FIX (appended by NATIVE-C0-FILL-MOVES-REVIEW, 2026-12-25)

*Found* (`docs/queue/NATIVE-C0-FILL-MOVES-REVIEW/findings.md` B1): the page returns C0 fill rounds to N on "`new`, the build N runs",
but Sitting 3 serves B5 (`0e3174c89`), whose `patch_crate.sh` lacks `bbr-min-rtt-from-start` (`ad291e2c1` is on neither `main` nor
`claude/release-v0`); without it C0's fill died here in 37 of 40. The sitting's `phone.py` branch has no `--fill-arms`. *Decides:* what
Sitting 3 runs on the fill. Nothing built or run.
*Plan, simplest first.* (1) On `claude/native-c0-fill-moves`: `c0-fill-moves.md`'s "the build N runs" (lines 30 and 136) corrected in
place (*was* …): N's server is B5, without the patch, so by the pre-registered rule N keeps no C0 fill round until its server carries
`ad291e2c1`; the same in the one line of `migration-arms-emulated.md` and *NM* §5.3 and in the plain words (m4: the patch is on no
release branch yet); m1 (35 of 40, not 37) in the same commit. `phone.py --fill-arms` stays (tested). (2) On the ledger, Sitting 3 back
to 72 cycles, about 95 min, 1.6–2.4 GB, no `--fill-arms`, its correction line saying so (*was* 84 cycles …), and one line: C0 fill rounds
return with `--fill-arms D1,E-os,C0` (84 cycles, about 106 min, 2.0–2.8 GB) once B5 is replaced by an image built at a commit carrying the
patch and `phone.py` comes from a branch that has `--fill-arms`. Only if the run sheet already names such an image, name it as B5's
replacement instead of (2)'s revert. *Checked by:* `grep` of each corrected line; `git merge-base --is-ancestor ad291e2c1` on the image's
commit if one is named. Ends with the plain-prose explanation for the owner.

### NATIVE-C0-FILL-MOVES-FIX-REVIEW

Blind, §Reviews. Attack first whether Sitting 3's server, as finally written, carries `ad291e2c1` wherever it runs C0 on the fill.

### ZERO-RTT-ARM (appended by PHONE-PLAN-NATIVE, 2026-12-24)

*Found:* 0-RTT cannot be tried in N: the server refuses it today (NATIVE-TRANSPORT-DECISION's brief, (3)). *Decides:* whether N gets a 0-RTT arm.
*Plan, simplest first.* (1) Read `docs/app/decision.md` §3 as its review leaves it. If it gives 0-RTT no value left once the connection migrates, or a replay risk not answered, end done with that reason and build nothing (the likely outcome, theory). (2) Else, the smallest server change that accepts 0-RTT for a session's reads only and a client arm `F-0rtt` in `phone.py`, each tested and mutated, behind nothing but the arm; what it removes stated. N's page gets the arm before its run.
*Checked by:* the reason quoted from the decision page, or the tests. Ends with the plain-prose explanation for the owner.

### ZERO-RTT-ARM-REVIEW

Blind, §Reviews. Attack first any replay the server change admits.

### NATIVE-TRANSPORT-DECISION-FIX (appended by NATIVE-TRANSPORT-DECISION-REVIEW, 2026-12-24)

*Plan.* `docs/queue/NATIVE-TRANSPORT-DECISION-REVIEW/findings.md` B1 and B2, on `claude/native-transport-decision` (PR 823), corrected in
place; nothing built or run. B1: the plain words, §4 and §6 say that on iOS the page kept is the page with its start-up guard relaxed and its
decoders on one thread (`ios-shell.md`: the relay or shared memory, not both), the guard an owner decision still open; the single-threaded
decode on an iPhone added to §Owed item 3 and step 4's cheapest thing; no iPhone at hand, so iOS stays undecided until one is. B2: step 1's
gain stated per platform net of the browser's: Android against the page's dial on `change` (`cfg.networkChange`, untimed on a phone), iOS
against nothing; that dial on the phone named as the cheapest thing for Android; Android-first argued from what it rests on; the plain words'
split corrected to `network-change.md` §8 (the OS ≤ about 0.2 s), and `S` credited to holding mobile up (*NM* §4's `S_b`). m1–m3 if a
clause each. *Checked by:* the review rereading the frames; the line-doc size step on the merged tree.

*Added by the coordinating session, 12-24 21:15 (the owner's words), taken in the same fix.* (a) **Computers do not keep the browser** in the direction under study: no product for a browser alone; how computers are served is APP-ON-COMPUTERS'. (b) **A network that blocks UDP is not a cost of
going native**: the page falls back to its WebSocket today and is the same page inside the app; keep it as one check, not among what we lose. (c) Safari's facts by their official words, fetched 2026-12-24: WebKit names the Network Information API among "features we have decided to not yet implement due to fingerprinting, security, and other
concerns, and where we do not yet see a path to resolving those concerns" (https://webkit.org/tracking-prevention/; its bug 185697 open since 2018); Apple on HTTP/3 and QUIC in apps: "To opt in, set the multipathServiceType property to .handover on your URLSession configuration, or on your NWParameters" (WWDC22 session 10078).
Fetch both again before quoting. No official sentence was found that says Safari itself does not opt in: that stays read from WebKit's source and from the runs on macOS, and is labelled so.

### NATIVE-TRANSPORT-DECISION-FIX-REVIEW (appended by NATIVE-TRANSPORT-DECISION-REVIEW, 2026-12-24)

Blind, §Reviews: B1 and B2 closed in place, nothing else changed; attack first whether Android-first still has a stated reason.

### NATIVE-TRANSPORT-DECISION-FIX-2 (appended by NATIVE-TRANSPORT-DECISION-FIX-REVIEW, 2026-12-24)

*Plan.* `docs/queue/NATIVE-TRANSPORT-DECISION-FIX-REVIEW/findings.md` B1, on `claude/native-transport-decision` (PR 823), corrected in place;
nothing built or run. In §1 and the plain words: Android's gain past noticing as a derived bound with its fixture (`S` at most about
0.2 s, its condition; `T + 2.1R` 0.20–0.57 s, *WA* §5.0; the choice of network unpriced); each outcome of timing the page's dial on
`change` and what it leads to for building on Android; if Android-first is kept when the dial is fast, say it is for building and
trying the shared Rust part where a phone is at hand, the gain being the iPhone's. Correct "by seconds" (Android only if the dial is
slow), "an app's gain there is that dial's delay at most" (noticing's gain, not the app's), and "the whole wait" on iOS (less a
native re-dial's `D_os + R + X(F)`). Simplest form: a clause each, the table's row 1 and step 1's cheapest thing in step. m1, m2 if a
clause each. *Checked by:* the review recomputing the bound; the line-doc size step on the merged tree.

### NATIVE-TRANSPORT-DECISION-FIX-2-REVIEW (appended by NATIVE-TRANSPORT-DECISION-FIX-REVIEW, 2026-12-24)

Blind, §Reviews: B1 closed in place, nothing else changed; attack first whether the recommendation now says what each outcome of the
Android dial's timing leads to.

### ASK-DEPTH-BY-LINK (appended by MESSAGES-BY-METRICS, 2026-12-24)

*Plan.* Decides: whether the browser's `askDepth` follows the link by the accepted rule D = ⌈U(1 + RTT/Tf)⌉, U 0.95
(`docs/adr/client-window-depth.md`), in place of the fixed 4. Simplest first: (1) set it from the estimates the downloader
already keeps (`goodput`, the session's RTT), clamped to [4, the server's 16 commands]; (2) a per-link table; ruled out if (1)'s
estimates are absent at the dial (then 4 until the first frame lands). The fix removes the fixed constant, adds no flag.
Checked by: a downloader test that fails at depth 4 on a 50 kB, 150 ms, 20 Mbit/s stand-in (mutated); a small-frame cell
(about 50 kB at r150) and `dbts_b1`'s sizes on the want-message rig, A against this, interleaved, pre-registered first; the
page `docs/design/protocol-metrics.md` §4 on `claude/messages-by-metrics` (PR into `claude/ideal-protocol`) corrected
with the result. Nothing on a phone or the lab host.

### ASK-DEPTH-BY-LINK-REVIEW (appended by MESSAGES-BY-METRICS, 2026-12-24)

Blind, §Reviews: attack first whether the depth reaches the server's bound or the control stream's credit, and whether 2.15 MB
frames move at all.

### ASK-DEPTH-BY-LINK-FIX (appended by ASK-DEPTH-BY-LINK, 2026-12-24)

*Plan.* Decides: the estimator that keeps `askDepth()` at the formula's 4 on large frames and at 9 on 50 kB at r150
(`docs/client/evidence/ask-depth-by-link.md` §Results, *Why the big frames overshoot*). Simplest first: (1) `Tf` as a
frame's bytes over the link's rate from bytes, not from arrival gaps, which frames on several streams at once make short;
(2) the ADR's damping (a new depth adopted when two evaluations agree); (3) the idle trip read only when nothing else is
on the wire, server side included. Ruled out by the rig: any that leaves small r150 DOWN above 0.80 of A4 or big's depth
over 5. The fix removes what it replaces. Checked by: a downloader test on 2 MB frames finishing two at a time (mutated);
small r150 DOWN and big r150 DOWN, SCROLL on the rig at `claude/ask-depth-by-link-metrics`, A4 against L, interleaved,
4 rounds, a dated rerun section pre-registered first. Also measure a JUMP after a SCROLL on big at L: what a reader pays
while the depth's frames are owed. Nothing on a phone or the lab host.
*Amended by ASK-DEPTH-BY-LINK-REVIEW (12-24):* also a downloader test that pins the bound at 16 (the clamp raised to 64 passes
today's tests), and the rerun quotes bytes sent for each byte needed per cell (big r150 DOWN 1.13 at A4, to 1.20 at L, from
the rows): `docs/queue/ASK-DEPTH-BY-LINK-REVIEW/findings.md`.

### ASK-DEPTH-BY-LINK-FIX-REVIEW (appended by ASK-DEPTH-BY-LINK, 2026-12-24)

Blind, §Reviews: attack whether the depth stays within the server's 16 commands on every fixture, and whether the rerun
kept its pre-registered rule.

### MESSAGES-BY-METRICS-FIX (appended by MESSAGES-BY-METRICS-REVIEW, 2026-12-24)

*Plan.* From `docs/queue/MESSAGES-BY-METRICS-REVIEW/findings.md` B1–B3. Decides: whether the page's recommendation
stands once its stated obstacle, its step wait and its cap are corrected. Simplest first, in
`docs/design/protocol-metrics.md` only, corrected in place (the disk-access model): (1) §3.1 (b), §6 and the plain words
take "open" as finished-and-unacknowledged, read from `SendStream::stopped()`, which `link.rs` `Media::send` already
awaits; say what duplicates stay (theory) and drop "needs an observable not found", or say from the source why
`stopped()` does not serve; (2) §1 chooses how metric 2 is scored (sum, slowest step, steps over 3 s) and the table
quotes the rows' slowest steps with the +20 %, its fixtures named; (3) §3.3 separates the cap (entries, bounds the
server) from the refill threshold (bytes: rate × (RTT + the page's turn)), counts a whole series' entries in
`wantOrder`'s order (the review's 1 998 at 2 000 frames, recomputed) and says what the page sends past the cap. Then
the recommendation and the owner decision restated, **provisional** until §6's trial if (1) holds. Removes the
frame-count rule from the page's loop. Checked by: each changed number traced; the minors m1–m5 taken if cheap.
Nothing run, no product code.

### MESSAGES-BY-METRICS-FIX-REVIEW (appended by MESSAGES-BY-METRICS-REVIEW, 2026-12-24)

Blind, §Reviews. Attack first whether `stopped()` really leaves no frame lost (a stream acknowledged and let go by the
page, named again) and whether the recommendation moved with the evidence or stayed where it was.

### MESSAGES-BY-METRICS-FIX-2 (appended by MESSAGES-BY-METRICS-FIX-REVIEW, 2026-12-24)

*Plan.* From `docs/queue/MESSAGES-BY-METRICS-FIX-REVIEW/findings.md` B1, B2. Decides: whether the page's recommendation
stands once the skip's rescue is read from the code and the recommendation follows the slowest-step score. Simplest
first, in `docs/design/protocol-metrics.md` only, corrected in place: (1) B1: §3.1's third bullet states the case's cost
from `downloader.js` `watch()` and `lost()` (the stall, then the WebSocket on an unmoved network with `fallback` set, the
product's `ts` client), and gives the simplest rule that removes it, with what it leaves (options to weigh: the page names
a let-go frame again only after its own wait bound; a want re-sent when a named frame stays unlanded past its expected
time; the server's side; or why none serves); §6's loops and refutation take it (any stall or carrier change a skip
causes refutes I); quinn's next paragraph quoted (n1). (2) B2: the recommendation and the owner decision restated from
§1's score: A unheld, A+ or neither, with the reason (the sum's +14 % on r150's SCROLL, the one rig); the claim that
theory gives I the held step cut to what §3.2 supports; A+ named as an option if it is one. (3) n2, n3 in a clause each.
Removes the "re-dial does" rescue from the page. Checked by: each line traced to the code or the rows; nothing run, no
product code; the line-doc size step on the merged tree.

### MESSAGES-BY-METRICS-FIX-2-REVIEW

Blind, §Reviews. Attack first whether the rule for a frame skipped as open has a case left that stalls, and whether the
recommendation now follows the slowest-step score.

### MESSAGES-BY-METRICS-FIX-3 (appended by MESSAGES-BY-METRICS-FIX-2-REVIEW, 2026-12-24)

*Plan.* From `docs/queue/MESSAGES-BY-METRICS-FIX-2-REVIEW/findings.md` B1. Decides: whether §6's page loop leaves any
frame owed with no want to carry it. Simplest first, in `docs/design/protocol-metrics.md` only, corrected in place:
(1) §6's "on fail, stop, timeout, decoder lost, cache let go" sends the want (at most one an animation frame) when the
frame is still wanted, so the after-a-want rule covers the skip that follows; or say from `downloader.js` why a want
already goes up there. §3.1's third bullet and the plain words follow in a clause. (2) n1 (the rule's trigger fires for
frames merely queued) in the same line if cheap: the trigger that sees only a skip, or why not. (3) n2–n4 in a clause
each. Removes nothing else. Checked by: each line traced to the code; nothing run, no product code; the line-doc size
step on the merged tree.

### MESSAGES-BY-METRICS-FIX-3-REVIEW

Blind, §Reviews. Attack first whether any event that makes a frame owed again now sends a want, and whether the rule's
trigger still fires for a frame not skipped.

### MESSAGES-LIST-OR-RANGES (the coordinating session, 2026-12-24)

*The owner:* an ordered list of indexes is not the same as ranges, and each should be analysed on its own; the count of messages did not make sense to them, since a list batches; for a long series they thought of a range and a new list once everything has arrived. *Decides:* the form of the one message, if the list is built.
*Plan.* Theory, on the metrics already fixed (none re-weighted). (1) Three forms, each at its best: indexes only; ranges in the exact order; **the window in the exact order, then the rest as at most two ranges**, ahead and behind (the coordinating session's suggestion: a still reader's 2 000 frames in the exact order are 1 998 ranges, in this form a window's worth and two). For each: entries and bytes by window, series length
and group length 1 and 8; what the server can read ahead; what order is lost and what a reader would feel of it; the refill it needs; the rules a newcomer must learn. (2) The refill: waiting for everything leaves the link idle for a round trip each time; sending the next list while about a round trip's bytes are still owed does not. The rule in bytes, with its worst case. (3) **The message count, explained:** the trial's frames were single (groups of 1, about 2.1 MB) and the reader stepped one frame at a time, so a step lacks one frame and there is nothing to batch; the turn re-sent a list whose frames were already owed. Give the counts for real gestures, one step to twenty
frames in a round trip, groups of 1 and 8, today against each form. (4) **Today's own pace problem:** with four asks owed the page holds a new one until a frame lands, and the server then serves the other three first (four frames of 2.15 MB are 3.4 s at 20 Mbit/s, derived); the slowest step at 150 ms was 2.7 to 3.1 s today against 1.2 to 1.8 s for the held list, at 40 ms 0.9 to 1.2 s for both (measured, the trial's rows). Say from the rows and the code what those slow steps waited for.
(5) What the trial of §6 must then hold: a groups-of-8 cell, a cell of several frames a gesture, small frames. *Checked by:* counts from a script over `wantOrder`, kept in `lab/`; each number traced. No product code.

### MESSAGES-LIST-OR-RANGES-REVIEW

Blind, §Reviews.

### APP-RESOURCES-THEORY (the coordinating session, 2026-12-24)

*The owner:* a theoretical investigation of the resources, for the app routes. *Found:* `routes-compared.md` counts copies and threads per route; no page says where the memory, processor time and battery go. `client-cost-emulated.md` (unreviewed) measured the page kept at 1.98 × Compose's peak memory and 1.73 × its processor on one emulator with software paint, and Chrome the same as the page. *Decides:* whether the page kept is affordable on a phone, and which of its costs we can remove.
*Plan.* Phones first, Android and iOS apart, one frame per route family (the page kept by link; React Native; Flutter; Compose; full Rust). (1) **Where every megabyte is** for one named series: the process or processes, the engine at rest, each decoder's heap and scratch, compressed frames, decoded frames, each copy on the way to the screen, textures; each part from the code (read), a vendor's page (source) or derived; what is not known is said. (2) **Where every millisecond of processor time is** per frame: receive and decrypt, the local link, decode (one thread or several, SIMD or not, WebAssembly against native, with a source), conversion, upload, paint; and at rest. (3) Battery, from (2) and the radio: what differs by route and what does not.
(4) Explain the emulator's 1.98 × and 1.73 × by parts, and say what a phone would change (software paint first). (5) Which limits kill the app: iOS's per-process limits and the web content process's, Android's. (6) What of the page's cost can be removed with the page kept, each with its saving (derived) and its size in code, among them the decoders' scratch never released and the budget that follows the device (`memory-that-follows-the-device.md`). (7) The predictions a phone sitting would refute, with the bound that would rule the page out, for PHONE-PLAN-NATIVE's app cell, which today has none.
At the top, half a page in plain words. *Checked by:* the parts sum to the emulator's totals within a stated error, or the gap is named. Nothing built or run.

### APP-RESOURCES-THEORY-REVIEW

Blind, §Reviews. Attack first the parts with no source.

### APP-COST-PARITY-FIX (appended by APP-RESOURCES-THEORY, 2026-12-24)

*Found* (`docs/app/evidence/resources-by-route.md` §Defects on `claude/app-resources-theory`): D1 `lab/app-client-cost/costs.py` subtracts every pid's ticks in the first sample, so a cold-started app already in it loses its launch (Compose rounds 1 and 5, Chrome round 2): C's "two values"; re-derived from the committed samples K ÷ C is 1.71 × (1.65–1.80), not 1.73 × (1.65–3.56). D2 `client-cost-emulated.md` §The arms says K uses "the app's QUIC"; `serve.sh` runs QUIC in `loopback-relay` on the runner, so K's processes pay neither QUIC nor TLS. D3 the Compose trial's `Store::new(frame_bytes * count)` holds the whole series where the page holds 256 MiB, so a series past 256 MiB compares budgets.
*Plan, simplest first.* (1) `costs.py`: ticks counted from zero for every pid absent from a sample taken before the launch, the provider's persistent processes as now; its test mutated. (2) The page's ratios re-derived from the committed rows (no rerun), its §The arms corrected in place with the date, D1 explained in §Results. (3) The trial's store bounded at the page's 256 MiB (one line, the constant named after `VIEW_MEMORY`), on `claude/app-trial-compose` by a draft PR there if that branch is the cell's, else noted for the phone cell; it removes the series-sized store. Nothing run on a phone. *Checked by:* the re-derived ratios match the resources page's within rounding; the mutated test fails.

### APP-COST-PARITY-FIX-REVIEW

Blind, §Reviews. Check the re-derivation from the raw samples first.

### APP-ON-COMPUTERS (the coordinating session, 2026-12-24)

*The owner:* a reader with only a browser is not served in the direction under study, so computers need an app; Electron is one option, there are others; its own investigation. Phones stay first: this must not shape the phone's design, only say whether the same page and network part carry over. *Decides:* how computers are served, and when it must be decided.
*Plan.* One frame for each: Electron; Tauri 2; the system's web view held directly (WebView2, WKWebView); a browser with a small local program; the phone's app run on the computer (an iPad app on a Mac, for one); no computers in the first version; and the browser kept for computers only, as the option the owner leans against, with its cost stated plainly. Each: how it works; what engine decodes and paints (Electron brings its own Chromium on every system; a Mac's system web view is Safari's engine, whose graphics failed on test runners); whether the network part is the phone's, in what language; memory, size and update; signing and installing on managed hospital
computers; Windows, macOS, Linux; does a computer change network often enough to need the native part at all (a laptop on Wi-Fi, a wired workstation); pros, cons, what would refute it. Reuse `app-shell-options.md` and READERS-DEVICES' page (Windows leads on computers in public counts; two requirement sheets name Windows 11). Every claim about a platform quoted from its official page. Theory only. At the top, half a page in plain words.

### APP-ON-COMPUTERS-REVIEW

Blind, §Reviews.

### SIMPLIFY-AT-NATIVE (the coordinating session, 2026-12-24)

*The owner:* the first ask in the address is not needed over our own QUIC, so it may be worth planning the simplification at that point. *Decides:* what is removed when, so that native makes the product smaller and not a second one beside the first. *Plan.* A list, no code: each piece that exists only for WebTransport or a browser alone (`?ask=`, the transport file and its certificate hash, the HTTP/3 session layer, the lab's switches, `end_stream` and `end_session`, the second lossless session, the page's re-dial and its timers),
with: its lines on each side; what still uses it (the page's WebSocket fallback inside the app; the released web viewer until it is retired); the condition that lets it go; and whether the way back to WebTransport would want it again. Then the order, and what can go **now**, before native. Rule out keeping two ways of saying one thing. The opening ask in particular: one definition of the ask, carried in the address where there is no session yet and as the first message where there is.

### SIMPLIFY-AT-NATIVE-REVIEW

Blind, §Reviews.

### SIMPLIFY-AT-NATIVE-FIX (appended by SIMPLIFY-AT-NATIVE-REVIEW, 2026-12-24)

*Plan.* From `docs/queue/SIMPLIFY-AT-NATIVE-REVIEW/findings.md` (B1, M1–M3, m1), read at `a241c0f99`. Decided: §7's table, its order and the table's row 7 only; nothing else in `decision.md`. Simplest first.
(B1) The recycle is also `cfg.networkChange`'s `"recycle"` arm (`downloader.js:708`, `lab/session-survival/page.js:29–30`): §7 says which of (a) `recycle()`/`startRecycle()` kept for that arm, only the byte-budget trigger, its `consumer.js` key, the clause and `--stall-after-bytes` going now; or (b) the `"recycle"` arm going with them, the change keeping one answer, with the evidence that lets it go (Owed item 4 names `"redial"` only; `docs/transport/evidence/network-change.md` §6 on its branch). Rules out (b) if any owed run or open question still asks for the arm.
(M1) `--stall-after-bytes`'s users named (`recycle_cells.sh` and its `reactive` cell, the server's tests, the absence check), the "contract suite" clause corrected. (M2) `--opening-ask`'s bare callers named (`lab/page-open/run.mjs`, `lab/scripts/first_ask_cells.sh`, `first_ask.rs`). (M3) `end_stream`'s receivers and asserting clauses named. (m1) "two readers and two writers", the lab's named.
Each correction in place and dated; SIMPLIFY-NOW's brief here changed to the same lists in the same push. *Checked by:* each list re-read by `git grep` at the fix's base, the line doc's size on a scratch merge into `claude/app-options`.

### SIMPLIFY-AT-NATIVE-FIX-REVIEW

Blind, §Reviews: B1, M1–M3 and m1 closed against the code; nothing else in §7 changed; SIMPLIFY-NOW's brief matches §7.

### SIMPLIFY-NOW (appended by SIMPLIFY-AT-NATIVE, 2026-12-24; held for the owner's yes)

*Found* (`docs/app/decision.md` §7 on `claude/native-transport-decision` at `fe084e836`, corrected by SIMPLIFY-AT-NATIVE-FIX 2026-12-24): pieces no client uses, each a second way or a dead one: the downloader's byte trigger `recycleAtBytes` with `--stall-after-bytes` and the clauses `aSessionNearItsBudgetIsReplaced` and `aRecycledSessionTakesTheOwedAsk` (no page sets it); `--opening-ask` (no script passes `false`); `frame:N` in the server's address reader and in `lab/loopback-relay`'s, which still serves it after the server retired it; the address's `fill:A-B`, read twice and written twice in the product, twice more by the lab. **Not here:** `recycle()`/`startRecycle()`, kept for `cfg.networkChange`'s `"recycle"` arm (owed runs ask for it: `frames-over-http3.md`'s smallest trial, `network-change.md` §6 measurement 3); `end_stream`, sent by the wake before *Lossless* (`lab/proposals/r3_arm.sh:24`), held until that wake's phone run or the owner drops it.
*Plan, simplest first.* (1) The byte trigger gone: `downloader.js:280`, `consumer.js`'s `recycleAtBytes`, `lab/session-survival/page.js`'s `recycle=N`, both clauses (`dispatch-rig.ts:1653`, `1917`); their claims on `recycle()` the change tests lack (the owed ask re-asked on the new session, nothing that arrived asked twice) moved to a `networkChange: "recycle"` test in `downloader.test.mjs`; `recycle()`'s doc line reworded to the change. `--stall-after-bytes` gone with its users: `lab/session-survival/recycle_cells.sh` and its cells (retired, README line 62), `server.rs:2315–2325`, `main.rs:135`, `162`, `170`, `check_telemetry_absent.sh:42–44`, `server/Cargo.toml`'s and `lab/disk-access-bench/arms/*.patch`'s context line, `server/README.md:151`. `docs/ARCHITECTURE.md` §Recycling before the stall corrected in place: the byte trigger retired, and "not reproduced" corrected by `docs/transport/evidence/safari-session.md` (a stall by frames on macOS 15). (2) `--opening-ask` gone, the address read always; its bare callers edited: `lab/page-open/run.mjs:209`, `lab/scripts/first_ask_cells.sh` (211, 226, 255, 256, 292, 293), `first_ask.rs:33`'s doc line; the server's fixtures that set `opening_ask: false` (`server.rs:626`, `844`) and `main.rs:98–99` rewritten, each test that relied on the ask being off re-read. (3) `fill:A-B` parsed and printed once in `common/fod` beside `StreamFrames`, with a round-trip test; the server and the relay call it (the relay's `frame:N` gone), `wire.ts` its TypeScript copy; the lab's writers (`cold_fill.rs:110`, `first_ask.rs:162`) and the test stub's reader (`client/transport/ts/test/stub.ts:40`) call or match it. Each step its own commit, each new or changed test mutated. *Checked by:* `scripts/gate.sh` green, the docs that name each piece corrected in place, a line each in the PR of what it removes; the lab scripts the gate does not run named as unrun. Nothing on the address message for raw QUIC: that is native's.

*Steps 4–5, added by LEFTOVERS-CENSUS (2026-12-25), the same files* (`docs/lab-only-in-the-product.md` on `claude/leftovers-census`, draft PR 851): (4) the server's levers with no runner gone: `--fill-resumes-after-asks` (`lab_levers.rs:33–35,53,75,93,154–155`; its branch `planner.rs:77,87,93–94,120` and tests `419–469`; `server.rs:228` and its test `3091–3099`; `main.rs:137,164,174`; `server/README.md:153`) and `--hold-sessions` (`lab_levers.rs:16–18,48,145–146`; its branch `server.rs:129` and test `2288`; `main.rs:135,162,169`; `server/Cargo.toml:25`; `server/README.md:150`; the absence check's pattern `server/scripts/check_telemetry_absent.sh:42,44`), the two `lab/disk-access-bench/arms/*.patch`'s context lines refreshed; their closed results stay in their docs. *Corrected 2026-12-25 by LEFTOVERS-CENSUS-FIX:* `--advise-tile-names` is out of this step, kept while PR 648's run is owed (its arm A2, `lab/disk-readers/run.sh:40` on `claude/disk-readers`); the file list was the census's, `link.rs` wrong. (5) the threaded decoders' hooks out of the product: `av1-dav1d.js:16` opens with `1`; `mainScriptUrlOrBlob` gone from `av1-dav1d.js:15` and `htj2k.js:37–38` (its comment too), the lab's threaded variants (`lab/av1/delivery/total-time/run.mjs:103`, `top-first/run.mjs:104`) given it by a lab loader, and the contract's flip check as two one-line glue files, `flip-glue-first.js` and `flip-glue-all.js`, each `var OpenJPHModule = async (o) => (await import("/client/contract/flip.js")).flipped(o, <every>)` over one module holding `flip-glue.js`'s body, the rig's two runs (`dispatch-rig.ts:775,778`) pointed at them and run (if the dynamic import is refused, the two files each carry the body) (*corrected 2026-12-25 by LEFTOVERS-CENSUS-FIX:* this said `flip-glue.js` reads `?all` from its own URL, which a glue evaluated as a function body in a module worker cannot); `dav1d_wrap.c`'s `threads` and the `simd-mt` build kept (the owner's word on the dav1d tooling, 2026-10-16). Not here: `pixels: "shared"`, which the phone sitting's cell M decides. Each step its own commit; each changed test mutated; the lab scripts the gate does not run named as unrun.

### SIMPLIFY-NOW-REVIEW

Blind, §Reviews: nothing a client still sends removed; each mutation's failure seen.


### ZERO-RTT-AT-OPEN (appended by ZERO-RTT-ARM-REVIEW, 2026-12-24)

*Found:* `docs/queue/ZERO-RTT-ARM-REVIEW/findings.md` M2: decision §3 gives the open "one `R` when the first answer fits ... otherwise nearly nothing", but its source `reconnect-0rtt` §(a) gives "0-RTT request with a token valid for this IP | 1, no cap": an app opened again on a network it used before could get its first frame one `R` sooner whatever its size (*theory*). *Decides:* whether the decision page's 0-RTT answer stays "not now" once the open is weighed.
*Plan, simplest first.* (1) Correct §3 and its table row in place (dated, the old sentence kept as corrected): the open with a token valid for its address, the three server changes it needs (`bloom` the one that matters here; the table's "two" made three, m2) and the client's token store (quinn keeps two by server name); what decides it: how often a reader opens on an address it used before, and the open's wait split on a phone (owed, named in §Owed). If no measured open wait exists to give the share, say so and leave "not now" standing, *provisional* on that. (2) In the same section, findings M1 (`F` re-dials with a frame owed; ≈ 0 there for the stated reasons), m1 (a replay's cost is up to the send window held to the handshake timeout, no more than any dial on the native ALPN) and n1 (2–8 % is Wi-Fi lost's), a clause each. Nothing built or run; the line-doc size step on the merged tree.
*Checked by:* the review finding each quote at its pin and recomputing each number. Ends with the plain-prose explanation for the owner.

### ZERO-RTT-AT-OPEN-REVIEW

Blind, §Reviews: quotes at their pins, the token's validity per address read in quinn-proto 0.11.19, nothing outside §3, its table row and §Owed changed.

### APP-RESOURCES-THEORY-FIX (appended by APP-RESOURCES-THEORY-REVIEW, 2026-12-24)

*Found* (`docs/queue/APP-RESOURCES-THEORY-REVIEW/findings.md`): B1 R1's "over 6 × … or over 600 MiB" does not follow from its derivation (the emulator's 410.2 + the transient 131.6 is 541.8 MiB, 5.4 ×) and leaves 5–6 × neither predicted nor refuting; M1 `dbts_a1`'s coded size is 34 MB in `switch-designs.md` and 67.8 MB in `docs/av1/snr-preview.md` §3, the page uses one for `dbts_a1` and the other for `dbts_b1`; M2 the quotes said to be in `raw/memory-window-by-device-sources.md` §8–§9 are mostly not; M3 R3 "at most 1.71 ×, and 1.3–1.9 ×", 2.2 × underived.
*Plan, simplest first.* (1) M1: the coded size of each series from the bundle the emulator run served (read its input's size; no run), one figure per series, §1's cache, ring and residual rows and §6's saving redone from it. (2) B1: R1's bound re-derived from (1), or stated as a choice with its reason (a kill, a ceiling's headroom), the refuting range touching the predicted one; one line on how it sits beside A3's 2.5 ×. (3) M3: one predicted range and a refuting bound derived from it. (4) M2 and m1–m5 of the findings, in place, dated. Nothing built or run. *Checked by:* each changed number recomputed in the commit message's terms from the committed rows; nothing outside the page and its line doc changed.

### APP-RESOURCES-THEORY-FIX-REVIEW

Blind, §Reviews: B1, M1–M3 and m1–m5 closed or answered, every changed number recomputed from the run's rows, the coded size found in the bundle the run served, nothing else in the page changed.

### APP-FEATURES-BY-ROUTE (the coordinating session, 2026-12-24)

*The owner:* every single thing our web app needs should have been searched for in every app route, to see which support it; it bears directly on the decision. *Found:* parts exist (`ways-into-an-app.md` §3 our modules and the browser features they use, and its frames; `app-shell-options.md` §2, on isolation mostly; `docs/decode/engines.md` by browser), no page crosses all the needs with all the routes. *Decides:* which routes can carry the product, and what each would lose. *Plan.*
(1) **The needs, from the code at the release's tip,** each with its file, whether the product needs it today, only a lab does, or a wanted next step does, and what happens without it: module workers, `OffscreenCanvas` in a worker, WebGL2 and `R16UI` textures, WebAssembly and its SIMD, a decoder on several threads (shared memory, isolation), WebCodecs by codec and in a worker (AV1 on hardware by chip), the origin's private file system and its quota and eviction, streams, transferable buffers, `WebTransport` and `WebSocket`, memory for one page and what happens at the limit, `navigator.connection`, `online`, page visibility and what is frozen in the background, timers in a worker, storage of the preset, high bit depth and wide colour on the
canvas, screen refresh rate, pinch and pointer events, full screen, wake lock, the report sent when the page closes, sign-in and cookies, links that open the app. Add what the code shows and this list lacks.
(2) **The routes:** the page kept, split by how it is served (the app's scheme; a server on the phone's loopback; our server over https) and by the link to the native part (loopback socket, scheme, message port, shared memory), on Android WebView and WKWebView; a Trusted Web Activity; Tauri, Capacitor; React Native, Flutter, Compose, .NET MAUI, full Rust, for which a need reads "the native counterpart"; Electron and the browsers of today as controls. iOS 26 and 27, Android WebView current and the oldest we would take.
(3) **Each cell:** yes, no, partly or not known; its source (the platform's own page quoted, a run of ours named, or theory); what it costs to do without. Not known is a result: list them, they are the probe's cases. (4) At the top, half a page in plain words: the needs that rule a route out, the pairs of needs that cannot be had together, the cells that would change the decision. *Checked by:* every "no" and every cell that rules out a route has an official source or a run. Theory and reading only.

### APP-FEATURES-BY-ROUTE-REVIEW

Blind, §Reviews. Attack first the needs missing from the list (read the code for them) and each cell that rules out a route.

### APP-FEATURES-BY-ROUTE-FIX (appended by APP-FEATURES-BY-ROUTE-REVIEW, 2026-12-24)

*Found:* `docs/queue/APP-FEATURES-BY-ROUTE-REVIEW/findings.md`: B1 (`Promise.withResolvers`, called at the viewer's start, needs WebView 119; §2's floor of 109 is wrong; five more built-ins absent from §1), B2 (n2 on WebKit: Safari loses the view worker's WebGL2 context on every runner round, the hand-off is proposed and not built, a device's answer not known; the context-loss need missing), M1 (`prefer-software` left out of n6, n7), m1 to m4. *Decides:* that the page's floor and its list of cells that could change the decision are true.
*Plan, simplest first.* Correct the page in place on `claude/app-features-by-route`, each change dated and labelled: (1) B1: §2 and §In short give the floor from the built-ins the code calls, each with its file and MDN first version (rows added to `bcd.py`, `bcd.txt` regenerated from 8.1.14); (2) B2: n2's I-net and I-app cells "partly" with the two runner pages and VS cited, the case added to §In short and §6, the need "WebGL2 context lost and restored on an `OffscreenCanvas`" added to §1 and §3; (3) M1 in n6, n7 and §6 item 1; (4) m1 to m4 and `docs/app/README.md`'s line. Nothing else changes. *Checked by:* each change against the finding it closes; `bcd.txt` recomputed. Ends with the plain-prose explanation for the owner.

### APP-FEATURES-BY-ROUTE-FIX-REVIEW

Blind, §Reviews. Attack first whether the floor now follows from every built-in the product's files call, and whether B2's cell names what a device must answer.

### APP-FEATURES-BY-ROUTE-FLOOR-FIX (appended by APP-FEATURES-BY-ROUTE-FIX-REVIEW, 2026-12-24)

*Found:* `docs/queue/APP-FEATURES-BY-ROUTE-FIX-REVIEW/findings.md`: B1 (`URL.canParse`, `client/viewer/list.js:90` at each load of the series list and `dial-link.js:62`, needs WebView 120; the page's 119 is wrong), m1 (n34's "then lost again" is not in its source), m2 (top-level `await` partial on iOS to 26.6), m3 (a loss before the first paint), m4 (§6 item 11's device check has no pass), m5 (Lockdown Mode stated as fact outside the page's body), m6 (`new Function` and a content policy). *Decides:* that the page's floor follows from every call in the product's files. *Plan, simplest first.* Correct the page in place on `claude/app-features-by-route`, each change dated and labelled as C1 to C5 are: (1) B1: 120 in §In short, §2, n35's §1 and §3 rows, `docs/app/README.md`'s line and the owner's paragraph, `URL.canParse` in n35 with its files, a row added to `bcd.py` and `bcd.txt` regenerated from 8.1.14; (2) m1 to m6 as the findings word them. Nothing else changes. *Checked by:* the findings' `scan.py` rerun on the product's files: no call past 120 or 26 but n12's and n35's; each change against the finding it closes. Ends with the plain-prose explanation for the owner. APP-FEATURES-PROBE writes the same branch: pull before each push.

### APP-FEATURES-BY-ROUTE-FLOOR-FIX-REVIEW

Blind, §Reviews. Attack first the floor (rerun `scan.py`, and read for what a name scan misses: a property read, a constructor option, CSS that hides a control); then m1 against `where-safari-holds-the-asks.md` §13.

### APP-FEATURES-BY-ROUTE-CSS-FIX (appended by APP-FEATURES-BY-ROUTE-FLOOR-FIX-REVIEW, 2026-12-24)

*Found:* `docs/queue/APP-FEATURES-BY-ROUTE-FLOOR-FIX-REVIEW/findings.md`: B1 (`client/viewer/index.html:64` lays the slice slider out by `writing-mode: vertical-lr` on a range input, which MDN gives WebView 124, 121–123 without range sliders; on 120–123 the slider is horizontal in a 2 em column; one finger on the picture still scrolls the slices; §1 has no CSS need and the floor statement names no such cost), M1 (`viewport-fit=cover`, `index.html:5`, WebView 135; the bar placed by `env(safe-area-inset-*)`), m1 to m3. *Decides:* that the floor statement holds for the page's CSS as for its calls.
*Plan, simplest first.* Correct the page in place on `claude/app-features-by-route`, each change dated and labelled as C1 to C7 are: (1) B1: a need n36, "the CSS the controls need" (the vertical range slider, `viewport-fit`, `@starting-style`, `::-webkit-slider-*`), its §1 row with files and §3 cells from MDN 8.1.14 (rows added to `bcd.py`, `bcd.txt` regenerated); then either the floor 124 in §In short, §2, `docs/app/README.md` and the owner's paragraph, or 120 kept with the slider's cost on 120–123 named there, whichever the page's own rule for "done without at a cost we can name" gives, the choice said; (2) M1 as a cell per route, the edge-to-edge consequence labelled *theory* unless Android's own page is quoted; (3) m1 to m3 as the findings word them. Nothing else changes; the product's code is not touched. *Checked by:* the review's `scan2.py` rerun; each change against its finding. Ends with the plain-prose explanation for the owner. APP-FEATURES-PROBE writes the same branch: pull before each push.

### APP-FEATURES-BY-ROUTE-CSS-FIX-REVIEW

Blind, §Reviews. Attack first the floor statement against the CSS (rerun `scan2.py` over its `files.txt`, read each row past the floor), then whether the slider's cost is named wherever the floor is.

### APP-FEATURES-PROBE (the coordinating session, 2026-12-24)

*Decides:* the not-known cells of APP-FEATURES-BY-ROUTE that an emulator or a simulator can answer. *Plan.* One page that tests each need by using it (not by looking for its name) and reports a row; run in each route that can be built with what `lab/devices/` already has (the Android and iOS shell probes first), on the current Android emulator and WebView and on iOS 26 and 27 simulators, in the CI jobs those probes use, with today's Chrome and Safari there as controls; three rounds. Behaviour only: no speed, no memory limit, no hardware decoder is concluded from it, and each such cell stays "owed on a device". The same page is kept for the phone sitting (PHONE-PLAN-NATIVE's app cell), one tap to run. Pre-registered from the matrix, each cell with what the page expects.

### APP-FEATURES-PROBE-REVIEW

Blind, §Reviews.

### APP-FEATURES-PROBE-2 (appended by APP-FEATURES-PROBE, 2026-12-25)

*Found:* `docs/app/evidence/features-by-route/probe.md` §Results, iOS: on the iOS 26.5 simulator every WKWebView route and Safari complete QUIC and TLS with `wt_server.py` (aioquic 1.2.0, draft 02) and refuse the session before its CONNECT (18 handshakes, no request), while Chrome and WebView carry 32 MiB from it; and `features-by-route.md` §6 items 11 to 13 were added after the probe's protocol. *Decides:* whether the page's own WebTransport works in WKWebView (n12 on iOS), and items 11 to 13 on a simulator or emulator.
*Plan, simplest first.* (1) Read what WebKit asks of a server's SETTINGS before its CONNECT (WebKit's source at the 26.5 tag, quoted) against what aioquic sends; then the probe's `webTransport` case on iOS 26.5 against the product's `series-server` (wtransport 0.7, `cargo build -p series-server` on the Mac), the same three routes, three rounds; if refused there too, the error and the server's log are the result. (2) Items 11 to 13 each as §6 words them, with the harness their source pages name (`where-safari-holds-the-asks.md` §13; Lockdown Mode where a simulator can set it, else *device*; a WebView 120 to 123 build on the emulator), each pre-registered before its run. Behaviour only, as the probe's.
*Checked by:* the review re-reading the WebKit quote at its pin and each row against its protocol line. Ends with the plain-prose explanation for the owner.

*Note (APP-FEATURES-PROBE-REVIEW, 2026-12-25 02:05):* `docs/queue/APP-FEATURES-PROBE-REVIEW/findings.md` B1: the 18 "handshake done" lines are aioquic's `ProtocolNegotiated` (the ALPN chosen, before the client checks the certificate); a client refusing the certificate logs the same (*measured*, wrong hash on desktop Chrome). Before reading SETTINGS, tell the certificate apart: the server logs the client's Finished and its close (`HandshakeCompleted`, `ConnectionTerminated`, the form in that page's `runs/log-patch.diff`), and the hashes arm runs once without the run's CA in the keychain (m1).

### APP-FEATURES-PROBE-2-REVIEW

Blind, §Reviews: the quotes at their pins, each cell against its pre-registered line, the server named in every iOS row.
### APP-FEATURES-PROBE-FIX (appended by APP-FEATURES-PROBE-REVIEW, 2026-12-25)

*Found:* `docs/queue/APP-FEATURES-PROBE-REVIEW/findings.md` B1: `probe.md`'s "QUIC and TLS complete ... refused before its CONNECT" and "18 completed handshakes" (and §7's "after the handshake") rest on a log line printed when the server picks the ALPN; a refused certificate leaves the same log (*measured*). *Decides:* whether iOS 26.5's WKWebView and Safari refuse the stand-in's certificate or something after it.
*Plan, simplest first.* (1) If APP-FEATURES-PROBE-2 has already logged the client's Finished and its close on iOS 26.5 and corrected the sentence, check that against its rows and correct only what is left. (2) Else: `wt_server.py` prints on `HandshakeCompleted` and `ConnectionTerminated` (its error code and reason) besides today's line, which is renamed for what it is (the form in `runs/log-patch.diff`; nothing else changes); the iOS job run once, three rounds, as the protocol; `probe.md` §Results iOS, the verdict and §7 corrected in place, dated, the old words kept struck as `disk-access.md` §2 does. (3) The minors m1 to m3 of the same page, in the same edit. Behaviour only.
*Checked by:* the review reading each iOS row's log for a Finished or a close, and one mutant (a wrong hash) showing the close. Ends with the plain-prose explanation for the owner.

### APP-FEATURES-PROBE-FIX-REVIEW

Blind, §Reviews: each corrected sentence against the new log lines, the mutant redone, nothing else in `wt_server.py` changed.

### APP-ORIGIN-LISTED (appended by APP-FEATURES-PROBE-2, 2026-12-25)

*Found:* `features-by-route/probe.md` §Results 2 and 3: WKWebView on iOS 26.5 sends a page's app-scheme origin, `probe://app`, with its CONNECT, and `series-server` with no `--allow-origin` refuses it, "session refused: origin not allowed" (3 of 3), while I-net and Safari carry 32 frames exactly; with `--allow-origin probe://app` I-app carries them too (run 51706396155, 3 of 3). *Decides:* nothing new in code; the server's rule (`docs/WIRE.md` §Which pages may dial) already has the list. *Plan, simplest first.* (1) Add one row to that table and one sentence: a page an app serves on its own scheme (WKWebView's `probe://app`, Tauri's `tauri://localhost`, Capacitor's `capacitor://localhost`, Android's `https://appassets.androidplatform.net`) is on no host the session dials, so the app's origin is listed; and that an app-scheme origin is any app's to send, so the list admits it and guards nothing (*derived*). (2) The deployment's start line (`deploy/README.md`) names the flag for an app build, no default added. No code change; if the owner wants the default changed, that is a decision row, not this one. *Checked by:* the review reading the new row against `origin.rs` and the run's log.

### APP-ORIGIN-LISTED-REVIEW

Blind, §Reviews: the row against `server/src/transport/origin.rs` and the run's `series-server` logs; nothing else in WIRE.md changed.

### APP-ORIGIN-LISTED-FIX (appended by APP-ORIGIN-LISTED-REVIEW, 2026-12-25)

*Found:* `docs/queue/APP-ORIGIN-LISTED-REVIEW/findings.md` B1: `Origins::SameHost` compares hosts and ignores the scheme, so `capacitor://localhost` dialling `localhost:4433` is admitted with no list (measured on `origin.rs` compiled as is), while the new row says 403 and the paragraph says "on no host it dials". *Decides:* nothing in code. *Plan, simplest first.* (1) The row's default cell reads "403 unless its host is the dialled one (then the row above: `capacitor://localhost` dialling `localhost`)", and the paragraph's "on no host it dials" becomes "usually on no host it dials". (2) m1: name Capacitor's Android default `https://localhost` beside the iOS one, quoted from capacitorjs.com/docs/config. No other line moves. *Checked by:* a test case in `origin.rs`'s `by_default_a_page_on_the_dialled_host_is_admitted` for `capacitor://localhost` dialling `localhost:4433` (true) and `probe://app` dialling another host (false), mutated, if the row adds it; else the review recompiles as the findings did.

### APP-ORIGIN-LISTED-FIX-REVIEW

Blind, §Reviews: B1 and m1 closed against `origin.rs`; nothing else in WIRE.md changed.

### WKWEBVIEW-PAINT-STEPS (appended by APP-FEATURES-PROBE-2, 2026-12-25)

*Found:* §6 item 11 of `features-by-route.md` (n2, n34: `where-safari-holds-the-asks.md` §13's steps in WKWebView) was not run by APP-FEATURES-PROBE-2: its driver is `safaridriver`, and WKWebView has no WebDriver. *Decides:* whether I-app's view worker holds about 15 s after a paint, as Safari on macOS runners does, on the iOS 26.5 simulator. *Plan, simplest first.* (1) The product's viewer copied into the iOS shell probe's page directory as `page.sh` copies the probe, with §13's step sequence run by the page itself from a query (`?steps=after-restore`), its beats and the draw counts posted as rows to `serve.py`; the fixture of §3 served by `series-server` with the app's origin listed (APP-ORIGIN-LISTED). (2) Pre-register §13's bound unchanged ("all 7 steps after the restore paint, and the view worker's longest silence from the first of them is under 2 s"), I-app and I-net, three rounds, seeded. Behaviour only: a simulator paints in software, so a pass does not say what an iPhone's GPU does. *Checked by:* the review reading each round's beats against the bound. Ends with the plain-prose explanation for the owner.

### WKWEBVIEW-PAINT-STEPS-REVIEW

Blind, §Reviews: each round's beats and silences recomputed from the raw rows against §13's bound.

### WKWEBVIEW-PAINT-STEPS-FIX (appended by WKWEBVIEW-PAINT-STEPS-REVIEW, 2026-12-25)

*Found:* `docs/queue/WKWEBVIEW-PAINT-STEPS-REVIEW/findings.md` B1: in run 51711966549 order 6 (frames from the store, first picture 454 ms) the first key moved nothing (seven keys, six slices, `owed` `7 / 80`; *measured*); `client/viewer/viewer.js` registers every reader control (keys :168, wheel and drags :176–:210, resize :211) after `await connectView()` (:108) and `await pairing` (:110), so a picture painted before they resolve ignores the reader (*derived*, the same on `claude/release-v0`). Results 4 calls both of order 6's unshown steps superseded frames, and Verdict 4 says nothing is to be done. *Decides:* whether a first picture shown early can be stepped at once. *Plan, simplest first.* (1) Correct in place (the model: `docs/adr/disk-access.md` §2): Results 4's order 6 line, Verdict 4's *Found* bullet, the review's minor m1 (Results 5's `cleared.log` sentence), on `claude/app-features-by-route`. (2) On a new branch from `claude/release-v0`: the controls' block moved above `await connectView()`, where `view` already exists, nothing added (no flag, no queue of early keys); what it removes is the window in which a painted picture ignores the reader. Ruled out if a handler needs what the awaits give (the pair, the exact series): then that handler alone stays after them, named. A browser test that a key pressed while the dial is held moves the view, mutated (the block put back after the awaits: it fails). `scripts/gate.sh`, the draft PR into `claude/release-v0`; CI's run read. *Checked by:* the review rerunning the test and its mutant, and reading the diff for anything moved that needed the awaits.

### WKWEBVIEW-PAINT-STEPS-FIX-REVIEW

Blind, §Reviews: the correction in place against the rows, the test and its mutant rerun, the moved block read handler by handler. Ends "ready to merge: branch, commit" (each branch) or fix rows.

### WKWEBVIEW-PAINT-STEPS-FIX-2 (appended by WKWEBVIEW-PAINT-STEPS-FIX-REVIEW, 2026-12-25)

*Found:* `docs/queue/WKWEBVIEW-PAINT-STEPS-FIX-REVIEW/findings.md` B1: in the on-demand preset (order 6's, its status line `on demand`) the view paints frame 0 from the store by itself, and after the awaits `client/viewer/viewer.js:211` (`claude/viewer-controls-early` `aedcfc11b`) runs `showFrame(0)`; a key pressed while the dial is held now moves the view, and the page then moves it back to slice 1 (*measured*, the review's `ondemand-probe-1.mjs`, 2 of 2: `"2 / 8 · …"` then `"1 / 8"`). The fix's test runs the default preset and cannot see it. *Decides:* as WKWEBVIEW-PAINT-STEPS-FIX's, whether a first picture shown early can be stepped at once, now in every preset. *Plan, simplest first.* (1) On `claude/viewer-controls-early` (pulled first): `showFrame(0)` becomes `showFrame(view.current)`, nothing else (the review's probe: `"2 / 8"` kept, 2 of 2); what it removes is the page overriding the reader's slice. Ruled out if a reader's slice before the dial must not be asked on the wire (then name why). (2) `early-key-check.mjs` run in both presets (the default and `?preset=on-demand`, which waits for the first picture, not the fill, on the first load), the on-demand case checking the number still `2 / 8` once the slider shows; mutated (`showFrame(0)` back: the on-demand case fails; the block after the awaits: both fail). (3) On `claude/app-features-by-route`: "now fixed in the viewer" (Verdict 4, the owner's paragraph) worded as a change waiting for review, PR 862 (m1). `scripts/gate.sh` as far as the container runs it, named; CI's run read on PR 862. *Checked by:* the review rerunning both cases and both mutants.

### WKWEBVIEW-PAINT-STEPS-FIX-2-REVIEW

Blind, §Reviews: B1 and m1 closed, both presets' cases and their mutants rerun, nothing else changed. Ends "ready to merge: branch, commit" (each branch) or fix rows.

### OLD-WEBVIEW-SLIDER (appended by APP-FEATURES-PROBE-2, 2026-12-25)

*Found:* §6 item 13 (n36: the slice slider horizontal and not draggable on WebView 120 to 123; the bar under the system bars below 135) needs such a WebView on an x86_64 emulator; Chromium's public snapshots for it (`AndroidDesktop_x64/`) start at 1333730, inside Chromium 129, and `Android_x64/` holds none (*measured*, the bucket's listing 2026-12-25). *Decides:* whether the floor's cost named in `features-by-route.md` (C8, C9) shows on a real 120 to 123. *Plan, simplest first.* (1) Find an emulator image whose own WebView is 120 to 123: list the Android SDK repository's `system-images` for API 33 to 35 (`google_apis`, `default`, x86_64) and their revisions still downloadable, read each candidate's WebView version from its `webview.apk` without booting (`aapt dump badging`); if none, the row ends saying so with the listing, and the cell stays *theory* until a device. (2) With one: the viewer at the floor in the app shell probe, `adb shell input swipe` along the slider and on the picture, a screenshot and the slider's value before and after, and `env(safe-area-inset-bottom)` read in an edge-to-edge shell; pre-registered, three rounds, against 135 or later as the control. Behaviour only. *Checked by:* the review re-reading the image listing and each screenshot against its protocol line.

### OLD-WEBVIEW-SLIDER-REVIEW

Blind, §Reviews: the listing re-read, each cell against its pre-registered line.

### OLD-WEBVIEW-SLIDER-FIX (appended by OLD-WEBVIEW-SLIDER-REVIEW, 2026-12-25)

*Found:* `docs/queue/OLD-WEBVIEW-SLIDER-REVIEW/findings.md` B1: `google_apis` `x86_64-VanillaIceCream_r01`/`_r02` ship WebView 120.0.6099.193 and `_r03` 122.0.6225.0 (*measured*, the row's `image-webview.sh`), unlisted but served; `probe.md` §Item 13's "no image ships 120 to 123" is refuted. *Decides:* as OLD-WEBVIEW-SLIDER's, whether C8 and C9 show on a real WebView 120 to 123.
*Plan, simplest first.* (1) Correct in place (the model: `docs/adr/disk-access.md` §2): `probe.md` §Item 13's listing, table, verdict, limits (the tags read, m2) and plain words; `features-by-route.md` C8's line; the line doc; the review's rows into `probe/old-webview/`. (2) Brief part (2) of OLD-WEBVIEW-SLIDER on `x86_64-VanillaIceCream_r01` (120): pre-registered in `probe.md` and pushed before the first counted run; the image is not in the SDK's XML, so the job unpacks the zip under `$ANDROID_HOME/system-images/android-VanillaIceCream/google_apis/x86_64` itself (if the emulator refuses it, the row says so with the log and stops at (1)); the control a stock API 36 image's WebView (135 or later, version read first); three rounds interleaved; behaviour only (§Rules of this file, *CI machines*). A preview OS, not a released Android: every result says so. *Checked by:* the review re-reading each screenshot and slider value against its pre-registered line.

### OLD-WEBVIEW-SLIDER-FIX-REVIEW

Blind, §Reviews: the correction in place, the image's WebView in the run's log, each cell against its pre-registered line.

### WKWEBVIEW-HASHES-UNTRUSTED (appended by APP-FEATURES-PROBE-FIX, 2026-12-25)

*Found:* `features-by-route/probe.md` §Results 2 and 3, "By hashes" on iOS: `boot_device` (`lab/devices/features-probe/ios-common.sh`) adds the run's CA to every simulator's keychain, so a session ready on its hashes attempt may have been taken by trust; §Protocol's n12 line left "whether hashes are taken **not known**" and it still is (APP-FEATURES-PROBE-REVIEW m1). *Decides:* whether a page in WKWebView (I-app, I-net) and Safari on iOS 26.5 can dial our server by `serverCertificateHashes` alone, which is how the product dials a pinned host (n12, `client/transport/ts/session.ts`); if not, an app on iOS needs a certificate the system trusts.
*Plan, simplest first.* (1) Pre-register in a dated section of `probe.md`, pushed before the run: one arm, `series-server-listed` with the hashes attempt only (no fallback by trust), on a simulator booted **without** the CA; the page and its rows reach the Mac by a route that needs no trust (the I-app page is the app's own; the rows by the app's native report, as `wait_row` reads); I-net and Safari only if their page can load untrusted, else named not run. Predicted (*theory*, WebKit's source at the pin read and quoted): ready and 32 frames exact if WebKit honours the hash, else `WebTransportError`; a control round with the CA trusted beside it, interleaved. (2) The iOS job once, three rounds. Behaviour only.
*Checked by:* the review reading each row against its pre-registered line and the simulator's keychain empty in that run's log. Ends with the plain-prose explanation for the owner.

### WKWEBVIEW-HASHES-UNTRUSTED-REVIEW

Blind, §Reviews: the keychain shown empty, the quote at its pin, each cell against its pre-registered line.
### IOS-PAGE-THREADS (the coordinating session, 2026-12-24)

*The owner:* find out why, and whether it is possible at all. *Found* (measured, iOS 18.6 and 26.2 simulators, `ios-shell.md`): a page the app serves on its own scheme is never cross-origin isolated, and a shared WebAssembly memory cannot be posted to a worker; a page from an https server is isolated, but cannot open the loopback WebSocket. The cause was "not traced". *State the scope first:* the product today decodes with up to three workers of one thread each, which needs none of this; what is lost is one frame decoded by several threads. *Decides:* whether that is lost for good on iPhones, and which way of serving the page keeps both.
*Plan.* (1) **Why:** trace in WebKit's source, at the pinned release, where isolation is decided for a scheme handler's response and what a shared memory's post checks; quote the lines; look for the official word (WebKit's bugs and commit messages, Apple's documentation and forum answers by its engineers). (2) **Every way to have both, in theory, with what each would need:** the page served by a small http server inside the app on the phone's loopback (is `http://127.0.0.1` a secure context for WebKit, does it isolate with the two headers, does iOS suspend it in the background); the page from our https server with the frames carried by the scheme or by binary messages in place of the socket; `wss://` on loopback with a certificate the app accepts; `Document-Isolation-Policy` or any newer
header in WebKit; a decoder on native threads outside the page; anything the source shows. For each: does Apple's store rule allow it, what else it breaks (storage's origin, the updates). (3) **What it is worth:** from `docs/decode/README.md` §Threads and the hardware view, how much one frame on several threads would save against three workers side by side, on which frames. (4) The one to three ways theory leaves standing go to a run on the iOS 26 and 27 simulators with the probe that exists: append that row and its review, pre-registered.

### IOS-PAGE-THREADS-REVIEW

Blind, §Reviews. Attack first the claim that a way is impossible.

### IOS-PAGE-THREADS-RUN (appended by IOS-PAGE-THREADS, 2026-12-24)

*Decides:* whether the iOS app keeps its own page and gets one frame on several threads (W1), or needs a loopback page (W2) or a loopback `wss://` from our https page (W4), or none: `docs/native/evidence/ios-shell.md` §Why the app's page shares no memory (W1 to W7, the WebKit source at three tags, commit `312800@main`).
*Plan, simplest first.* (1) Pre-register in that page, pushed before the first counted row: for each arm what WebKit before and after `312800@main` predicts and what refutes it; the outcome table (W1 holds on 27 → nothing changes; only W2 → its cost to the owner; none → single-threaded on iOS for good on those runtimes). (2) The existing probe (`lab/devices/ios-shell-probe/`), three arms added at most: **W1** i1 and i1c with the global defined, as written; **W2** the same `/iso/` page from an http listener in the app on `127.0.0.1` at a fixed port (`crossOriginIsolated`, the memory's post, i1c without and with the global, `ws://127.0.0.1` echo); **W4** `wss://127.0.0.1` from the https page, a per-run certificate, the app's trust answer recorded (is the delegate asked at all). (3) The runtimes: the newest iOS 26.x and an iOS 27 runtime a GitHub macOS runner lists (a newer runner image if 27 needs it); read each runtime's WebKit build from its `WebKit.framework` `Info.plist`, not the user agent. 3 rounds, seeded order as the page's §Order. (4) The verdict per runtime with its scope (simulator, behaviour only; a device owed); if W1 holds on 27, say what the client's start-up guard and the decoder build need (a fix row and its review if any code changes, by the simplest form).
*Checked by:* the WebKit build read for each runtime and matched to a tag before W1's verdict; each arm's rows against its prediction. §Rules: CI machines (a new workflow on this row's branch only). Ends with the plain-prose explanation for the owner.

### IOS-PAGE-THREADS-RUN-REVIEW

Blind, §Reviews: the protocol pushed before the first counted row, the WebKit build of each runtime read and not inferred, W2 and W4 read against their predictions.

### IOS-PAGE-THREADS-FIX (appended by IOS-PAGE-THREADS-REVIEW, 2026-12-24)

*From* `docs/queue/IOS-PAGE-THREADS-REVIEW/findings.md` B1. *Decides:* nothing new; corrects one elimination.
*Plan, simplest first.* (1) In `docs/native/evidence/ios-shell.md` §Why the app's page shares no memory, W3's row: the
text carrier (`evaluateJavaScript`/`callAsyncJavaScript` arguments, a script message's reply: a `String`, 7625
`Source/WebKit/Shared/JavaScriptEvaluationResult.h:64-73`, quoted) makes W3 "standing on theory, dominated by W4 while
W4 holds; its copies and base64's 4/3 on the IPC hop not measured". (2) The ways-standing paragraph and the plain-words
paragraph follow; "W4 refuted → W3 with a text carrier is the https page's remaining way" added where the run is named.
(3) m1 of the findings in the same commit if one line ("at 4×", the HTJ2K lab pool). Nothing else changes; no new arm.
*Checked by:* the diff touches only those lines; the line-doc size step on a scratch merge. If IOS-PAGE-THREADS-RUN
has pushed its protocol, name the corrected outcome in this row's Result for that run's review.

### IOS-PAGE-THREADS-FIX-REVIEW (appended by IOS-PAGE-THREADS-REVIEW, 2026-12-24)

Blind, §Reviews: B1 closed against the quoted source, nothing else changed.

### MIGRATION-WHOLE-ACCOUNT (the coordinating session, 2026-12-24)

*The owner:* rebuilding with a message is good, but not as good: after a reconnect everything on the server and on the wire belongs to another connection and is lost; a port change keeps the speed; the place on the server is kept. *Found:* `decision.md` §1 says the only thing migration adds is a half-received frame, and that a port-only change resets the window on our server. **The second is wrong:** since 2026-12-21 a patch keeps the window and RTT for an IPv4 client's port-only change on the dual-stack socket, measured on loopback and on a real `[::]` socket (`docs/transport/evidence/port-only-change.md`, `patches/quinn-proto-0.11.19-port-only-mapped.patch`); only an IPv6 client's still resets. *Decides:* how much weight migration has in the native decision.
*Plan.* Replace that paragraph by one table, theory first, each line priced where a number exists and named "not priced" where none does. **What exists at the moment of the change**, on the server (the queue, frames read ahead, the bytes in the send buffer, the streams half sent, the admission place and its limit an address, the session's sign-in, the window and RTT, the reader's place in a crowded server), on the wire (packets sent and not received, asks sent and not answered), on the client (streams half received, tickets, what it is owed). For each: kept, lost or restarted by (a) a port-only change, (b) a move to another network, (c) a reconnect, (d) a connection opened early, (e) one held ready; what rebuilding it costs in round trips, bytes and lines of code; and which failures only
appear when rebuilding (a server that refuses the new session because it is full, a sign-in that expired, a file that changed). Say how often a port-only change comes (`network-change.md`, `connection-migration.md`), that every QUIC client, the browser's WebTransport included, already survives it, and what of the gain is therefore not native's. Then restate §1's conclusion, the table's row 1 and the plain words in balance: migration keeps everything and needs nothing rebuilt; its price is one datagram until the path is validated and a window that restarts on a new network. Correct in place, dated. Remove from the page any verdict written as the owner's: it holds recommendations, the owner decides.
Also correct `docs/native/evidence/migrating-client.md` and `candidate-discovery.md` where they still say the port-only change resets it: name them in the Result for the release, do not push to it.

### MIGRATION-WHOLE-ACCOUNT-REVIEW

Blind, §Reviews. Attack first each "lost" and each "kept": show the line of code or the RFC sentence.

### MIGRATION-WHOLE-ACCOUNT-FIX (appended by MIGRATION-WHOLE-ACCOUNT-REVIEW, 2026-12-24)

*Found* (`docs/queue/MIGRATION-WHOLE-ACCOUNT-REVIEW/findings.md`, each with its line): B1 a fill's read-ahead is `posix_fadvise` and tiles read through the page cache, so what a session read ahead survives a reconnect in the host's cache; only its buffers are lost. B2 no changed series is refused today: any `?digest=` is refused, no client sends one, and a re-dial opens whatever file is at the name; a move keeps serving the file it opened. B3 the table and the plain words price a move's and a port-only change's wait at about one `R`, *NM* §4 at `[2R, 3R] + X(f)` for any frame over one datagram. m1 tickets (resumption; no address token in this build, so every crowded reconnect pays the Retry), m2 the 30 s as the minimum of both peers', m3 "every QUIC client" labelled, m4 `native-migration.md`'s bracketed correction.
*Plan, simplest first.* (1) B1: the read-ahead row says the bytes stay in the host's page cache (*theory*), the session's buffers and reads in flight lost. (2) B2: read what the page does with `cfg.digests` (`downloader.js:851` and the worker); the series row, the balance and the plain words say what the code does: a move serves the file it opened, a reconnect the file now at the name, unrefused, noticed by the page only if (1) shows so. (3) B3: the wait row, the balance and the plain words take *NM* §4's `[2R, 3R] + X(f)`, or say why it does not apply; the reconnect's side checked the same way. (4) m1–m4 in their cells. Correct in place, dated; nothing else on the page changed.
*Checked by:* each changed cell's line of code or RFC sentence quoted; the plain words and row 1 agree with the table.

### MIGRATION-WHOLE-ACCOUNT-FIX-REVIEW

Blind, §Reviews: B1–B3 and m1–m4 closed or answered, each with its line read again, nothing else changed.

### SAFARI-MIGRATION-OFFICIAL (the coordinating session, 2026-12-24)

*The owner:* an official word is much better than having read the code. *Found so far* (12-24): Apple says apps must opt in to migration ("To opt in, set the multipathServiceType property to .handover", WWDC22 session 10078); WebKit's announcement of Safari 26.4 (https://webkit.org/blog/17862/webkit-features-for-safari-26-4/) lists WebTransport and says nothing of migration; a search of WebKit's public bugs for the words returned none; no sentence was found, for or against. *Decides:* whether our claim can be quoted or stays a reading. *Plan.*
(1) Search, each place named with what it returned: Apple's documentation of Network.framework, `URLSession`, WebKit's networking and Safari's release notes since 26.4, betas of 27 included; WWDC sessions' transcripts since 2020 on QUIC, HTTP/3 and WebTransport; the Apple Developer Forums, answers by Apple's engineers; WebKit's bugs, commit messages and `standards-positions`; the IETF's QUIC and WebTransport lists and minutes, and the W3C group's, for what Apple's or Google's people said; interoperability results. The same for Chromium's WebTransport (its bug tracker, design documents, blink-dev), since one official word there is as useful. (2) Quote what is found, dated, for HTTP/3 and WebTransport apart. (3) If nothing: say so plainly, keep "read from WebKit's source, seen on macOS", and
**write the question, ready to post**, for WebKit's bug tracker or Apple's forum: short, neutral, naming no product or person. The owner posts it, or not: this row posts nothing anywhere.

### SAFARI-MIGRATION-OFFICIAL-REVIEW

Blind, §Reviews. Refetch every quote.

### SAFARI-MIGRATION-OFFICIAL-FIX (appended by SAFARI-MIGRATION-OFFICIAL-REVIEW, 2026-12-24)

*Found:* `docs/queue/SAFARI-MIGRATION-OFFICIAL-REVIEW/findings.md`. Every quote of §6 refetched verbatim; B1: Apple forum threads 794613, 795547, 795553 (WKWebView against `NSURLSession` with multipath; one bare "No." of unknown author) are outside the QUIC tag §6 searched and unread (a verification page), while design.md and the plain prose say "none". *Decides:* how wide the "no vendor word" verdict may be worded.
*Plan, simplest first.* (1) Try the three threads once by the fetch tool; whatever answers, quote it verbatim with its author's badge (Apple engineer, DTS, or a developer); never get past a verification page another way. (2) Unread: add them to §6's table as "found by search, not read: a verification page", with what the search showed, and scope §6's answer, design.md's clause and the plain prose to what was read ("none found in what could be read"). (3) The owner's line: the threads open in a person's browser; whether the "No." is Apple's decides if a WebKit-engine sentence exists. (4) m1: restore the T8 study links within the line doc's size by cutting elsewhere; m3: bug 247943 as a row of §6's table (WebSocket, T6); m4: name the WWDC years read and found empty. m2 needs nothing (no CI on this branch; the docs steps run by hand on a scratch merge).
*Checked by:* every new quote refetched; the scratch merge onto `claude/release-v0` passes comment budget, line-doc size and links with the base's 3 unresolved only. Ends with the plain-prose explanation for the owner.

### SAFARI-MIGRATION-OFFICIAL-FIX-REVIEW (appended by SAFARI-MIGRATION-OFFICIAL-REVIEW, 2026-12-24)

Blind, §Reviews: B1 closed (each new quote refetched, the scope of every "none" matches what was read), m1, m3, m4 closed, nothing else changed. Ends "ready to merge: branch, commit" or fix rows.

### PACE-IN-FOURS (appended by MESSAGES-LIST-OR-RANGES, 2026-12-24)

*Found:* `docs/design/protocol-metrics.md` §7.4 on `claude/messages-by-metrics`: on r150, unheld, A's frames land in fours (58 steps of 1.5–3.4 s, each followed by three of a median 314 ms; measured, `lab/want-message/rows/`), while the server writes asks one at a time at strictly falling ranks and quinn sends the highest-ranked stream with data first (read): by rank they would land one by one. Held (A+) and on r40 they do. A reader waits about three frames' time more at every fourth step. *Decides:* whether the cause is ours (the server's writes, the page's runs and asks) and what the fix is, or the rig's (the relay's queue, the browser), and so whether the list, unheld, inherits it.
*Plan, simplest first.* (1) Add to `lab/want-message/run.mjs`, lab code only, each frame's landing time in the page and the server's `session path` line (lost packets, congestion events) and each frame's first and last write in the server's log, if a lab lever already logs it (read first; no product change). (2) Pre-register in the evidence page before the first counted row: the three candidates of §7.4 (losses at the relay's 170-packet queue; the browser's per-stream flow control; an ask ending a run whose frames sit in quinn at fill rank), what each predicts in those three observables, and what refutes each. (3) Run A unheld and A+ on r150 RETURN, 4 rounds interleaved by `lab/order.mjs`, the trial's rig as written; A on r40 as the control. (4) The verdict with its scope; if the cause is the product's, append its fix row and review (the simplest form that gives one-by-one landing, and what it removes); if the rig's, say what of the trial's r150 numbers stands.
*Checked by:* the fours reproduced in the new rows before any cause is named; each candidate's prediction checked against them. Ends with the plain-prose explanation for the owner.

### PACE-IN-FOURS-REVIEW

Blind, §Reviews: the protocol pushed before the first counted row, the fours reproduced, each candidate's refutation read against the rows.

### PACE-IN-FOURS-CONTROLLER (appended by PACE-IN-FOURS, 2026-12-25)

*Found:* `docs/transport/evidence/want-on-the-wire.md` §Why today's messages land in fours on `claude/pace-in-fours` (PR 850),
measured: on r150, A's asks for frames 15–18 are written within 0.31 s and the reader's frame lands with the three after it,
3.2–3.4 s after its ask (A+: alone, 1.2–1.6 s), while the relay drops about three in five of the server's datagrams (A+ about
half as many); on r40, with no drop, four asks in quinn at once land in order. The fill is ruled out; the pre-registered bound
on the fours was missed (651 against 600 ms), so no cause is named, and losses (L) and the browser's per-stream flow control (F)
are not separated. *Decides:* whether `bbr`'s drops make the fours (then the server's controller is the cause, and
`--congestion bbr-bound`, already built, is the simplest form that removes them with no new code) or the browser does (fours without drops).
*Plan, simplest first.* (1) Add to `lab/want-message/run.mjs`, lab code only, an arm serving A from a server started with
`--congestion bbr-bound`. (2) Pre-register in the evidence page before the first counted row: the fours reproduced on A under
`bbr` by §Why's terms (at least 3 visits of 4 with a four on RETURN, the 600 ms bound reported, not gating); L predicts
`bbr-bound`'s drops under a tenth of `bbr`'s and no four, the reader's frame landing first; F predicts fours under `bbr-bound`
with its drops that low; what refutes each. (3) A, A on `bbr-bound` and A+ on r150 RETURN and SCROLL, 4 rounds interleaved by
`lab/order.mjs`, the trial's rig as written. (4) The verdict with its scope. If L: what it adds to the owner's open `bbr` against
`bbr-bound` question (`docs/transport/design.md` §Open), the line it moves, and no further row (the default is the owner's); if F:
append a row reading Chromium's per-stream receive window and its fix row.
*Checked by:* drops and the reader's frame's landing per arm read from the rows; the protocol's commit before the first counted
row. Ends with the plain-prose explanation for the owner.

### PACE-IN-FOURS-CONTROLLER-REVIEW

Blind, §Reviews: the protocol pushed before the first counted row, the fours reproduced on `bbr`, each prediction read against the rows.

### ASK-AHEAD-TEST-TIMING (appended by EXACT-OWN-FILE-DIAL-FIX, 2026-12-24)

*Found* (measured, one 4-vCPU cloud container): `transport::server::tests::an_ask_finishes_ahead_of_the_fill_queued_before_it`
failed in two of three full gate runs on `claude/exact-own-file-dial` and once in two full `cargo test -p series-server` runs on a
clean `5ada02cb4`, at its boundary ("frame 63 first finished 32th of 65", where it must be under the 32nd), and passed alone
every time; the log is `docs/queue/EXACT-OWN-FILE-DIAL-FIX/gate.log`'s first runs (overwritten; the line is quoted here).
*Plan, simplest first.* (1) Read whether the claim (an ask is not queued behind the fill) failed or only its threshold did:
run the test 30 times under the full suite, record `at` and `order.len()`; (2) if the ask lands in the first half by a wide
margin except near the boundary, the threshold or the fixture's frame count is the test's, and the fix states the claim at a
bound the stream shape gives (`docs/adr/stream-shape.md` §Asks first), mutated; (3) if the ask lands late in a real share of
runs, it is a product defect: traced before any fix. *Checked by:* 30 full-suite runs green after the fix, the mutation red.
Ends with the plain-prose explanation for the owner.

### ASK-AHEAD-TEST-TIMING-REVIEW

Blind, §Reviews.

### GATE-ON-RELEASE-PRS (the coordinating session, 2026-12-25)

*Found:* on `claude/release-v0`, `.github/workflows/gate.yml` runs on `pull_request` into `claude/av1-unified-mainbase`, `claude/core`, `claude/unified`, `claude/eval-release`, `main`, and on `push` to `claude/release-*`. A PR into `claude/release-v0` gets no gate, so sessions push a copy of their branch named `claude/release-…`: 88 of them exist. The copy is checked alone, not merged with the release's tip. *Decides:* the one policy for every session: open the draft PR, and the gate runs.
*Plan, simplest first.* (1) `claude/release-v0` added to the `pull_request` branches; the older branches nobody opens PRs into removed from both lists, each with its last PR's date. The push rule narrowed to `claude/release-v0` and `main`, unless something named still needs the wider one (read `image.yml`, `gate-parts.sh`, the README, PRs 784 and 793; agree with 793's `gate-passed`). A stacked draft PR (into another work branch) gets no gate: say what it should do, simplest first. (2) `README.md` §5's paragraph corrected; one sentence in the workers' procedure (`docs/queue-2026-11-24.md`, on the ledger): no copy of a branch is pushed to start the gate. (3) Shown: the draft PR itself runs the gate once its base has the change, or the evidence that GitHub reads the workflow from the merge commit, so this very PR shows it. A second push to the PR cancels the first run and the parts still come from the PR's whole diff. (4) The 88 copies listed in the status folder, each with: its tip is contained in the release or in a living branch, or not; **nothing is deleted**.
*Checked by:* the run's link on this PR; the docs steps. Ends with the plain-prose explanation for the owner.

### GATE-ON-RELEASE-PRS-REVIEW

Blind, §Reviews: a red change cannot reach the release unseen by any path left; the list of copies sampled.

### LEFTOVERS-CENSUS (the coordinating session, 2026-12-25)

*The owner:* "Do we even use that?", about several threads on one frame: is it something of the lab that was built, forgotten, and is now maintained and carried to the app routes? *Found:* the product opens its AV1 decoder with `d.threads ?? 1` and nothing sets `threads`; `simd-mt` lives in `client/decode/wasm/dav1d/build.sh` and `exact.mjs`; `pixels: "shared"` in `frame-buffer.js`, `consumer.js`, `decoder.js` is the lab's; `htj2k.js:37`'s comment speaks of a threaded build that was not adopted (`docs/decode/README.md` §Code-blocks on threads). *Decides:* what leaves the product tree, and what the app routes need not carry. Read first SURFACE-CENSUS's result and `docs/app/decision.md` §7 with SIMPLIFY-NOW's brief on `claude/native-transport-decision`: what they list is cited, not listed again.
*Plan, simplest first.* (1) The threaded decode and the shared pixels: every file, line, test, build variant, header (are the cross-origin isolation headers needed by anything the product runs?), document; who sets it; what measured gain it had (17–30 % off one large frame with two threads, desktop Chromium; at most 3 % on a fill: `docs/decode/README.md`), and the case for keeping it stated as strongly as it can be. (2) The same question asked of the whole of `client/`, `server/src`, `common/`, `deploy/` and `ingest/`: every option, flag, branch or build variant that no product page, no default and no documented operator's setting reaches. For each: where, lines, who uses it (a lab script by name, or nobody), the last run that used it, what it costs (tests, build minutes, bytes shipped, a port to native), and remove / move to `lab/` / keep, with the reason. A lever a pending queue row needs is kept, the row named. (3) Which of them a row on the queue is now carrying into the app routes. (4) Append the fix row for the removals, **held** for the owner's yes, in step with SIMPLIFY-NOW (one row if they touch the same files). Nothing is removed here.
*Checked by:* each "nobody" shown by the search that found nothing, over the tree and the open branches' lab scripts. Ends with a table and the plain-prose explanation for the owner.

### LEFTOVERS-CENSUS-REVIEW

Blind, §Reviews. Attack each "nobody uses it" and each "keep".

### LEFTOVERS-CENSUS-FIX (appended by LEFTOVERS-CENSUS-REVIEW, 12-25: B1, B2, M1; m1-m3)

*Plan.* Decided: `docs/queue/LEFTOVERS-CENSUS-REVIEW/findings.md` holds each finding, its search and the fix it asks;
documents only, on `claude/leftovers-census` (pulled first), and SIMPLIFY-NOW's steps 4–5 in this file; nothing removed,
nothing run. In order: B1 (a §1 row for `av1_threads` in `client/native/src/decode.rs:44` and `ingest/coded-frames/decode.cpp`,
what is measured of it (nothing native: say so), its verdict; §1's "nobody in the product", §3 and the plain words corrected
in place, the correction dated), B2 (`--advise-tile-names` **keep** while PR 648's run is owed, the row named; step 4 drops it),
M1 (step 5's `flip-glue.js` given a form that works, simplest first: two glue files over one body, or the mode in `d.dir`;
§1's table likewise), then m1–m3 as written (step 4's file list from m1). The line doc `docs/lines/native.md` follows.
*Checked by:* each new claim's search rerun and quoted; `scripts/check_links.py` clean; nothing else changes. A session that
wrote neither the census (YbS8hxh8) nor its review (EjgYCXqV).

### LEFTOVERS-CENSUS-FIX-REVIEW

Blind, §Reviews: B1, B2, M1 and m1–m3 closed as the findings ask, the searches rerun, nothing else changed; not merged.

### APP-ROUTES-WITHOUT-LINK (the coordinating session, 2026-12-25)

*The owner:* routes that need no link inside the app get priority; the link is a valid way, but communication inside the app could and should be avoided (complexity, efficiency, resources). Do our own studies say so too? *Found:* the direction (network part native, our page kept) always needs a link between the page and the native part; on one S23 the message port took 3.52 ms a paced frame and 59 ms a 34 MB fill, the scheme 10.98 and 299.5 ms, beside a network of 53–65 ms and 6.9–8.4 s (measured, `local-link-cost.md` §6); `resources-by-route.md` puts most of the page's extra cost in the web engine. *Decides:* which routes are compared first, and what giving up the link gives up. Theory first, nothing built.
*Plan, simplest first.* (1) Every way with **no** link, on one frame (how it works, what it needs, for, against, not known), Android and iOS apart: (a) the page's own HTTP/3 (`fetch`) or WebTransport in the web view; (b) no web view: native decoders and paint under Compose or SwiftUI, one Rust core with thin screens, Flutter, React Native with native modules (say exactly which data crosses its JS bridge, and that frames need not). For (b), what crosses between languages inside one process (a pointer, a copy, a call) and why that is or is not "a link". (2) Beside them the page kept with its link: message port, scheme, loopback, shared memory. (3) The link's whole account, each cell labelled: copies, processor, memory at the peak, battery, code lines, failure cases (the page reloads, background, the renderer killed), tests, what every new message costs to add. Then the same account for what replaces it: screens written again, features (`features-by-route.md`), decoders without the page's SIMD, who maintains it. (4) What each route keeps of the connection's needs: migration, reconnect, a way back to WebTransport. (5) What our earlier pages say on the owner's idea, for and against, quoted with their labels; where they lean the other way, say so and why. (6) The order in which to try them, phones first, with the smallest trial that could refute the first; a row for it appended only if theory leaves the choice open.
*Checked by:* each number read again at its source; no route ruled out by a shell or probe of ours alone. Ends with the plain-prose explanation for the owner.

### APP-ROUTES-WITHOUT-LINK-REVIEW

Blind, §Reviews. Attack the preferred order from both sides: the strongest case for the page with its link, and for no web view.

### APP-ROUTES-WITHOUT-LINK-FIX (APP-ROUTES-WITHOUT-LINK-REVIEW, 2026-12-25)

*Found:* `docs/queue/APP-ROUTES-WITHOUT-LINK-REVIEW/findings.md` (on `claude/work-ledger`), against `61f8a94e4`. *Decides:* whether the page's order stands once its headline stays inside its sources.
*Plan, simplest first.* Corrections in place on `docs/app/evidence/routes-without-a-link.md` (`docs/adr/disk-access.md` §2's model), nothing built or run:
* **B1**: the link small *in time* (one S23, *LL* §6); its share of memory and processor not separated from the engine's (*RR*'s "not known by part": up to ~74 MiB at peak, ≤ 64.7 + ≤ 9.6, *derived*; an unknown part of the ~238 ticks); the engine's floor at rest (≥ ~79, the provider's 23.8) the part known to stay with every page-kept route. Answer 1 and 2, §3's processor cell, §5 and the plain words follow; each number says which link it is (the emulator's relay over OkHttp, the S23's port or scheme).
* **B2**: cite `docs/transport/evidence/frames-over-http3.md` §Verdict with its scope (the fill 10 of 10 each way; frame by frame at every drop and half the returns; the product's server; *WA* §5.5's 20 of 20 a stand-in); name the door the sitting's cell must use; append the row that re-specifies that cell on it, or say why the cell as listed decides.
* **B3**: §6 weighs *D* §1 (Android's whole gain under about 0.8 s and the choice of network; migration "a tie with a native re-dial at best"): what K-e's move must beat, what follows if it holds and if it is refuted, and why K-e is the first trial against K-f and against the page with its link, or reorders.
* **B4**: iOS's order given as *D*'s (the page kept tried first on an iPhone, no web view if refuted), or the reversal of *D* said in place with its reason, and "reverses nothing" corrected.
* **m1 to m3** as the findings word them; nothing else.
*Checked by:* each changed number equal to its source's; the diff touches only those lines, the README's and line doc's matching lines, and any appended row. Ends with the plain-prose explanation for the owner.

### APP-ROUTES-WITHOUT-LINK-FIX-REVIEW

Blind, §Reviews: B1 to B4 and m1 to m3 closed as the findings ask, every changed number read at its source, nothing else changed; any appended row's plan read. Not merged.

### WEBVIEW-FETCH-FILL-CELL (appended by APP-ROUTES-WITHOUT-LINK-FIX, 2026-12-25)

*Found:* `docs/queue/APP-ROUTES-WITHOUT-LINK-REVIEW/findings.md` B2: §The phone: one sitting lists "HTTP/3 fetch across a switch" on stock nginx, "expected to read `died` at every switch"; the page's HTTP/3 `fetch` in a WebView has moved only on a quinn stand-in (`ways-into-an-app.md` §5.5), and on the product's lab HTTP/3 path only in Chromium (`frames-over-http3.md` §Verdict). *Decides:* the cell that keeps or refutes K-e against K-f on the S23 (`routes-without-a-link.md` §6 on `claude/app-routes-without-link`, its holds and refuted as written there).
*Plan, simplest first.* (1) `frames-over-http3.md` §The phone cell (on `claude/fetch-fill-phone-tools`) unchanged, arms, Williams square, switches, rounds and `handover.py trial`'s reading, but the page opened in the app shell's WebView (`app-shell-options.md` §9.4's shell, `claude/app-shell-probe` `349dd3fed`) in Chrome's place, on `series-server --features lab-get`. (2) First, how that WebView reaches port 4443 over QUIC without Chrome's command-line flag (the door's `Alt-Svc`, or WebView's developer flags), quoted from its source; if no way holds on a stock phone, end `done` saying so and what it would take, nothing built. (3) Pre-register the cell as a section of that page (decision, outcomes, predictions) and push it before the dry run. (4) One dry run on an Android emulator runner (the file's §CI machines), the tools' check, not a result. (5) The sitting's line names this cell, ready when its review passes.
*Checked by:* the dry run's rows read by `handover.py trial`; nothing on a phone or the lab host. Ends with the plain-prose explanation for the owner.

### WEBVIEW-FETCH-FILL-CELL-REVIEW

Blind, §Reviews: the cell is §The phone cell with the WebView in Chrome's place and nothing else changed; the QUIC reach sourced; the dry run's rows read again. Not merged.

### REDIAL-ON-NETWORK-RETURN (appended by WEBVIEW-FETCH-FILL-CELL, 2026-12-25)

*Found:* `docs/transport/evidence/frames-over-http3.md` §The phone cell in the app's web view, its fifth dry run (on
`claude/webview-fetch-fill-cell` `0b8ddfa6e`, rows `frames-over-http3/2026-12-25-webview-dry-5/`): in 24 of 24 WebTransport
tries on the emulator the session closed 0.15–0.22 s after the drop, the re-dial at once failed with no network up, the
page saw cellular 0.26–0.35 s after the drop, and the next dial came 1.000–1.002 s after the failure: every arm, `built`
as shipped included, added about 1.1 s at the drop. `client/transport/downloader.js` `resume()` on `claude/release-v0`
`2b7610d05` sleeps `redialMs` less the dial's age after a failed dial, and `networkChanged()` does not end that sleep.
On a phone it handicaps (a) at its best against the fill in the web view cell, and a reader waits up to `redialMs` past
the network's return (*derived*). *Decides:* whether the re-dial wakes at a network's arrival.
*Plan, simplest first.* (1) The sleep after a failed dial also ends at a `change` or `online` that reaches a network
(`networkChanged()`'s `moved`, whatever `cfg.networkChange`): the bare sleep becomes one wait that the event resolves;
tries counted as now; no flag. Removes the gap between the network's arrival and the next dial. (2) Only if (1) breaks
`redial-after-a-drop.md` §4's rule (tries start `redialMs` apart, for a dial the browser held): the wake only after a
dial that failed sooner than the rule's held dial. Ruled out: a second dial while one is in flight (the browser's
handshake throttle, REDIAL-CROSSING-DIAL's (2)).
*Checked by:* a test with the fake transport and a stand-in `navigator.connection`: a dial refused, a `change` to
`cellular` 100 ms later, the next dial within 50 ms of it, not at `redialMs` (fails without the fix, mutated); a `change`
to `none` wakes nothing; then the web view cell's dry run (`.github/workflows/android-emulator-webview-fetch-fill.yml`)
on a branch holding both, the WebTransport arms' wait added at the drop read by `handover.py trial` (behaviour, the
emulator's). Ends with the plain-prose explanation for the owner.

### REDIAL-ON-NETWORK-RETURN-REVIEW

Blind, §Reviews: the wake as the plan's (1) or, if (2), why; the test seen to fail without it; the rerun's rows read
again; nothing else changed. Not merged.

### ZERO-RTT-SERVER-COST (the coordinating session, 2026-12-25)

*The owner:* whether we take 0-RTT "will depend on those 3 server changes". *Found:* `docs/app/decision.md` §3 on `claude/native-transport-decision`: early data allowed in tickets, `into_0rtt()` on the native ALPN, quinn's `bloom` feature for address tokens; the client keeps one configuration and stores its ticket and tokens. It saves at most one round trip at an open (33–111 ms on the rows' paths, derived). *Decides:* take it with the first native version, later, or never.
*Plan, simplest first.* (1) Build each change as its own commit, the smallest form, on the native ALPN only: WebTransport and the WebSocket unchanged. For each: lines, new dependencies and their audit, memory a client, what fails if it is wrong, and what it gives **alone** (the tokens may give the round trip without any early data: show which change earns what). (2) Replay: which messages may arrive in early data; anything but a read of a frame refused there, with a test; what a replayed ask costs the server, bounded by a number. (3) Counted, not timed as a phone: round trips to the first frame byte for a new address, an address used before, and a crowded server, with each change on and off, `lab/`'s native client over a relay with a set delay, interleaved; tests mutated. (4) The verdict on one page: gain, size, risk, and what must be done now only if it would be costly to add later.
*Checked by:* the gate; the counts repeated in every round. Ends with the plain-prose explanation for the owner. Not merged: the owner decides.

### ZERO-RTT-SERVER-COST-REVIEW

Blind, §Reviews. Attack replay first, then "tokens alone give it".

### LIST-UNHELD-TRIAL (the coordinating session, 2026-12-25)

*Found:* `docs/design/protocol-metrics.md` §6 and §7.5 on `claude/messages-by-metrics`: one message, the ordered list of frames still wanted, each new one replacing the last, can run without holding the server back, since the server sees a frame's stream acknowledged (`SendStream::stopped()`). *The owner's rule, to be built as said:* a new list drops only frames the server has not started; a started frame finishes, and nothing interrupts it. *Decides:* whether the list replaces today's messages.
*Plan, simplest first.* (1) Define "started" exactly as the first byte written into the stream (a disk read ahead is not a start; reads dropped unsent are counted). Write how much started-but-unsent data the server may hold, today's 10 MB against a small bound, and what each does to a jump's wait. (2) Pre-register §6's protocol with §7.5's additions in `docs/design/evidence/` before the first counted row: arms, links, cells (RETURN, SCROLL, a jump, groups of 8, small frames), the numbers that refute each side. The list is §7's recommended form (the *nearby* window as exact indexes, then two ranges), its size on the wire reported. PACE-IN-FOURS is read first if done: a cause of ours is fixed in every arm alike; if not done, both arms record its observables. (3) Build it in `lab/want-message/`, not in the product. (4) Run interleaved, 4 rounds; bytes sent for each byte needed, longest step, first picture, messages, bytes read from disk and never sent. (5) The verdict with its fixtures and limits.
*Checked by:* a frame named again while open is sent once, a frame dropped before its start is never sent, a started one always arrives whole: each a test, mutated. Ends with the plain-prose explanation for the owner.

### LIST-UNHELD-TRIAL-REVIEW

Blind, §Reviews: the protocol pushed before the rows; the arms equal but for the message; each refutation read against the rows.

### LIST-UNHELD-TRIAL-FIX (appended by LIST-UNHELD-TRIAL-REVIEW, 2026-12-25)

*Plan, simplest first* (`docs/queue/LIST-UNHELD-TRIAL-REVIEW/findings.md`). On `claude/list-unheld-trial`, PR 856. The verdict stands; this corrects what it is charged to.
(1) **B1, the cause shown:** a test in the page's transport tests: a frame wanted, then dropped by a newer want after its first byte, lands whole; today `deliver`
(`client/transport/ts/frame-session.ts`) throws it away. The test states what happens; no page change unless (3) needs one. Match the rows' frames written twice
(r40 and r150 BURST, I) to it from the server's asks and the skips, or say what else they are. (2) **The page corrected in place** (`list-without-a-hold.md` §3, §4,
the owner's paragraph; `docs/adr/disk-access.md` §2 is the model): BURST's x, and r40 BURST's sum if (1) holds, charged to the I arm's page, not to the list; the
count of refuted cells restated; the verdict's grounds named (RETURN's messages, r150's jump). (3) No rerun unless the corrected page cannot state the verdict
without one. (4) **m1:** a test that a frame whose stream the page stops leaves `OpenFrames` (`link.rs`, the stopped branch), mutated.
*Checked by:* each new test fails on its mutant; nothing else changes.

### LIST-UNHELD-TRIAL-FIX-REVIEW

Blind, §Reviews: the test shows the drop or the page says what it found instead; the page's corrections true to the rows; m1's mutant caught; nothing outside
the findings changed. Ends "ready to merge: branch, commit" or fix rows.

### CODE-THE-PRODUCT-RUNS (the coordinating session, 2026-12-25)

*The owner:* unused mechanisms keep turning up after several simplification studies; are those studies doing their job, and how entangled is the code? *Found:* the threads and the three unused server levers were listed in `docs/paths-inventory.md` (C4, C9, S6) on 2026-12-21, the levers with the verdict "remove"; none was removed, since each waited for a yes that was not asked for plainly. Every study so far searched the text; none ran the product and looked at what executes. *Decides:* what share of what we ship the product really runs, and what stops a finding from waiting again.
*Plan, simplest first.* (1) **Run it.** The product's own paths, as a reader and an operator use them (the viewer's page check and a reader's visit: open, steps, a jump, play, lossless, a lost connection, the WebSocket, a return from another tab, each codec the product serves, a refused series; the server as the deploy starts it), under V8's coverage in Chromium and `-C instrument-coverage` for the server, on committed fixtures; lab flags off, tests excluded. Pre-register the visits. (2) For each file of `client/` (its native part apart), `server/src`, `common/` and `deploy/`: lines, lines run, and every function or branch never run, put in one of: error handling (say what triggers it), another browser or system (named), a lab arm, a second way of doing something the product does, dead. Give the totals and the share of each, plainly: is most of the code one way of doing each thing, or not? (3) **The findings never done:** every earlier page and report that named something to remove or move to `lab/` (`paths-inventory`, `surface-census`, the COMPLEXITY, SIMPLIFY, CLEAN and UNUSED rows, PR 794, decision.md §7, `lab-only-in-the-product.md`): item, date, verdict, now removed / waiting for whom / refused by the owner, with the days waited. (4) The smallest standing guard: a gate step that fails when an option, flag or message is reachable and neither the product, the deploy's documented settings nor a named live row sets it; shown to catch the threads and the three levers; built only if it is under about 60 lines, else described. (5) The fix rows, small and few, merged into SIMPLIFY-NOW where the files are the same, **held** for the owner's yes.
*Checked by:* a function known to run and one known not to, each shown right by the tool; ten "dead" verdicts attacked by hand. Ends with one table and the plain-prose explanation for the owner.

### CODE-THE-PRODUCT-RUNS-REVIEW

Blind, §Reviews. Attack each "never run" (a path the visits missed) and each "error handling" (a second way under a polite name). Also (LEFTOVERS-CENSUS-FIX-REVIEW m4, 12-25): `scripts/settings-owners.txt:8` names SIMPLIFY-NOW as `--advise-tile-names`'s owner, which LEFTOVERS-CENSUS-FIX moved out of SIMPLIFY-NOW (kept for PR 648's owed run): name that run's owner or a fix row.

### CODE-THE-PRODUCT-RUNS-FIX (appended by CODE-THE-PRODUCT-RUNS-REVIEW, 2026-12-25)

*Plan, simplest first* (`docs/queue/CODE-THE-PRODUCT-RUNS-REVIEW/findings.md`, its `repro/`). On `claude/code-the-product-runs`, PR 858.
(1) **B1:** in `lab/coverage/report.mjs`, a line inside a function no take ran is not run (one condition, as `repro/report-fixed.mjs`);
`browser-coverage.test.mjs` gains the repro's case (an async function defines an uncalled function after an `await`, a take during the
await) and fails with the condition removed. Ruled out only if the fix belongs in the preload: then there, the same test. (2) The two
visits rerun under the fixed tool, the rows replaced, `docs/what-the-product-runs.md`'s numbers corrected in place and dated
(`docs/adr/disk-access.md` §2's form), the pre-registered part untouched. (3) **B2:** `scripts/settings-owners.txt` out of
`product_files`; shown red with an owner that is not a live row, green as committed; the mutant (the exclusion removed) passes the
dead owner. (4) **M1:** `named_reader`, `admit` and the reports path counted as "the product's path, not visited" with the cold read;
the visit's scope named as `compose.host.yml`'s. (5) **M2, M3:** the guard sees `std::env::var("…")` names in the default build's
`server/src`, an option read as `cfg.x` without `??` where the page names it, and does not count `x: undefined` as setting it; each of
`WTPACS_READ_PATH`, `networkChange`, `readMin` given an owners line (LAB-FLAGS-OWNED for the server's, UNCALLED-CODE for the client's)
and named on the page; if the guard passes about 60 lines, the uncaught forms are listed on the page instead. (6) m1 (a take keyed by
the script's length), m3 (`scripts/` measurement drivers out of `product_files`, each flag they alone set given an owner) if each is a
line or two; m2 said on the page. M4 is the coordinator's (queue PR 648's run; then the owners line names it).
*Checked by:* each changed test mutated; the guard red and green as above; the gate's runnable steps, CI's run named or "CI did not run".

### CODE-THE-PRODUCT-RUNS-FIX-REVIEW

Blind, §Reviews: B1's repro reports `return i * 2` unrun; `cache.js` and `viewer.js` no longer 100 % with functions never run; the
guard red on a dead owner; nothing outside the findings changed. Ends "ready to merge: branch, commit" or fix rows.

### LAB-FLAGS-OWNED (appended by CODE-THE-PRODUCT-RUNS, 2026-12-25; held for the owner's yes)

*Found* (`docs/what-the-product-runs.md` on `claude/code-the-product-runs`): eight `series-server` flags that no product or deploy file sets reach code in the default build: `--congestion` (`cubic`, `cubic-restart`: `restart.rs`, 100 lines; `bbr-bound`: `loss_bound.rs`, 109), `--initial-rtt-ms`, `--initial-window-bytes`, `--keep-alive-interval-ms`, `--segmentation-offload`, `--send-window-bytes`, `--send-window-follows-cwnd`, `--raw-quic` (`common/fod`, `frame-envelope`, `wire.rs`, `serve_raw`, `Link::Raw`). `scripts/settings-owners.txt` names this row as their owner, so the gate turns red when this row ends with any still unowned.
*Plan, simplest first.* For each flag, one of: (a) removed with its code and tests; (b) moved behind `lab-levers`; (c) set by the deploy (a default the owner adopts, as `bbr-bound` may be); (d) its owners line names the live row that runs it. The owner chooses per flag; absent a choice, (b). Each step its own commit; each changed test mutated; `scripts/unset_settings.sh` green with this row's lines gone from the owners file.

### LAB-FLAGS-OWNED-REVIEW

Blind, §Reviews: no flag the deploy or a live row passes removed; the guard red on a flag put back.

### UNCALLED-CODE (appended by CODE-THE-PRODUCT-RUNS, 2026-12-25; held for the owner's yes)

*Found* (the same page): `valueAt` in `client/view/controller.js:514`, `view.js:151`, `view-worker.js:133`, called by nothing; `TransportTuning::default` and `AdmissionLimits::default`, used by tests alone; `client/paint/painter.js` and `painter-worker.js`, a second painter no product page loads (`paint/check.html`, `lab/paint-reuse` use it). `client/telemetry/` loads only in `lab/harness/shell.js`: not here, TELEMETRY-INTO-PRODUCT decides it.
*Plan, simplest first.* (1) `valueAt` gone at all three. (2) The two `Default` impls under `#[cfg(test)]` or replaced by the tests' own fixtures. (3) The second painter moved to `lab/` with its two users, or kept on the owner's word with the reason in `client/paint/README.md`. Each its own commit; the gate green; nothing a product page loads changed (the viewer's page check run).

### UNCALLED-CODE-REVIEW

Blind, §Reviews: each removal re-run by `git grep` for a caller, the viewer's page check green.

### PAGE-NATIVE-CHANNELS (the coordinating session, 2026-12-25)

*The owner:* can our code in a web view really talk to a native network part, by an event channel in Kotlin perhaps, with a foreign-function call behind it? How is the talk avoided? *Found:* the channel exists and is our "message port": Android's guide recommends `addWebMessageListener`, two-way and asynchronous, with `byte[]` (https://developer.android.com/develop/ui/views/layout/webapps/native-api-access-jsbridge: "Even with byte arrays, the system copies data across the inter-process communication (IPC) boundary between the app and the isolated process that WebView uses to render the web content."). And with network, decode and paint native and the page kept for its controls, no picture crosses: `docs/native/evidence/paint-under-page.md` (PR 776; iOS simulators only, slider and finger scroll only). "Link" has named both in our pages, which confused the owner. *Decides:* whether that form (network, decode and paint native, the page for the screens) goes ahead of the two compared so far.
*Plan, simplest first.* (1) One table of **every** channel, Android and iOS, from the vendors' reference and the engine's source, today's versions: `addWebMessageListener` and its reply proxy, `postWebMessage` ports (can a port be handed to a worker, so the page's main thread is not in the way?), `addJavascriptInterface`, `evaluateJavascript`, `shouldInterceptRequest`, the shared-memory message (state, version), WebKit's script messages with replies, `WKURLSchemeHandler`, named buffers, a loopback socket, the web view pointed at a proxy the app runs; and what does not exist (a native function called inside the page's process; an extension of the engine), each with its source. Each: direction, binary or text, events or calls, threads, copies, versions, what our code calls behind it (JNI, C). (2) The same count for what the page does **with no native part**: how a byte goes from the web view's own network code to our worker, which process each is in, and the copies. So: how much does a native part add over what the web view already does inside? Labelled read or theory. (3) The form where only gestures and states cross: messages a gesture and their bytes, what is native (network, decode, paint, window and level, zoom, the cache), what stays the page's, what is written twice beside the browser's client, and which needs of `features-by-route.md` it breaks or eases (the paint stall on test Macs, the engine's memory, threads, the page's 256 MiB); on Android, the same layering with a transparent web view over a native surface: is it documented, and its known faults. (4) Put it as a row in `routes-without-a-link.md`'s tables and order, beside no web view and the page with its link; its smallest trial on Android (the emulator, then the S23), as a brief appended with its review. (5) Use one word each from here: "messages" for gestures and states, "frames through the page" for pictures crossing; correct the pages it touches in place.
*Checked by:* every "does not exist" has a vendor's or an engine's line behind it, else it reads "not found". Ends with the plain-prose explanation for the owner.

### PAGE-NATIVE-CHANNELS-REVIEW

Blind, §Reviews. Refetch every quote; look for a channel the table lacks before reading its conclusion.

### PAGE-NATIVE-CHANNELS-FIX (PAGE-NATIVE-CHANNELS-REVIEW, 2026-12-25)

*Plan, simplest first.* `docs/queue/PAGE-NATIVE-CHANNELS-REVIEW/findings.md` B1, B2. (1) Merge `claude/app-routes-without-link`
(`721af2dd9` or its tip) into `claude/page-native-channels`, no rebase; resolve both conflicts keeping that commit's §6 and its iOS
order (the page kept first, on an iPhone). (2) Restate §7.5's iOS paragraph, summary point 6 and the owner's decision against that
order: where messages only (K-h) sits among the page-kept forms the iPhone cell would try; theory, provisional. (3) §7.2: add the
binary or worker-reaching channels the review lists (loopback WebTransport from a worker; Android's worker and service-worker
requests to `shouldInterceptRequest`, read or "not found"; a packet tunnel, `VpnService` read), and one line naming the text-only
ones with their *WA* rows; or say why each is out. Nothing else changes. *Checked by:* the merged tree's line-doc size step, the
quotes added fetched, the plain words for the owner updated.

### PAGE-NATIVE-CHANNELS-FIX-REVIEW

Blind, §Reviews. B1 and B2 read against the findings; the new quotes refetched; not merged.


### PAINT-UNDER-PAGE-ANDROID (PAGE-NATIVE-CHANNELS, 2026-12-25)

*Found:* with network, decode and paint native and the page kept for the controls, only messages cross (K-h);
`docs/native/evidence/paint-under-page.md` shows it on two iOS simulators only; Android's form, a `SurfaceView` under a
transparent `WebView`, is documented in pieces and never tried (`docs/app/evidence/routes-without-a-link.md` §7.4, on
`claude/page-native-channels`). *Decides:* whether K-h works on Android as behaviour, so its phone cell (a step's time
from gesture to paint) is worth a place in the owner's sitting.
*Plan, simplest first.* (1) Port the trial as written: the same page (`lab/viewer-shell/under/`), the same checks 1–7
and mutants (`--opaque`, `--drop 3`), the app a `SurfaceView` with `client/native`'s painter under a `WebView` with a
transparent background, the page's `{show: i}` by `addWebMessageListener` and its reply proxy; the protocol page
pushed before the first counted run, the iOS page's sections extended with an Android column rather than a new file.
(2) An Android emulator on GitHub's Linux runner (§CI machines), 3 rounds; screens by `adb exec-out screencap`, the
painter's read-back as on iOS. (3) If the picture does not show through (outcome B), try `setZOrderMediaOverlay` once,
then the second form (the native view above the page at the rectangle it reports) as the iOS page names it. (4) Count
the Kotlin added and what of the Rust is shared with iOS's. The S23 cell is written into the sitting's list as a
proposal, not run (this file runs nothing on a phone).
*Checked by:* each mutant killed; the counts set against the iOS run's (24 messages a 24-slice scroll, one a jump).
Ends with the plain-prose explanation for the owner.

### PAINT-UNDER-PAGE-ANDROID-REVIEW

Blind, §Reviews. Rerun the verdict from the kept rows and screens; check the protocol commit precedes the first counted
run; read the Android form against `SurfaceView`'s documented limits.

### DOWNLOADER-FINAL-CHECK (the coordinating session, 2026-12-25)

*The owner:* the downloaders are good; after the final check, if everything is fine, they can be merged. *Found:* the design is one downloader, the lossless frames in their own file named by `?exact=` (PRs 771, 761, 833, 842, 846); its branch is a stack of trials about 980 commits behind the release with 98 files, most of them rows. The ask that waits behind the fill's stream headers (PR 852) is in the release too. *Decides:* the merge.
*Plan, simplest first.* (1) On a new branch from the release's tip bring the design only, not its trials: the evidence pages it cites, no lab arms, no switch. **One way remains:** the second downloader, its worker, its connection and what paused one for the other are removed in the same change; the lines removed and added are counted, and any old piece that must stay is named with its reason. (2) PR 852's patch as its own commit, with its server test. (3) The whole gate and the viewer's page check, over QUIC and the WebSocket; a pair, a single series, a series list; a reconnect with a lossless frame owed; an older server or an older link (say which breaks and whether that matters: both are released together). (4) First picture, a step, a jump, lossless on a press, and bytes sent for each byte needed, against the release, interleaved, 6 rounds on two links, pre-registered: a tie or better on each, or it is not fine. (5) The PR's text: what a reader gains, what the code loses, in ten lines.
*Checked by:* the gate green in CI; every new test mutated. Ends with "fine" or "not fine: why", and the plain-prose explanation for the owner.

### DOWNLOADER-FINAL-CHECK-REVIEW

Blind, §Reviews. Attack what was left behind of the old way, and the numbers of (4). Ends "ready to merge: branch, commit" or fix rows.


### DOWNLOADER-STEP-TIE (appended by DOWNLOADER-FINAL-CHECK, 2026-12-25)

*Found:* `docs/client/evidence/exact-frames-as-further-indexes.md` §The final check's result on `claude/one-downloader`: at the
protocol's 12 rounds the step (slice 1 painted after a step taken at the first picture) is not shown a tie, OD − REL +7
[−31, +49] ms on LTE (margin 19) and −12 [−43, +33] on LOSS (margin 20), 25 of 96 visits void (the relay's p99 over 1 ms);
every other reading tie or better. *Decides:* whether one downloader slows a step; the merge waits on it.
*Plan, simplest first.* (1) Read first what differs at the first step: the exact frames' decoder started at `exactOnView`
beside the view's, against the release's second worker; a cause read is measured alone. (2) The step alone, pre-registered
and pushed before its first counted visit: five steps a visit (slices 1 to 5, each as the last is shown), the visit's median,
12 rounds on LTE and LOSS, REL (`2b7610d05`) against OD at the PR's tip, `lab/one-downloader-check/rule.py`'s rule (margin
10 % of REL's median, at least 17 ms); voids reported. (3) Worse: the cause fixed by its design, with its test.
*Checked by:* the rows and the rule. Ends "fine" or "not fine: why", and the plain-prose explanation for the owner.

### DOWNLOADER-STEP-TIE-REVIEW

Blind, §Reviews: the rule rerun from the rows; the protocol's commit before the first counted visit. Ends "ready to merge:
claude/one-downloader, commit" or fix rows.

### DOWNLOADER-REMNANTS-FIX (appended by DOWNLOADER-FINAL-CHECK-REVIEW, 2026-12-25)

*Found:* `docs/queue/DOWNLOADER-FINAL-CHECK-REVIEW/findings.md` M1, M2, m1 to m3: pieces of the second downloader left on
`claude/one-downloader` and not named. *Decides:* nothing measured; one way only, as DOWNLOADER-FINAL-CHECK (1) asked.
*Plan, simplest first.* After DOWNLOADER-STEP-TIE, on its tip. (1) M1: the controller asks its own client for entry `n + i`;
`controller.exactClient` and the view worker's shim go, with their null checks; the controller's tests read the same claims
through the one client. (2) M2: `server/dev-server.py`'s `--exact-transport` made optional with the pair, kept for
`?delivery=exact` and named with that reason, or removed with that delivery's demo if nothing else reads it; `demo-pair.sh`
writes no transport file the page does not read. (3) m1: `client/README.md` §Optimal quality's first lines rewritten in place.
(4) m2: say in `link.rs`'s design page why an ask's write error beside an exact file may be dropped, or propagate it as the
release does. (5) m3: PR 861's text without the footer, its line count at its tip. Nothing timed changes: no rerun.
*Checked by:* the gate (or the steps this container runs, named), every changed test mutated, `demo-check.mjs` and
`pair-check.mjs` on QUIC and the WebSocket. Ends "fine" or "not fine: why", and the plain-prose explanation for the owner.

### DOWNLOADER-REMNANTS-FIX-REVIEW

Blind, §Reviews: M1, M2, m1 to m3 closed, the mutants redone, nothing timed changed. With DOWNLOADER-STEP-TIE-REVIEW's,
its "ready to merge: claude/one-downloader, commit" is the merge's word.
### WANTED-LIST-IN-PRODUCT (the coordinating session, 2026-12-25)

*The owner:* the wire messages are good; after the final check, if everything is fine, they can be merged. *Found:* `docs/design/protocol-metrics.md` §6–§7 (PR 826): one message, the ordered list of frames still wanted, each replacing the last; the trial that decides it is LIST-UNHELD-TRIAL. *Decides:* the merge. **If the trial's reviewed verdict is against the list, build nothing:** write what it says, name the smallest change to today's messages that it supports, and end.
*Plan, simplest first.* (1) The list exactly as the trial ran it, on both carriers; a frame not started is dropped by a new list, a started one finishes; the messages it replaces are removed in the same change (`request_frame`, `stream_frames`, the depth of asks), not kept beside it; `docs/WIRE.md` rewritten to what remains. If DOWNLOADER-FINAL-CHECK's branch is not merged yet, start from it and say so. (2) Refusals: a list too long, a frame out of range, a list for frames of the lossless file; each with a test. (3) The gate, the page check on both carriers, the counts of `perf_counts` changed with their reason. (4) Against the release, interleaved and pre-registered as DOWNLOADER-FINAL-CHECK (4). (5) Lines added and removed.
*Checked by:* every new test mutated; no old message left in the product's code. Ends with "fine" or "not fine: why", and the plain-prose explanation for the owner.

### WANTED-LIST-IN-PRODUCT-REVIEW

Blind, §Reviews. Attack a lost frame first (a list crossing a frame's end, a reconnect), then what is left of the old messages. Ends "ready to merge: branch, commit" or fix rows.

### ASK-DEPTH-BELOW-FOUR (appended by WANTED-LIST-IN-PRODUCT-REVIEW, 2026-12-25)

*Found:* `docs/queue/WANTED-LIST-IN-PRODUCT-REVIEW/findings.md` B1: the trial's A\* (`askDepth` = D_min, 1 at r40 and 2 at
r150 on 2.15 MB frames) halved a jump against depth 4 (0.90 against 1.73 s at r40, 1.88 against 3.54 s at r150, measured on
`claude/list-unheld-trial`), but PR 839 clamps the depth to [4, 16] and read 4 on big frames at every reading, so it is
depth 4 there. *Decides:* the depth's lower bound once the link is timed. *Plan, simplest first.* (1) The clamp's 4 lowered
to a fixed floor once 8 gaps and one head are timed (4 stays the depth before that), one constant, no flag; candidates 2 and
1 (1 = the formula unclamped). (2) Pre-registered on the want-message rig, pushed before the first counted row: floor 4
(PR 839 as it is), 2, 1, interleaved in `lab/order.mjs`'s seeded order, 4 rounds, r40 and r150, 2.15 MB frames, JUMP,
RETURN, SCROLL; the jump, the sum, the slowest step, bytes sent for each byte taken. Predicted (theory): 2 halves r150's
jump and keeps r40's slowest step within 10 % of 4's; 1 loses r40's slowest step (as A\* did, 1.45–1.51 against 0.85–0.99 s).
Ruled out: a floor whose slowest step at r40 is over 4's by more than 10 %, or whose bytes per byte taken rise over 4's.
(3) The 50 kB r150 cell rerun once on the chosen floor: its depth 8 must not move. (4) In the same change, WANTED-LIST-IN-PRODUCT's
Result corrected in place: its smallest change is this row, not PR 839 alone; and its owner paragraph's jump is against
the depth by link, not today's 4 (findings m3). *Checked by:* a downloader test that a timed big-frame link at 150 ms takes
the floor (mutated: the 4 restored fails it); the existing depth tests pass. Fixtures and the host's saturation named
(the relay at 20 Mbit/s overruns on r150, as the trial says). Ends with the plain-prose explanation for the owner.

### ASK-DEPTH-BELOW-FOUR-REVIEW (appended by WANTED-LIST-IN-PRODUCT-REVIEW, 2026-12-25)

Blind, §Reviews: the page pushed before the first counted row, the medians recomputed from the rows, the mutant redone,
the floor not chosen on a margin the rows cannot settle, the correction made in place. Ends "ready to merge: branch, commit" or fix rows.

### ASK-DEPTH-BELOW-FOUR-FIX (appended by ASK-DEPTH-BELOW-FOUR-REVIEW, 2026-12-25)

*Found:* `docs/queue/ASK-DEPTH-BELOW-FOUR-REVIEW/findings.md` B1: the floor 2 is admitted by r150 SCROLL-JUMP F2/F4 0.857 (bar 0.90)
and kept by r150 SCROLL 1.087 (bound 1.10), and four rounds settle neither: one round of four crosses each bar (0.916, 1.120), and a
resampled 95 % interval of each median ratio crosses it (0.64–0.93, 1.06–1.11); the first leans on one F4 visit (5 526 ms). *Decides:*
whether the floor is 2 or stays 4, on rows that settle it. *Plan, simplest first.* (1) Pre-registered as a dated rerun section of
`ask-depth-by-link.md` §The floor below four, pushed before the first counted row: the same rig and fixtures, r150 only, SCROLL-JUMP and
SCROLL, F4 and F2 interleaved by `lab/order.mjs` (F1 stays out, on bytes), 8 new rounds pooled with the 4 counted. The rule fixed
there before any row: settled when the pooled ratio's interval (the method named, with its seed) lies wholly on one side of each bar;
F2 kept only if both settle its way; settled against F2 or not settled after 12 rounds: the floor stays 4, `ASK_FLOOR` and PR 874 closed
with the reason on the page. (2) The verdict in place on the page, ARCHITECTURE's and the ADR's lines, and WANTED-LIST-IN-PRODUCT's
corrected Result if it moves. (3) m1: the floor test on a link where the formula gives 1 (e.g. a 15 ms trip, 400 ms frames), so
`ASK_FLOOR = 1` fails it, mutated both ways; m2: the page says the floor applies after 4 gaps, not the brief's 8, and why. *Checked by:*
the pre-registration's push before the first new row (its commit cited); the interval recomputable from the rows by a script on the rig;
`downloader.test.mjs` green and red under both mutants. Fixtures and the relay's overrun named. Ends with the plain-prose explanation
for the owner.

### ASK-DEPTH-BELOW-FOUR-FIX-REVIEW (appended by ASK-DEPTH-BELOW-FOUR-REVIEW, 2026-12-25)

Blind, §Reviews: the rerun's page pushed before its first row, the interval recomputed from the pooled rows, both mutants redone, the
verdict the pre-registered rule's. Ends "ready to merge: branch, commit" or fix rows.

### RELEASE-GATHER-7 (the coordinating session, 2026-12-25)

*Decides:* one merge at one yes, in place of about fifteen. Reviewed ready, each to be taken at its reviewed commit: 849 (its gate red once on a check that passed before: read it first; left out if it is the change's), 825, 805, 817 with 819, 786, 803, 765, 736, 737, 756, 784 with 793, 828, 830 with 835, 843, and 798 (`59ecae3d8`; only CI's gate was owed; this branch's gate gives it). *Left out, not to be added:* 799 and 667 (not adopted), 796 (a form to choose), 785 (waits for the controller's choice), 724 (another switch, waits for the same), 851 and every app branch.
*Plan.* (1) For each: a word of the owner's or a later page that holds it back? Then it is left out and named. Still true on today's tip? 736 and 737 are 979 commits behind: what they fix must still fail on the release, shown, else left out. (2) Merge `--no-ff`, one by one, conflicts resolved as the union each side meant, line docs within their size. (3) The whole gate and the image build on the branch, in CI. (4) The PR's body: one line each, what a reader or an operator gets, what it adds in lines and settings. Nothing merged into the release.
*Checked by:* CI green at the tip; each PR's own test still fails without its change where it has one. Ends with the plain-prose explanation for the owner.

### RELEASE-GATHER-7-REVIEW

Blind, §Reviews: each part equals its reviewed commit but for the conflicts named. Ends "ready to merge: branch, commit" or fix rows.

### RELEASE-GATHER-7-FIX (appended by RELEASE-GATHER-7-REVIEW, 2026-12-25)

*Found:* `docs/queue/RELEASE-GATHER-7-REVIEW/findings.md` B1: PR 798 is merged at `59ecae3d8`, which no review has passed (the last said ready at `58bc4e0bd`; REPORT-ASKS-AGAIN, blocked on CI's gate alone, added the release merge `560854414` and `7b2d5e46a` after it, and REPORT-ASKS-AGAIN-REVIEW has not run). Every other part equals its reviewed commit. *Decides:* the commit 798 enters at, or that it leaves. *Plan, simplest first.* (1) REPORT-ASKS-AGAIN-REVIEW says ready at `59ecae3d8`: nothing changes on the branch; the row ends done naming that review (CI's gate it lacked is run 51704977780 on PR 854, 798 among the parts). (2) Ready at a later commit: merge that commit `--no-ff` into `claude/release-gather-7`, conflicts named. (3) Not ready by this row's latest: revert `abb032f71` (`-m 1`) and with it `50e3ee42d` (its tests leave with 798's), 798 named left out in the PR body and the line doc. m1 to m3 of the findings go with it (the PR body's footer and row name, 849's stale note, the PR's number in the line docs). *Checked by:* CI's gate on PR 854 green at the new tip (or the tip unchanged, case 1). Nothing merged into the release. Ends with the plain-prose explanation for the owner.

*Added by the coordinating session, 12-25:* PR 873 (RELEASE-GATHER-8) and PR 854 conflict in `client/view/view-worker.js`, `docs/transport/design.md` and three line docs (`git merge-tree` of `7a6c9b467` and `97e74926f`). If 873 is in `claude/release-v0` when this row runs, merge the release's tip into this branch, resolve each conflict as the union both sides meant, name each in the merge commit, and read CI's gate on the new tip. If it is not, leave the code as it is and say so.

### RELEASE-GATHER-7-FIX-REVIEW

Blind, §Reviews: 798's part equals the commit its review named; nothing else on the branch moved. Ends "ready to merge: branch, commit" or fix rows.

### FILL-NOT-ASKED-AGAIN-FLAKE (appended by GATE-ON-RELEASE-PRS, 2026-12-25)

*Found:* PR 849's gate run 51697083194, attempt 1, on `850e867ae`. That commit's code is `claude/release-v0` `2b7610d05`'s; only `gate.yml` and docs differ. `gate (product)` failed in `client/contract/run_wire.sh`: `FAIL: downloader: the fill completes without being asked again (63 of 120)`, `ask-during-fill (downloader): 2/3 checks passed` (`client/contract/ask-during-fill.html:99`). The other five clients passed 3/3. Attempt 2, on the same commit, was green. The release's own push run 51678818265 was also green. *Decides:* whether a reader's fill can stop after an ask made during it (a product defect), or only the test can (its timing).
*Plan, simplest first.* (1) Run the page in a loop, 200 runs in CI on a workflow of the row's own branch (§CI machines), and count the red ones, with the server's and client's lines for each. (2) Red with the product's code: trace which side drops the rest of the fill, fix it by its design, and add a test that fails without the fix. (3) Red only from the test's wait: fix the wait to an event, never a longer timer. *Checked by:* 200 runs green after the fix, and the mutation red. Ends with the plain-prose explanation for the owner.

### FILL-NOT-ASKED-AGAIN-FLAKE-REVIEW

Blind, §Reviews.

### ASK-DEPTH-BY-LINK-FIX-2 (appended by ASK-DEPTH-BY-LINK-FIX-REVIEW, 2026-12-25)

*Found:* `docs/queue/ASK-DEPTH-BY-LINK-FIX-REVIEW/findings.md` B1: `headMs` 0 and a mean gap of 0 give 0/0, so `askDepth()`
is `NaN` and `serveWant` issues no ask (*measured*, the tests' served link on a clock rounded to 1 ms, 0.3 ms trip: 2 of
4 wants stopped). *Decides:* the form that keeps the depth a whole number in [4, 16] on every input. *Plan, simplest first.*
(1) The trip and the frame time each read as at least the clock's step (say `Math.max(1, …)` ms, both), which removes the
0/0 and adds no flag; (2) `|| 4` after the clamp, if (1) changes a measured depth. Ruled out: any that moves rerun 2's
depths (8 on 50 kB at r150, 4 on 2.1 MB) in the existing tests. *Checked by:* a downloader test on a 1 ms clock with a
0.3 ms trip and 0 ms frames whose want lands whole (mutated: without the change it stops), the three depth tests still
passing; the minors m1–m3 answered on the evidence page or left to the gathering row. Nothing on a phone or the lab host.
Ends with the plain-prose explanation for the owner.

### ASK-DEPTH-BY-LINK-FIX-2-REVIEW (appended by ASK-DEPTH-BY-LINK-FIX-REVIEW, 2026-12-25)

Blind, §Reviews: attack whether any input still gives a depth outside [4, 16] or not a whole number, and whether the
existing depth tests' readings moved.

### RELEASE-REQUIRES-GATE (appended by GATE-ON-RELEASE-PRS-REVIEW, 2026-12-25)

*Found:* `docs/queue/GATE-ON-RELEASE-PRS-REVIEW/findings.md` paths 1 and 2. *Decides:* whether a PR into the release can merge without a green gate. *Plan, simplest first.* (1) Once PR 793 lands, the owner adds `claude/release-v0` to the ruleset that requires `gate-passed` on `main` (or a second one like it); GitHub keeps a skipped run's check pending, which blocks the merge. (2) Nothing else: a direct push stays possible to whoever the rules allow, and the push run reads it. *Checked by:* the review row.

### RELEASE-REQUIRES-GATE-REVIEW

Blind, §Reviews: `gh api repos/{owner}/{repo}/rulesets` names `claude/release-v0` with `gate-passed` required and enforcement active; an open draft PR into the release shows the check required. Ends with the plain-prose explanation for the owner.

### ZERO-RTT-SERVER-COST-FIX (appended by ZERO-RTT-SERVER-COST-REVIEW, 2026-12-25)

*Found:* `docs/queue/ZERO-RTT-SERVER-COST-REVIEW/findings.md` B1, M1–M3 (m1, n1, n2 wording, gathered later). *Decides:*
whether PR 857's rule "only a read before the handshake" holds on every path, and whether its page claims what was built.
*Plan, simplest first.* On `claude/zero-rtt-server-cost`: (1) B1: `serve_raw`'s reader lifts the gate on the handshake
future's `true` only, keeps it on `false` (the connection ended uncompleted, `quinn/src/connection.rs:1224–1226`); no new
flag, the same match. A test whose early flight is a read then a non-read (behind `unfinishable`) and that kills the
review's mutant B (`docs/queue/ZERO-RTT-SERVER-COST-REVIEW/mutants.diff`); both mutants A and B shown killed. (2) M1: the
page's line 4 and Verdict corrected in place, as `docs/adr/disk-access.md` §2 corrects: changes 1 and 3 reach every ALPN
of the one endpoint, why that is safe for WebTransport, and the browser's possible gain from tokens as *not measured*.
(3) M2: the ticket store's 256 places (about 128 dials, *derived*) named in the Gain, the Recommended's provisional inputs
and the owner's paragraph, with its size as the lever. (4) M3: the `early` 262 144 B cell named in the Verdict as owed
before adoption. Ruled out: a new counted run (the counts stand). *Checked by:* the server's tests, the mutants,
`comment_budget.sh`, the gate as far as its container runs it (CI's run read or said not run). Ends with the plain-prose
explanation for the owner. Not merged: the owner decides.

### ZERO-RTT-SERVER-COST-FIX-REVIEW

Blind, §Reviews: mutants A, B and C of `mutants.diff` redone against the new test; the corrected sentences against the
sources quoted in the findings; nothing outside the four items changed.

### CHANNELS-NATIVE-CODE (the coordinating session, 2026-12-25)

*Common to the channel rows.* The owner, 12-25: "we need to know about every possible channel in every possible app route. We might even need to consider or search for other app routes." Read first `docs/app/evidence/routes-without-a-link.md` (all, §7 is the model) and `docs/app/evidence/features-by-route.md` on `claude/page-native-channels`; do not repeat what they hold. For **each** channel: who starts it and its direction; binary or text; an event or a call that waits; which threads and processes it touches; copies of a frame's bytes, counted from the source; whether it can carry a decoded frame or only gestures; the oldest system or version; its state (stable, preview, dropped); what our code writes on each side. Every cell cites the vendor's page or the source line, quoted; "does not exist" needs such a line, else "not found". Label each figure measured, read or theory. Nothing is ruled out here: the pros, cons and needs, in the frame the other pages use. Phones first. Nothing is posted anywhere. Ends with a plain-prose explanation for the owner, twenty lines at most.

*This row.* The routes with no web view and our core in Rust or C: Kotlin with Compose, Swift with SwiftUI or UIKit, full Rust, Kotlin Multiplatform. (1) App language to core and back: JNI (arrays copied or pinned, direct `ByteBuffer`, `@CriticalNative`, callbacks from a native thread), UniFFI and its cost, Swift's C interop, Kotlin/Native's cinterop, a C ABI with function pointers. (2) Core to screen with no copy through the app's language: `ANativeWindow`, `AHardwareBuffer`, `SurfaceControl`, `SurfaceTexture`, Vulkan or GL import; `CVPixelBuffer` and `IOSurface`, `CAMetalLayer`, `AVSampleBufferDisplayLayer`; which of them hold a 12-bit or 16-bit gray sample. (3) The hardware decoder's output on each, and whether the core reads it. (4) Which part of our present browser client is written again on each route.

### CHANNELS-CROSS-PLATFORM (the coordinating session, 2026-12-25)

*Common:* the first paragraph of §CHANNELS-NATIVE-CODE's brief, all of it.

*This row.* One section a framework: React Native (JSI, Turbo Modules, Fabric views, `ArrayBuffer` shared with native, worklets on another thread), Flutter (`dart:ffi`, platform channels, `Texture`, external typed data, isolates, platform views), MAUI (P/Invoke, handlers, `HybridWebView`), Capacitor and Cordova (what their bridge is underneath, and whether bytes cross as text), Tauri on phones (commands, raw payloads, channels, its custom scheme), NativeScript, Compose Multiplatform. For each: can it carry a frame with no copy, can our core call into it from its own thread, and does the framework force a link that a plain app would not have?

### CHANNELS-ENGINE-WITHOUT-WEB (the coordinating session, 2026-12-25)

*Common:* the first paragraph of §CHANNELS-NATIVE-CODE's brief, all of it.

*This row.* Our page's logic (`client/`: what to ask for, the window of frames, the gestures) kept in its own language, run by a script engine inside the app, with network, decode and paint native: JavaScriptCore on iOS, Android's `JavaScriptEngine` library, Hermes, V8 or QuickJS embedded. For each: does it run inside the app's process, is there compilation to machine code on iOS (Apple's rule, quoted), WebAssembly, workers, native functions called directly, bytes shared without a copy, its size in the app, who keeps it up to date. Then list, by file, which of our modules could run there unchanged and which touch the page (`document`, `canvas`, `Worker`, `fetch`, `WebTransport`). It decides whether "one logic, two apps, no web view" exists as a route.

### APP-ROUTES-WIDE-SEARCH (the coordinating session, 2026-12-25)

*Common:* the first paragraph of §CHANNELS-NATIVE-CODE's brief, all of it.

*This row.* Search widely, then name each route not in `routes-without-a-link.md`: an engine other than the system's (GeckoView, an embedded Chromium, Servo; Apple's BrowserEngineKit and where it is allowed), the installed web app (Trusted Web Activity, Home Screen web apps) and what it changes in network and memory, Skia, wgpu, Slint, Qt, Godot or Unity as the drawing layer, Swift on Android and Skip, Lynx, Valdi, Kotlin/Native, and what the search itself brings up. One paragraph and one table line a route: how it works, its channels, its network (can our own QUIC with migration run in it), its decoder and paint, bit depth, state and who maintains it, what of our code stays. Then the three the owner should look at beside the present ones, and the ones that fall by a hard fact, with the fact quoted. Look first at open source medical viewers and at apps that move many large pictures: which route did they take, by their own word.

### CHANNELS-PORT-TO-WORKER (the coordinating session, 2026-12-25)

*Common:* the first paragraph of §CHANNELS-NATIVE-CODE's brief, all of it.

*This row, a run.* §7 of `routes-without-a-link.md` holds, as theory, that a message port can be handed to our worker so that the page's main thread is out of the way. Try it: on the Android emulator (`createWebMessageChannel`, and `addWebMessageListener` for the control) and, for whatever iOS offers that reaches a worker, on the simulators. Two arms interleaved, 20 pairs: to the main thread and passed on, and straight to the worker; with the main thread idle and with it held for 50 ms at a time. Report bytes exact, order kept, arrival latency (p50, p95). One size a DBT frame has and one a gesture has. The host is an emulator: say it orders the arms and gives no phone figure. Reuse the shells in `claude/app-shell-*`; write no new one.

### CHANNELS-PORT-TO-WORKER-REVIEW

As §Reviews; also break the handing-over on purpose and see the test fail, and check that the held main thread was really held.

### CHANNELS-PORT-TO-WORKER-FIX (appended by CHANNELS-PORT-TO-WORKER-REVIEW, 2026-12-25)

*Found:* `docs/queue/CHANNELS-PORT-TO-WORKER-REVIEW/findings.md` B1, m1, m2. *Decides:* whether any way iOS offers reaches our worker past the page's main thread (I1 or I2 of `port-to-worker.md`); Android's A1 is not rerun. *Plan, simplest first.* (1) A third iOS arm, `socket-worker`: our worker opens a `WebSocket` to `127.0.0.1` on a port the shell's `NWListener` (Network.framework, `NWProtocolWebSocket`) took, binary messages in the page's existing framing; the pings and pongs go over the same socket. Added to the existing shell (`Channels.swift`, `worker.js`, `schedule.py`'s iOS arms), no new shell. WebTransport from the worker: record only whether `typeof WebTransport` is a function in the worker on each runtime; it is not run (no HTTP/3 listener in the shell). (2) m2: the stream reader fills one buffer of the frame's length once the length is read, so `scheme-worker` is at its best. (3) The page's §Predictions gains `socket-worker`'s, with its refutation, **pushed before the run**; then one run of the existing workflow's iOS job, the three arms interleaved by the seeded schedule, 20 rounds, both runtimes. (4) m1: run 51739045098's iOS 18.6 rows (`docs/queue/CHANNELS-PORT-TO-WORKER-REVIEW/runs/51739045098-ios/`) committed under `runs/` and named on the page as a run of the earlier code. *Ruled out if* the worker cannot open the loopback socket on the simulator (an ATS, local-network or WebKit refusal): the refusal quoted is the result, and I2 then stands with that line. *Checked by:* `read.py` on the new rows; the hold shown held as the review did (every held block of `eval-main` with a message delayed 30 ms or more); the iOS verdict and §7.2's socket row rewritten from the rows; the owner's paragraph rewritten. Emulator rule: these order the arms and give no phone figure.

### CHANNELS-PORT-TO-WORKER-FIX-REVIEW

Blind, §Reviews: the predictions pushed before the run; the rows the run's artifact; the hold held; `socket-worker` broken on purpose (its messages passed through the main thread) and seen to move, as the review did for Android; nothing in the Android half changed.

### CHANNELS-DESKTOP (the coordinating session, 2026-12-25)

*Common:* the first paragraph of §CHANNELS-NATIVE-CODE's brief, all of it.

*This row.* Computers, second in order: Electron (main to renderer, `MessagePort`, utility process, native addons, shared memory or its absence), WebView2 (`PostSharedBufferToScript`, host objects), WKWebView on macOS, CEF, Tauri, Qt, Compose for desktop. The browser product stays the fallback on computers. Which one lets one core serve phones and computers?

### CHANNELS-JOINED (the coordinating session, 2026-12-25)

One table: every route in a row, every way of crossing in a column group (app language to core, page to native, core to screen), in the frame of `routes-without-a-link.md`, with the evidence pages behind it; add CHANNELS-DESKTOP and CHANNELS-PORT-TO-WORKER where they are done, else name them as owed. Open again the source of each cell that decides something. Then: which routes carry frames with no copy through a script or a web engine; which only need gestures to cross; which new route deserves the owner's look; and what changes, if anything, in the provisional order. Routes with no link inside go first (the owner, 12-25). An order is a recommendation, not a decision: write what would turn it. Update `docs/app/decision.md` only with a pointer. Ends with the plain-prose explanation for the owner.

### CHANNELS-JOINED-REVIEW

As §Reviews; also open at least 25 sources over the four evidence pages, all the "does not exist" ones first, and list each cell whose source does not say it.

### CHANNELS-JOINED-FIX (appended by CHANNELS-JOINED-REVIEW, 2026-12-25)

*Found:* `docs/queue/CHANNELS-JOINED-REVIEW/findings.md` B1–B4 and M1–M5. *Decides:* nothing new; it makes four cells say what their sources say. *Plan, simplest first.* (1) B1: WS §3, §5, §6 and RBC's Valdi row and §3 say Valdi's `<custom-view>` injects a `UIView` or `View` (its `native-customviews.md`, quoted); what stays unread is a GPU surface in it; the owner's decision reads "whether a Metal or Surface view in a `<custom-view>` is read next". (2) B2: Skip's `ComposeView` quoted in WS and RBC's Skip row; WS l.259's condition restored in RBC l.117. (3) B3: RBC §2's JNA cost under UniFFI quotes direct mapping (FAQ l.190, l.194), the ~10X kept for interface mapping only. (4) B4: XP's `JavaScriptReplyProxy` cells carry its `@UiThread` and whether Capacitor's code already posts `resolve` there (read it). (5) M1–M5 as written in the findings, each in place, a correction noted where a claim was retracted. No reordering unless a corrected cell moves one; say so if it does. Checked by: each corrected cell's source quoted again with its fetch date.

### CHANNELS-JOINED-FIX-REVIEW

Blind, §Reviews: B1–B4 and M1–M5 closed against their sources; nothing else in the five pages changed.

### WHAT-STAYS-LIST (the coordinating session, 2026-12-25)

The owner, 12-25, on new designs replacing the old way: "that depends. We don't want always that. Sometimes severals paths are wanted, but generally, except it's a product decision, only one remains. I would propose to move to a pending or todo whenever something like that is found, because it might be product decision too to decide what stays." So: one living list, `docs/queue/what-stays-list.md`, on this branch. A line for every place the release keeps two or more ways to do one thing, or a thing nobody uses. Start from `docs/queue/CODE-THE-PRODUCT-RUNS/findings-census.md` (the 13 on the owner, the 9 on nobody, the 6 on a run), `docs/what-the-product-runs.md` on `claude/code-the-product-runs`, `docs/paths-inventory.md`, SIMPLIFY-NOW, LAB-FLAGS-OWNED, UNCALLED-CODE; check each against `claude/release-v0` with PR 854 in. Each line: **what it is for** in plain words, who asked for it and when (its commit or document), who uses it today, what a reader or an operator would lose without it, whether it comes back in the native app, the options, a recommendation, and *yours to decide* or *already decided* with the owner's words. Where two sources disagree, say which is right today. Order: what a reader could notice first. The purposes come from the commits and the documents, never from the name. Remove nothing; ask nothing twice.

### OPEN-PRS-NOTHING-LOST-1 (the coordinating session, 2026-12-25)

The owner, 12-25: "just to be sure we r not loosing nothing important, tell me about these and others in this sate" (reviewed or finished work that is in no batch). For each open PR from 600 up (read by api.github.com without a credential): is its content in `claude/release-v0` or in PR 854 (compare the content, not only the ancestry), replaced by a later PR (name it), waiting on a named decision, waiting on nothing (forgotten), or a study whose page should be in the release's `docs/`? One line each: what it gives, state of its review and gate, verdict, next step. Head the page with the forgotten ones and the ones with something a reader would gain. Close no PR, delete nothing, merge nothing. Append a row only for a forgotten change with a clear gain, at most five.

### OPEN-PRS-NOTHING-LOST-2 (the coordinating session, 2026-12-25)

As OPEN-PRS-NOTHING-LOST-1, for the open PRs 400 to 599.

### OPEN-PRS-NOTHING-LOST-3 (the coordinating session, 2026-12-25)

As OPEN-PRS-NOTHING-LOST-1, for the open PRs below 400; most were absorbed by the unified branch, so check content, not branch names.

### CODE-NOT-RUN-IS-TESTED (the coordinating session, 2026-12-25)

`docs/what-the-product-runs.md` (`claude/code-the-product-runs`) lists the server and page lines that no reader's run reached: about 255 of error handling, 165 of the cold read, and the page's. Run the test suites with the same coverage tool: for each block still not reached, the smallest test through the store's or the transport's own test levers that reaches it, or the reason it cannot be reached (then a line in `docs/queue/what-stays-list.md`). Only blocks a reader can meet: a lost link, a bad file, a refused session, a slow disk. Mutate each new test. No new test lever in the product.

### CODE-NOT-RUN-IS-TESTED-REVIEW

As §Reviews; also rerun the coverage and mutate three of the tests.

### PAGE-FAILURES-SHOWN (appended by CODE-NOT-RUN-IS-TESTED, 2026-12-25)

*Plan, simplest first.* `docs/what-the-tests-reach.md` (PR 876) §Results, *Page*: 16 functions a reader meets when
something fails are run by no test and no visit (`docs/what-the-tests-reach/page-reached-by-nothing.tsv`, the rows marked
*reader-met, owed*). (1) The five in the downloader and `cache.js` (`downloader.js:888` and `r.onerror`, the cache or
IndexedDB refused; `unkeep`, `uncached` under *wider*; `cache.js:79`) by `downloader.test.mjs`'s existing fakes, one test
each, as `decodersThatNeverComeUpFailTheStart` does. (2) The eleven in the page and its workers (`viewer.js` `failed`,
`withheld`, `waiting`, `unshown`, `:63`, `:110`; `paint-worker.js:215`; `view-worker.js` `lost`, `onError`; `head.js:39–40`)
by the viewer's browser check, made to fail through what `run_check.sh` already serves: an unknown series, a crafted
frame the server serves and the decoder refuses, `WEBGL_lose_context` from the check, a transport file that fails to load.
A block that takes a new lever in the product is not tested: it gets its reason and a what-stays line instead. Checked by
PR 858's V8 tool on the check (each block now run) and a mutant per test. No new test lever in the product.

### PAGE-FAILURES-SHOWN-REVIEW

As §Reviews; also mutate three of the tests and say whether each failure the page shows reads right to a reader.

### RELEASE-GATHER-8 (appended by OPEN-PRS-NOTHING-LOST-1, 2026-12-25)

*Found:* `docs/queue/OPEN-PRS-NOTHING-LOST-1/table.md` §Forgotten: 861 (`4cb014328`, ready by DOWNLOADER-REMNANTS-FIX-REVIEW; the owner's 12-25 yes "if everything is fine"), 862 (`e5fff3c49`, ready by WKWEBVIEW-PAINT-STEPS-FIX-2-REVIEW) and 869 (`b93e4618e`, ready by REDIAL-ON-NETWORK-RETURN-REVIEW) are reviewed, on the release's tip, and in no batch. *Decides:* one merge at one yes, as RELEASE-GATHER-7 does. *Plan, simplest first.* (1) Still true on today's tip: each PR's own test fails without its change (run it on `claude/release-v0`). (2) Merge each `--no-ff` at its reviewed commit, 861 first (the largest), conflicts resolved as the union each side meant, line docs within their size; a semantic conflict found by a test is fixed in its merge and named. If 854 has merged by then, start from the tip that holds it. (3) The draft PR into `claude/release-v0`, so CI's gate runs on it; read that run. (4) The PR's body: one line each, what a reader gets, the lines it adds, settings; 861's "Generated by" footer is not copied. Nothing merged into the release. *Checked by:* CI green at the tip; each PR's test red without its change. Ends with the plain-prose explanation for the owner.

### RELEASE-GATHER-8-REVIEW

As §Reviews: each merge read against its parents and its reviewed commit; the tests' red-without-change rerun for one of the three; CI's run read.

### APP-DOCS-GATHER (the app-routes session, 2026-12-25)

*Found:* `docs/app` is not on `claude/release-v0`, though a study's page goes there as soon as its review passes (`CLAUDE.md` §Agents). The pages sit in a stack of draft PRs (707, 823, 831, 832, 838, 848, 853, 864 to 868, 870 and those they rest on), each into the other, so nobody reading the release sees the app work and `docs/lines/app.md` exists in as many versions as branches. *Decides:* one merge instead of the stack. *Plan, simplest first.* (1) From the release's tip, merge `--no-ff` at their reviewed commits: `claude/channels-joined` `d7297b7b0` (it holds most of the stack), `claude/channels-port-to-worker` `3c600f750`, `claude/app-features-by-route` `15723b1fc`, `claude/app-on-computers` `65330a87b`, `claude/app-shell-phone-cell` `1a046b39a`, `claude/app-shell-tauri-arm` `1b848dfc9`. A scratch merge showed one conflict file, `docs/lines/app.md`: the union, each "review next" that has since been done said as done, within its size. (2) Read each row's review first and take only a commit whose last review found no blocker; a branch with none is left out and named. (3) **No change of the product enters by this door:** `claude/app-features-by-route` also changes `server/src/transport/origin.rs`; where RELEASE-GATHER-8 (PR 862's commit) already carries it, take it from there and say so, else leave it out and name it. (4) `claude/paint-under-page-android` and `claude/webview-fetch-fill-cell` carry client and server code and rest on older bases: bring their evidence pages and lab files only if they stand without that code, else list what holds them. (5) New workflow files: list each with its trigger; none may run on the release's pushes. (6) Every link in `docs/app` resolves in the merged tree. The PR's body: which PRs it replaces, which stay open and why. Close none. *Checked by:* the gate, CI on the draft PR.

### APP-DOCS-GATHER-REVIEW

As §Reviews: each merge read against its parents and its reviewed commit; nothing under `client/`, `server/` or `ingest/` changed; the pages' numbers unchanged by the merge; the list of replaced PRs checked by content, not by name.


### APP-DOCS-GATHER-FIX (appended by APP-DOCS-GATHER-REVIEW, 2026-12-25)

*Found:* `docs/queue/APP-DOCS-GATHER-REVIEW/findings.md`: B1, `scripts/check_personal_paths.sh` exits 1 on the gather merged onto the release (31 hits, the macOS runner's home in six folders of raw logs under `docs/app/evidence/features-by-route/probe/`), green on the release alone; m1, PR 877 lists 838 under Replaces though 838's origin listing is held out. *Decides:* that the gather can merge with the gate green. *Plan, simplest first.* On `claude/app-docs-gather`, one commit: (1) B1: in those logs only, the runner's home written as `~/`, as the release's `97e74926f` did, nothing else in them changed; a page that quotes a changed line, if any, quoted the same way; (2) m1: PR 877's body moves 838 from Replaces to Stay open, for its origin listing (`857e5ee20`, `f49d66796`), and `docs/lines/app.md` says the same. Nothing else. *Checked by:* `scripts/check_personal_paths.sh` and `scripts/check_links.py` on the branch merged in a scratch tree onto the release's tip, the rest of the gate as far as the container runs it, CI's run if any.

### APP-DOCS-GATHER-FIX-REVIEW (appended by APP-DOCS-GATHER-REVIEW, 2026-12-25)

As §Reviews: B1 and m1 closed; the changed logs differ from their parents only in the home's spelling (`git diff --word-diff`); nothing else changed; the personal-path step green on the merged tree. Ends "ready to merge: branch, commit".
### ARM-DECODE-SIMD (the app-routes session, 2026-12-25)

*Why now:* `docs/decode/README.md` §P-ARM (October) was argued and never run, shelved as "only for a native client, which does not exist yet". The goal changed: every app route with no web page decodes with native OpenJPH, whose Arm dispatch is empty at 0.31.0, while a browser on the same phone gets its SIMD through WebAssembly. *Decides:* whether "slower exact decoding" stays a cost of the no-web-page routes. The outcomes: no-SIMD over 1.2 × the SIMD arm and the SIMD arm at or under WebAssembly's time: the port is part of those routes' price and the cost goes from the pages; no-SIMD within 1.2 ×: no port, the cost was overstated; the SIMD arm still over WebAssembly's: the cost stands, with its number. *Simplest first.* First read whether OpenJPH's newest release or main has gained Arm kernels since 0.31.0, and what of OpenHTJ2K's NEON is maintained: if upstream has it, take that and build nothing. Else the `*_wasm.cpp` kernels through SIMDe, as P-ARM says, one build flag and no kernel rewritten. *Arms*, one binary each, decode only, interleaved in a seeded order, on **Arm** hosts (`ubuntu-24.04-arm` and a `macos-15` Apple-silicon runner), not x86: (a) OpenJPH as it builds today for Arm, (b) with the kernels, (c) the product's WebAssembly in Node on the same machine; an A/A of (a). Frames: the public series the decode pages already use, breast tomosynthesis and an ultrasound among them, every frame exact by its digest. *Predictions* (P-ARM's, theory): (a) 1.3 to 2.0 × (b); (c) 1.1 to 1.5 × (b). Push the page with these before the first counted run. Ratios between arms on one machine only; no time is a phone's, and Apple's M cores and a server's Arm cores are not a phone's: say so. If (b) earns it, the Android and iOS builds that would carry it are named, not made. *Checked by:* the exact digests; a kernel broken on purpose turns them red.

### ARM-DECODE-SIMD-REVIEW

As §Reviews; also rerun the job once and recompute the ratios from its rows; check that arm (a) is the build the app trials really use.

### ARM-DECODE-SIMD-FIX (appended by ARM-DECODE-SIMD-REVIEW, 2026-12-25)

*Plan.* From `docs/queue/ARM-DECODE-SIMD-REVIEW/findings.md` B1, M1, M2, m1 to m3; documents and one comment only, nothing run,
on `claude/arm-decode-simd-review` (pulled first). *Decided:* `docs/decode/evidence/arm-native-simd.md`'s Verdict states the
pre-registered outcome per machine and set over the three runs, and labels any other reading a departure. *Simplest first:*
(a) B1 and M1 corrected in place (`docs/adr/disk-access.md` §2 the model) in the Verdict, the plain prose, `docs/decode/README.md`'s
P-ARM line and `docs/codecs/README.md`'s row, the owner's question worded from the pre-registered outcome; (b) M2: the N2 verdict
scoped to the SIMDe translation, the 64 → 16 alignment named as a second difference (theory), `build.sh`'s comment corrected;
(c) m1, m2 a clause each beside the text they qualify. *Rules out:* a new run (M2's re-check waits on a port being chosen).
*Checked by:* every number traceable to a committed run's rows, `scripts/check_links.py` and the comment budget clean, no
queue-row name in `docs/`. A session that wrote neither the work (KuCAavJi) nor the review (6Jzaa5si).

### ARM-DECODE-SIMD-FIX-REVIEW

As §Reviews: each finding closed against its text in the findings file, the per-set outcomes recomputed from the three runs' rows, nothing
else changed. Ends "ready to merge: branch, commit" or fix rows; not merged.

### PLAN-PARITY-RUST (the app-routes session, 2026-12-25)

*Why:* every page of the app routes carries "the plan's parity with the browser's: not shown", and it holds up two choices: whether our JavaScript must go into a script engine inside the app (`engine-without-web-view.md` §4), and how much of React Native's advantage (the planner kept) is real. *Decides:* | the Rust plan asks for and shows the same | the script-engine route and React Native lose what sets them apart; a no-web-page app needs no script engine | ; | it differs in cases a reader meets | the list of them, with the lines each would take in Rust, is the price, against an engine's | ; | it lacks a whole behaviour of the release (the presets, the one downloader, asking ahead) | named as such |. *Plan, simplest first.* One list of gestures and arrivals as data (open, step, fast scroll, reverse, jump, a preset change, a lost link and its return, little memory), run through the release's planner (`client/view/`, its present tests are the model) and through `client/native/src/view.rs`, each over a stand-in transport that answers at given moments; the two outputs are the same two lists: frames asked, in order, and frames shown. Compare list by list; theory first: read both and write the expected differences before running. No plan is changed. Where `claude/release-v0` lacks the one downloader (PR 861) at the start, say which commit was compared. *Checked by:* a change made on purpose in either plan turns the comparison red.

### PLAN-PARITY-RUST-REVIEW

As §Reviews; also add three gesture lists of your own, one with a jump during a lost link, and say whether the differences found cover them.

### PLAN-PARITY-RUST-FIX (appended by PLAN-PARITY-RUST-REVIEW, 2026-12-25)

*Plan.* From `docs/queue/PLAN-PARITY-RUST-REVIEW/findings.md` B1, m1 to m4. *Decided:* `docs/native/evidence/plan-parity.md`
says what each client does on a loss longer than one dial, and its price list holds it. *Simplest first:* (a) T8 and §3's
lost-link row corrected in place (§2 of `docs/adr/disk-access.md` the model), the difference added to §4's table with the
Rust it would take (*estimate*, from the browser's lines that do it: `downloader.js`'s re-dial loop, `controller.js`
`refused`'s lost branch), labelled *read*; the verdict's outcome and §5 changed only if this moves them; m1 to m4 in the
same pass. (b) Only if (a) leaves a claim the page makes about the loss untested: a rig case where the stand-in, past the
re-dial bound, calls the browser's `refused(i, reason, true)` and the probe ends as `redialling` does. *Ruled out:* (b)
when (a) labels every loss claim *read*. No plan is changed. *Checked by:* (b)'s case red with `refused`'s lost branch
removed; the rig and wire `--expect` green; the gate as run by the review.

### PLAN-PARITY-RUST-FIX-REVIEW

As §Reviews: B1 and m1 to m4 closed as `findings.md` states them, the cited lines reread at `2b7610d05`, nothing else
changed. Merges `claude/plan-parity-rust-review` into `claude/plan-parity-rust` `--no-ff` only as the newest Amendment's
merge rule allows; ends "ready to merge: branch, commit" for PR 880.

### VIEWER-CELLS-SWITCH-TEST (appended by PLAN-PARITY-RUST-FIX-REVIEW, 2026-12-25)

*Plan.* From `docs/queue/PLAN-PARITY-RUST-FIX-REVIEW/findings.md` §Not run here. *Decided:* the test asks of `switching`
what its millisecond rounding can keep. `lab/phone/viewer_cells.py` `switching` rounds `issued` and `s` to 3 places
each, so a 50 ms command can read 0.049 apart; `test_each_switch_keeps_when_its_command_was_issued_and_returned` asks
0.05 and fails 6 of 6 at `da79093cf`, 4 of 6 at `851d5130c`. *Simplest first:* (a) the test's bound is the sleep less the
two roundings, `0.05 - 0.001`, its claim unchanged; `switching` unchanged. (b) Only if (a) still fails alone in 20 runs
on an idle container: the sleep made longer than the bound by a margin, and the reason in one line. *Ruled out:* a retry,
a skip, or changing what `switching` records. *Checked by:* the test alone 20 of 20 green; a mutant with `issued` taken
after the command turns it red; the gate's lab part.

### VIEWER-CELLS-SWITCH-TEST-REVIEW

As §Reviews: the 20 runs and the mutant redone, nothing else changed. Ends "ready to merge: branch, commit".

### VALDI-OUR-VIEW (the app-routes session, 2026-12-25)

*From:* `routes-by-channel.md` §3 on `claude/channels-joined`: Valdi is the one new route with the screens written once, in TypeScript, with no web page and no link. Read there, documented: a `<custom-view>` takes a `UIView` or a `View`. *Not read:* whether a view backed by a `CAMetalLayer`, a `SurfaceView` or a `TextureView` works in it. *Decides:* whether Valdi goes to a trial or falls. *Read, from its source at a named commit:* (1) how a `<custom-view>` is created, laid out, reused and destroyed on each phone, and whether a surface survives reuse and scrolling; `SurfaceView` against `TextureView` there; (2) who may draw and from which thread; what a gesture on the view reaches, and in how many hops; (3) how its C++, Swift or Kotlin bindings reach a Rust library, the types that cross, on which thread; (4) which script engine it runs on each phone, whether interpreted on the iPhone, whether our planner's modules load as they are; (5) what it adds to an app's size and memory, only where its pages say it; (6) its state: releases, who commits, open defects about custom views and surfaces, its licence; (7) the same two questions, (1) and (2), for Skip's `ComposeView`. What refutes each claim named beside it. A trial is specified only if the reading leaves it standing: its smallest form, on an emulator and a simulator, behaviour only. Nothing is built here, nothing posted.

### VALDI-OUR-VIEW-REVIEW

As §Reviews; also open the source of every cell that lets Valdi stand or fall, at the commit named.

### VALDI-OUR-VIEW-FIX (appended by VALDI-OUR-VIEW-REVIEW, 2026-12-25: B1; M1, M2; m1 to m4)

*Plan.* From `docs/queue/VALDI-OUR-VIEW-REVIEW/findings.md`. Decided: §7's text only; the verdict (Valdi stands, to a trial) is not reopened. On `claude/valdi-our-view`, simplest first, each corrected in place as `docs/adr/disk-access.md` §2 does (the claim, what refutes it, the corrected claim), quoting the source lines the findings name at Valdi `2b02652b8`: (1) B1: item 4 says the planner's `.js` files load as JavaScript (`valdi_compiled.bzl:244`, `valdi_core`'s `Long.js` loaded by `Init.js:44`) once their ES module syntax is made CommonJS (the loader's wrapper, `JavaScriptUtils.cpp:808`; the syntax point *theory*), not rewritten into TypeScript; the owner paragraph, the line doc and `routes-by-channel.md` where they carry the cost, the same; the trial adds one converted planner module loaded on both phones. (2) M1: item 2's iOS sentence names the `hitTest:` overrides, the default `super` path and the custom hit-test case through script; the trial states no custom hit test above our view. (3) M2: item 1's iOS sentence cites the `CAMetalLayer` view in `<animatedimage>`, *theory* becoming *source*. (4) m1 to m4 in one pass. Ruled out: any new reading beyond the findings' lines. Checked by: each quote re-opened at the commit; the doc steps of the gate (`scripts/gate.sh`, CI did not run, §Rules of this file); the line-doc size step on the branch merged onto `claude/channels-joined` in a scratch tree.

### VALDI-OUR-VIEW-FIX-REVIEW

As §Reviews: B1, M1, M2 and m1 to m4 closed against the source at `2b02652b8`; nothing else in §7 changed (`git diff`); the verdict unchanged. Ends "ready to merge: branch, commit" or fix rows.

### IPHONE-BY-THE-MINUTE (the app-routes session, 2026-12-25)

*Why:* the order on the iPhone rests on one cell nobody can run, `docs/app/decision.md` §4 and its §Owed 3: our page in a web view on **one real iPhone**, its peak memory and any kill, one-thread decode time against Safari's, the paint at steps and jumps, a return after 30 s away. Every page ends at "no iPhone is at hand". Real phones are let by the minute: `docs/decode/mobile/device-model.md` l. 274 already quotes AWS Device Farm ("$0.17 per device minute", a free trial of 1,000), read for another question. *Decides:* whether the owner can have that cell without buying a phone. *Read, each service's own current page quoted:* AWS Device Farm, BrowserStack, Sauce Labs, Firebase Test Lab, and any other with real iPhones; also what a used iPhone and a borrowed one need. For each: iPhone models and iOS versions (26 and 27 wanted); installing **our own app** and who signs it (the service, or an Apple developer account and its price); whether a script drives it or only a hand; what can be read back: the web content process's memory, a kill by the system and its log, `os_signpost` or a page's own timings, the screen; Safari on the same phone; whether the page reaches a server of ours, over UDP too; whether the phone is shared, warm or reset between sessions; price for about three hours; **what leaves us** and what the service keeps. The cell's needs go in one table, needs against services, met, not met or not found. Only public demo series are ever loaded there. *Open no account, start no trial, send nothing*: that is the owner's. Ends with the cheapest way that meets every need, what it costs, and the steps the owner would do by hand.

### IPHONE-BY-THE-MINUTE-REVIEW

As §Reviews; also open again every page behind a met or a price, and say what the cheapest way cannot answer of `decision.md` §Owed 3.

### IPHONE-BY-THE-MINUTE-FIX (appended by IPHONE-BY-THE-MINUTE-REVIEW, 2026-12-25)

*Plan.* From `docs/queue/IPHONE-BY-THE-MINUTE-REVIEW/findings.md`. Decided: the page only, corrected in place (`CLAUDE.md` §Docs), no code. Simplest first:
(B1) §4 and N5/N6 say what `Shell.swift:213` does today (the end noted into the app's own JSON, not the device log); read, for AWS Device Farm,
BrowserStack and Sauce Labs, how an app's own files come back, quoted, or else write "the kit logs to the device log" as a need the cell kit owes;
(B2) the verdict lists per let service met / may meet / not met with not found never counted as met, and names the look that settles AWS's N1;
(B3) a need row for the return after 30 s away, labelled theory unless a service's page says it; M1–M5 as the findings word them; the page's
"What the cheapest way cannot answer" taken from the findings, kept labelled; `decision.md` §Owed 3's line moved if the verdict's words change.
Ruled out: a new page or any account opened. *Checked by:* every new quote reopened by the review; the verdict's lines match the table cell for cell.

### IPHONE-BY-THE-MINUTE-FIX-REVIEW

As §Reviews; also check the verdict against the table cell for cell and reopen each quote the fix added.

### IPHONE-CELL-KIT (the app-routes session, 2026-12-25)

*From:* IPHONE-BY-THE-MINUTE. *Decides:* nothing by itself; it makes the iPhone cell one sitting, on a let, bought or borrowed phone. *Protocol first, pushed before any run:* `decision.md` §4's refutations as a table of outcomes with a bound each and what each leads to for the routes (the page kept; the app painting under the page; no web page), written before any number is seen; a kill counts, it is never void. *Then the smallest kit:* the iOS shell that exists in `lab/viewer-shell/` with the viewer inside, not a new app; the visits of `viewer-in-app-shell.md`; memory read by the way the service allows; Safari on the same phone as the control, interleaved; a reader that turns the rows into the table's verdict. Paint stalls judged by read-back, as `wkwebview-paint-steps` does. Dry-run whole on the iOS 26 simulator and the newest one the runner has: it shows the kit works and gives no figure. Its page says, step by step, what the owner does by hand, with every command. No secret, no signing identity and no address in the repository. If no service met the needs, build only what a borrowed iPhone and a Mac need and say so. *Checked by:* a frame altered on purpose, a stall made on purpose and a killed web process each reach the verdict.

### IPHONE-CELL-KIT-REVIEW

As §Reviews; **the owner, 12-25: free ways only, whenever possible**: the kit runs on a borrowed iPhone with a free signing team, or inside a service's free trial, and names no paid step as needed; also apply the verdict's table to three made-up results, one a kill, and say whether each leads where `decision.md` §4 says.

### SWIFT-SCREENS-TRIAL (the app-routes session, 2026-12-25)

*From:* `routes-by-channel.md` §3 item 2: with no web page on the iPhone, Swift screens over our Rust core are recommended ahead of Compose Multiplatform, by reading alone; Compose ran on the simulator, Swift never did. *Decides:* whether that recommendation stands. | Swift reaches the same checks with no second binding and no compositor above our layer | stands | ; | it needs as many bindings or lines as Compose's iOS half | falls: one shared screen code is then the better buy |. *Plan, simplest first.* `lab/swift-app/`: the Rust core of `lab/compose-app/core` as it is, through a C header (no generated binding unless the plain one fails, and say why), the painter on a `CAMetalLayer` in a `UIView`, a SwiftUI screen with exactly what the Compose trial shows, no more. The same `verdict.mjs` checks. Then side by side, read from both trees and from the runs: lines written by hand for each phone and shared; bindings; threads a gesture crosses to the paint; the layers between our picture and the screen; the app's size; what breaks at a toolkit's upgrade. The controls of today's viewer that neither trial has are counted, with their lines in `client/`, so the price of "every screen again" is a list and not a phrase. Simulators iOS 26 and the newest the runner has: behaviour only, no time quoted as a phone's. *Checked by:* every frame exact at the read-back; a sample altered on purpose turns it red.

### SWIFT-SCREENS-TRIAL-REVIEW

As §Reviews; also count the lines of both trials yourself, by the same rule, and look for the arm made worse than its best.

### CHANNELS-DESKTOP-REVIEW

As §Reviews; also open again the source of the three cells that say a frame reaches the page with no copy, of every "does not exist", and of the claim that Tauri alone shares both the page and the Rust core on five systems: each must say it, at the commit or page named.

### CHANNELS-DESKTOP-FIX (appended by CHANNELS-DESKTOP-REVIEW, 2026-12-25)

*Found:* `docs/queue/CHANNELS-DESKTOP-REVIEW/findings.md` B1, B2, m1 to m4. *Decides:* only the page's wording; no new source is read but those the findings quote. *Plan, simplest first,* on `claude/channels-desktop`, one commit on PR 875: (1) B1: Electron's addon row, §The answer 1, the pros table, `docs/app/README.md` §5's sentence and the owner's paragraph say the page's script gets the frame with no copy only with the sandbox **and** context isolation off (`docs/tutorial/context-isolation.md` l. 5 at 54b8578b4 quoted), else 1 through `contextBridge`. (2) B2: "Tauri alone" in `docs/app/README.md` and the owner's paragraph carries answer 5's qualifier (no second language, one bridge); Tauri's five systems quoted from its `README.md`. (3) m1 CEF's 0 "if our core writes into the store, else 1"; m2 D32's quote said of iOS; m3 WebKitGTK's WebTransport sourced as absent; m4 l. 171 named beside its commit. Nothing else changes. *Checked by:* `scripts/check_links.py` back to the base's count; line docs within size; the owner's paragraph reread against §The answer.

### CHANNELS-DESKTOP-FIX-REVIEW

Blind, §Reviews: each finding closed at its source, nothing else changed, `check_links.py` no worse than the base.

### APP-ORDER-AGAIN (the app-routes session, 2026-12-25)

One page for the owner, `docs/app/README.md` rewritten in place, and the pages it points to brought into step. In: the rows this one needs, and what the 25th's morning already gave and the joined table lacks: on Android a native part reaches our worker without the page's main thread, on the iPhone none of the three ways tried does (`port-to-worker.md`); WebTransport of the page itself runs in the iPhone's web view from iOS 26.4 and not in Lockdown Mode (`features-by-route/probe.md`); computers. **Amended 12-25 14:50, the owner:** our own transport is the point of an app; a page that dials for itself is the baseline, not a route to try first, since the web engine's network then sets its limits. Two rules meet: our own transport, and no link inside the app where it can be avoided. Together they leave the ways with no web page; beside them the page that keeps only its controls (a few bytes a gesture cross), then the page that draws (frames cross). Say this first, plainly, and correct `README.md`, `decision.md`, `routes-without-a-link.md` §6 and `routes-by-channel.md` §3, which put the page's own transport in front. Rust alone is a possible answer for the app's language: RUST-ONLY-HOW-FAR, RUST-APP-TRIAL. Take in every row of 12-25 14:50 that is done, and name the ones that are not. *Frame:* the owner's of 12-23: every way with what it is, what it needs, its pros and its cons, theory first, a trial only as "possible"; labels are no ranking; Android, iPhone and computers apart; an option set aside names the goal it was judged for and what brings it back. Ways with no link inside the app first (the owner, 12-25). *Then:* what the evidence now closes and what it does not; which measurement decides each open choice (the S23's evening A and B, the iPhone cell) and what each result leads to; the choices that are the owner's, at most five, each explained before it is asked. An order is a recommendation, never a decision. Correct in place every sentence of `docs/app` that these results made wrong. One of them is known: since PR 873 (`claude/release-v0` `851d5130c`) a page on Android ends its re-dial's wait when a network arrives, so the wait it added at a Wi-Fi loss fell from 1.06–1.14 s to 0.19–0.29 s for the arms that move nothing (`docs/transport/evidence/redial-after-a-drop.md` §5, one emulator, behaviour only); `decision.md` still weighs native's gain on Android against the page before it. Weigh it again, and say what is left for native there and on the iPhone apart. The benefits and the costs stand side by side with no verdict: the owner has not decided to build it. Ends with the plain-prose explanation for the owner, thirty lines at most.

### APP-ORDER-AGAIN-REVIEW

As §Reviews; also argue for the route the page ranks last on each phone, and say whether the page already answers that argument.

### RELEASE-GATHER-7-ON-TIP (the coordinating session, 2026-12-25)

`claude/release-v0` is `851d5130c` since PR 873 merged. `git merge-tree` with `claude/release-gather-7` conflicts in `client/transport/downloader.test.mjs`, `client/view/view-worker.js`, `docs/transport/design.md` and the line docs `client`, `release`, `transport`. *Plan.* Merge the release's tip into the branch, each conflict resolved as the union both sides meant and named in the merge commit; run the tests of both sides that touch those files, with 805's and 861's mutants redone; line docs within size; CI's gate read on the new tip. No other change. Ends with the plain-prose explanation for the owner: what the batch gives a reader, and what it does not change (it holds no change of the wire messages).

### RELEASE-GATHER-7-ON-TIP-REVIEW

As §Reviews; read the conflict resolutions against both parents, line by line.

### ZERO-RTT-GATED (the coordinating session, 2026-12-25)

*The owner, 12-25:* the implementation should be completely correct before anyone weighs whether to take it. *Plan, simplest first.* (1) Merge `claude/release-v0`'s tip and `claude/gate-on-release-prs` (`850e867ae`) into the branch: the second makes CI's gate run on this PR by itself, so no branch is copied; one conflict, `server/src/transport/server.rs`, resolved as the union and named. (2) Read the gate whole; fix what is red here. (3) The review's owed cell: a returning phone on a new address, the 262 kB frame, whose last byte rose to 4.95 round trips with early data and no token: find why (server and client logs, then the source), fix it if it is ours, or say on the page what bounds it. The protocol for any rerun is pushed first. (4) m1 to m3 of ZERO-RTT-SERVER-COST-FIX-REVIEW. *Checked by:* the gate green at the tip, the five tests' mutants redone after the merge. Not merged: taking 0-RTT is the owner's, later. The plain-prose end explains 0-RTT from nothing: what it saves, for whom, what it risks.

### ZERO-RTT-GATED-REVIEW

As §Reviews; also read what an early message can make the server do, from the code, as an attacker would.

### LIST-BOUNDED-THEORY (the coordinating session, 2026-12-25)

*The owner, 12-25:* "what we cannot explain might end up in some cases being a problem in methodology, test impl", and theory had pointed to the list being better. *Found by the coordinating session, reading `docs/design/evidence/list-without-a-hold.md` and its rows' table* (check each, keep or refute it):
1. **The verdict compares against messages we do not ship.** The bar was A\* (`askDepth` 1 or 2). Against A, which ships, the list ties r150's JUMP (3 562 against 3 542 ms), halves r40's (900 against 1 728), ties SCROLL, and is mixed on RETURN (−2 %, +12 %) and BURST. A\*'s own gain on large frames did not settle later (ASK-DEPTH-BELOW-FOUR-FIX).
2. **The jump's loss is the server's buffer, not the message.** §1 derived it before the run: up to quinn's 10 MB begun and unsent. The pre-registered outcome (2) named the next step, a bound on begun bytes, and it was never queued. A\* has such a bound by construction (one or two frames asked), the list had none: two things changed at once.
3. **"Messages up" refuted two cells on 198 bytes a visit**, though `protocol-metrics.md` §1 says that metric never decides (T), and the page ran C+'s send rule, not §6's (send when the head changes).
4. **An open defect of the test page:** it asked again for frames it already had (18 frames on BURST), cause not separated.
5. **The link was overrun on r150** by the server's default controller (about three packets in five dropped at the relay's queue), since explained by PACE-IN-FOURS-CONTROLLER; `--congestion bbr-bound` removes it.
6. **The cells where theory favours the list never ran:** small frames (void by design: all in hand before the first gesture) and groups of 8.
*Plan, theory first.* (1) Correct that page's verdict in place, and `protocol-metrics.md` where it rests on it: what is refuted, what is a tie, what was not tested. (2) Explain defect 4 from the code and a debug visit; fix it with a test, mutated. (3) Theory for each cell, large and small frames, groups of 8: the wait at a jump, a step, a burst, the fill's idle time, the bytes sent for each needed, for A as shipped, A with PR 839's depth by the link, and L, the list with a bound on what is begun. Derive the bound: a new frame begins only while the bytes begun and not yet acknowledged are under about one round trip's bytes plus one frame, from what the server can read (`stopped()`, the session's path statistics), no number tuned to a link; a started frame always finishes (the owner's rule). Say where L should win, tie and lose **and why**, before any run, and whether the list then says anything PR 839 does not. An advocate for each side, given none of the text. (4) Pre-register the fair trial: arms A as shipped, A + 839, L; the server the same in every arm, under `bbr-bound` with one `bbr` leg to show the overrun's part; cells JUMP, RETURN, SCROLL, BURST, a small-frame series still arriving when the gestures start, a groups-of-8 series; enough rounds for the margins (ASK-DEPTH-BELOW-FOUR-FIX's interval, not a median of four); refuted only on `protocol-metrics.md`'s deciding metrics. (5) Count the lines each design adds and removes, product and native.
Ends with the plain-prose explanation for the owner: the mechanism, step by step, with one jump drawn in time for each design.

### LIST-BOUNDED-THEORY-REVIEW

As §Reviews; attack the six points above as well as the page: any of them wrong is a blocker.

### LIST-BOUNDED-TRIAL (the coordinating session, 2026-12-25)

The protocol LIST-BOUNDED-THEORY pre-registered and its review passed, run as written, lab code only. Each prediction against its rows; a miss is explained from the logs or named as not explained, never passed over; each loser is checked once for losing to its build. *Decides:* whether the list is built in the product. Ends with the plain-prose explanation for the owner.

### LIST-BOUNDED-TRIAL-REVIEW

As §Reviews; also recompute the table from the raw rows, and read the test page's code for a cost it charges to one arm only.

### RELEASE-GATHER-9 (the coordinating session, 2026-12-25)

As RELEASE-GATHER-8, from `claude/release-v0`'s tip, or from `claude/release-gather-7`'s if PR 854 is not merged yet. PR 839 at `db6ba13f3` (the number of frames asked at once follows the link, 4 to 16), 858 at `62bb787a5` (what the product runs), 872 at `0bf3991cb` (a test's flake). Each one's own test fails without it on the starting tip; each merged `--no-ff` at its reviewed commit; the evidence of ASK-DEPTH-BELOW-FOUR (`72c082e7f`, docs only) goes in with 839. If a review's commit has moved, name it and leave it out. 839's cost is said in the PR body in plain words: what a jump finds asked ahead of it at 16 against 4, in bytes and in time, derived for small and large frames.

### RELEASE-GATHER-9-REVIEW

As RELEASE-GATHER-8-REVIEW.

### BROWSER-NOTICE (the coordinating session, 2026-12-25)

*The owner, 12-25:* a notice at the top of the page that recommends Chromium browsers and says that the viewer might not work properly in others. *Plan, simplest first.* On a browser whose engine is not Chromium (the test `client/viewer/telemetry.js` already has, `ENGINES`; one definition, shared), one short line at the top of the list page and of the viewer: "Made for Chrome, Edge and other Chromium browsers. In this browser it may be slow or not work properly." A button closes it and that browser does not show it again. It covers no control and no part of the picture a reader needs, on a phone's width too; it delays nothing before the first picture. Every browser on an iPhone or iPad is WebKit, whatever its name: do not tell that reader to install Chrome; say only that this device's browsers are not fully supported yet. *Checked by:* user agents of Chrome, Edge, Samsung Internet, Firefox, Safari, and Chrome on iOS, each a test, mutated; a screenshot of both pages at phone and desktop width in the row's folder.

### BROWSER-NOTICE-REVIEW

As §Reviews.

### ENGINE-FIXES-FOR-THE-APP (the coordinating session, 2026-12-25)

*The owner, 12-25:* work that helps only other browsers can wait, unless the app needs it too, "like for webkit on iOS and macOS". *Decides:* which of our WebKit and Firefox items stop now and which go on. *Plan.* List every open or merged item that is there for an engine other than Chromium (PR 796's hand-off; the restore after a lost context; the session's stall after some frames; the start-loss re-dial; `safari-*`, `where-safari-holds-the-asks.md`; the oldest WebView's limits). For each: who meets it (a Safari reader; our page in an app's web view on iOS, on macOS; an Android WebView; nobody if the app paints natively), by what evidence (`features-by-route/probe.md` already shows no 15 s hold in WKWebView on the iOS 26.5 simulator), and the verdict: go on, wait, or drop. One gap is known: WKWebView in a **macOS** app was never tried, where Safari on the same test Macs froze 13 to 17 s. If the list turns on it, run `paint-steps` there on GitHub's macOS runner, protocol pushed first. App routes themselves belong to another session: this page is given to it, not a route chosen here. Ends with the plain-prose explanation for the owner.

### ENGINE-FIXES-FOR-THE-APP-REVIEW

As §Reviews.

### SHELL-SERVER-AT-LAUNCH (the app-routes session, 2026-12-25)

*Found* by the coordinating session: A5 (`docs/queue/PHONE-PLAN-NATIVE/page.md`, the page's WebSocket inside the app on a network that drops UDP) builds its APK at the sitting, and the laptop has no Gradle and no Android SDK. Its address on the Wi-Fi may not enter the repository. *Read here* (`1a046b39a`): the APK carries **two** things of the server, both in the transport file `lab/viewer-shell/serve.sh` writes into the app's assets: `SERVER_HOST`, and the hash of a certificate made with `-days 2`. An APK told only the address would still refuse a server started two days after the kit. *Decides:* whether A5 runs from the kit alone. *Plan, simplest first.* (1) One optional launch extra holding the **whole transport file**, served by `AssetServer` in place of the asset of that path when it is given; no address field, no parsing, nothing changed when it is absent. `serve.sh` makes the certificate and the file at the sitting as it does today, and `run.sh` passes the file with `adb shell am start` (mind the quoting through two shells; if it does not survive, push the file into the app's own folder instead and say why). (2) `udp_dropped.sh` with `APK=` given needs no Gradle, no SDK beyond `adb`, and says so at its first line when a tool is missing. (3) It drops UDP by a firewall rule through `sudo` on the laptop. Try the way with none: the transport file's `wt_url` names a UDP port on the laptop where a socket is bound and never answers, `ws_url` the server; to the page both are silence (*theory*). If the emulator shows the same outcome in both forms, that becomes the sitting's form and the rule stays for CI; else keep the rule and say what differed. The server must log no QUIC session in either. (4) The server's binary for the laptop (x86_64 Linux) goes into the kit too, unless the laptop's own build is what the sitting uses: name which. *Dry run*, on the emulator, in the existing job: the kit's APK built with an address that serves nobody, started with the transport file of a server with a new certificate: 5 visits with nothing dropped, 5 with the UDP silent, all exact, the carrier read each time. *Checked by:* the extra left out turns the run red (the baked address serves nobody); a wrong hash in the file turns the WebTransport arm to the WebSocket. Correct in place `viewer-in-app-shell.md` §A network that drops UDP and its two commands, and A5 on the plan page. Lab code only; nothing of the product changes. No address of any real machine in the repository, a log or the page: `ADDR` stands for it. The artifact's run number, its SHA-256 and its expiry date go in the Result.

### SHELL-SERVER-AT-LAUNCH-REVIEW

As §Reviews; also follow the sitting's commands as written on a machine with no Gradle and no Android SDK but `adb`, up to the point where a phone is needed, and say where they stop.

### PAGE-FAILURES-SHOWN-FIX (appended by PAGE-FAILURES-SHOWN, 2026-12-25)

*Found:* `docs/client/evidence/what-the-page-shows-on-failure.md` §Found on `claude/page-failures-shown` (measured,
Chromium, the check's series): (1) a frame openjph refuses reads `error: frame 0: 163048`, its exception a number;
(2) errors name frames from 0 where the status line and the slice number count from 1; (3) after a failed frame the
status line says `filling` for good; (4) the painter's loss stays on the status line once the context is restored and
the picture is back exact; (5) a dialling link to a series the host does not serve shows `loading…` while its dial is
tried again, its metadata's 404 unhandled. *Plan, simplest first.* One change each where the text is made, no flag:
(1) the decoder's refusal of a thrown non-Error says the codestream was refused, in words (`client/decode/htj2k.js` or
`wasm-glue.js`, wherever the number becomes the reason); (2) the page's `failed` handler names the frame as the number
does, from 1, the one place it formats it; (3) a failed frame counts towards the fill's end, which then says how many
failed; (4) a restore clears the painter's error, the restored callback already there; (5) the page reads a metadata
refusal while the dial is tried, as `head.js` reads the transport file's, and shows it. Name what each removes. *Checked
by:* `client/viewer/failure-check.mjs`'s assertions turned to the right reading, each failing on
`claude/page-failures-shown`'s tip, and its dialling arm asserting no page error at all; a mutant per fix. Ends with the
plain-prose explanation for the owner.

*Added by PAGE-FAILURES-SHOWN-REVIEW (2026-12-25), measured on the same series, Chromium:* (6) **a failed frame is not
seen where a reader looks.** At 412 px with touch the bar is hidden and the refused slice reads `1 / 3 · …`, the mark
of a picture still coming, for good; at 800 px the status line shows 507 of its 1610 px and the error is past the
cut; only at 1920 px is it on screen. The failed check is seen (its red mark over the picture). Simplest form: a frame
that failed shows its failure where the failed check already shows its own, `unshown`'s mark, so both have one place,
and its number drops the `…`. (7) A failed check's mark reads `NOT EXACT — htj2k gave X, not Y; htj2k gave X, not
shown`: the second decode's digest followed by the controller's `, not shown` reads as "X, not shown". Say the slice
is withheld apart from the digests. *Checked by*, in addition: each failure's visible text asserted at 412 px (touch)
and 800 px, not only the status line's text; `what-the-page-shows-on-failure.md` §Found says its five readings were
of the status line's text, read at no phone width. (8) `client/transport/downloader.test.mjs` failed once in 24 runs
here (the first, beside a release `cargo build`), its line lost and not reproduced in 23 more, 12 of them six at once:
run it 20 times under the same load; if the cause is the new IndexedDB test's 3 s stand-in (theory), wait on the
dial's own outcome instead of a clock.

### PAGE-FAILURES-SHOWN-FIX-REVIEW

As §Reviews; also read each of the five on the page (a screenshot of the status line each) and say whether it reads
right to a reader.

### RUST-ONLY-HOW-FAR (the app-routes session, 2026-12-25)

*Common to these seven rows.* **The owner, 12-25 afternoon: our own transport is the point of an app.** A page that dials for itself (its own WebTransport, or its own HTTP/3 `fetch`) is held to what the web engine's network does, so an app around it costs an app and gives next to nothing: it is the baseline here, never a route recommended. The routes compared are those where our Rust holds the connection: (A) the page draws, frames cross a link; (B) the page keeps its controls, the app holds network, decoding and paint; (C) no web page. *This row, reading only.* For each of A, B and C, on Android and on iPhone: which lines **must** be Java, Kotlin, Swift or Objective-C, which a tool writes for us, and which Rust reaches by a C interface or a binding. Go through what the app needs: start and lifecycle, a web view and a layer under it, the surface for our painter, touch, the slider and lists, text entry, screen reader, safe areas, rotation, the system's word on a network change (`NetworkCallback` is a class an app extends; the NDK gives the socket's network and no callback: `ways-into-an-app.md` §5.15; on iOS the `nw_` C interface), choosing a network, keeping the screen on, links that open the app, files, the store's packaging and signing. Then the Rust toolkits for the screens (Slint, egui, Dioxus, Makepad, Xilem and any other alive on phones): each from its own page and source, on phones today, what of that list it covers, its licence, its size, who maintains it, and an app in a store that uses it. And Tauri as the all-Rust holder of our own page (forms A and B): what of B its public interface allows. *Decides:* whether "two languages new to us" is a cost of an app, of some routes, or of a few dozen lines. The answer as one table and a count of lines by language, estimated ones said so.

### RUST-ONLY-HOW-FAR-REVIEW

As §Reviews; also open the source of every "must be Kotlin" and "must be Swift", and look for one a binding already covers.

### RUST-APP-TRIAL (the app-routes session, 2026-12-25)

*Common to these seven rows.* **The owner, 12-25 afternoon: our own transport is the point of an app.** A page that dials for itself (its own WebTransport, or its own HTTP/3 `fetch`) is held to what the web engine's network does, so an app around it costs an app and gives next to nothing: it is the baseline here, never a route recommended. The routes compared are those where our Rust holds the connection: (A) the page draws, frames cross a link; (B) the page keeps its controls, the app holds network, decoding and paint; (C) no web page. *This row, form C in one language.* `ways-into-an-app.md` §5.11: full Rust "not run"; the core ran on both phones under Compose, its own window never did. *Decides:* whether an all-Rust app is a route or a wish. | our window paints a series exact on both, takes a touch, and hears of a network change with no more than a few dozen lines outside Rust | stands, with that count | ; | it needs a screen layer of another language to be usable | falls back to screens in Swift, Kotlin or Compose, the reason named |. *Simplest first.* `client/native`'s session, plan, decoders and painter as they are; winit's own mobile start; one slider and one label in **one** Rust toolkit, the one RUST-ONLY-HOW-FAR's sources favour if it is done, else Slint, said so. Checks: every frame exact at the read-back; a drag moves the slice; leave and return repaints; on Android Wi-Fi off and on, the re-dial on the system's word; the picture and the slider survive a rotation. Count the lines by language, generated ones apart, and the app's size. Emulator and simulator: behaviour only. *Checked by:* a sample altered on purpose; the network's word dropped on purpose.

### RUST-APP-TRIAL-REVIEW

As §Reviews; also recount the lines by language, and say what a reader would miss first in the screens shown.

### UNDER-PAGE-WHOLE (the app-routes session, 2026-12-25)

*Common to these seven rows.* **The owner, 12-25 afternoon: our own transport is the point of an app.** A page that dials for itself (its own WebTransport, or its own HTTP/3 `fetch`) is held to what the web engine's network does, so an app around it costs an app and gives next to nothing: it is the baseline here, never a route recommended. The routes compared are those where our Rust holds the connection: (A) the page draws, frames cross a link; (B) the page keeps its controls, the app holds network, decoding and paint; (C) no web page. *This row, form B whole.* The trials so far (`docs/native/evidence/paint-under-page.md`, iOS and Android) used a cut-down page with a slider and frames already loaded. Never shown together: **the shipped viewer's own controls**, our Rust holding the connection, the decoding and the paint, and a network change in the middle. *Decides:* | the viewer's controls work with no decoder and no transport in the page, across a change | form B is a whole route, with its list of what still crosses | ; | some control needs the picture or the transport in the page | the list of them is B's price |. *Plan, simplest first.* From the release's viewer: which modules load and which do not; one adapter in place of the transport and the paint, by the page's present contract (`client/contract/`), no control rewritten. The app's side from the trial. Gestures: step, scroll, drag of contrast, zoom, pan, cine, *Lossless*, a preset change, leave and return; for each, the messages and their bytes, and what the reader sees. Then Wi-Fi off in a fill, on Android. **Try to hold the app's side in Rust alone** (a web view and a surface under it from Rust, by Tauri's or wry's handle) and count what could not be; if that costs more than a day's row, use the trial's Kotlin and Swift and say what stopped it. Behaviour only. *Checked by:* the trial's checks and mutants, on the real viewer.

### UNDER-PAGE-WHOLE-REVIEW

As §Reviews; also list every control of the release's viewer and check that each is in the page's table.

### NATIVE-GAIN-ANDROID (the app-routes session, 2026-12-25)

*Common to these seven rows.* **The owner, 12-25 afternoon: our own transport is the point of an app.** A page that dials for itself (its own WebTransport, or its own HTTP/3 `fetch`) is held to what the web engine's network does, so an app around it costs an app and gives next to nothing: it is the baseline here, never a route recommended. The routes compared are those where our Rust holds the connection: (A) the page draws, frames cross a link; (B) the page keeps its controls, the app holds network, decoding and paint; (C) no web page. *This row.* Since PR 873 (`851d5130c`) today's page on Android ends its re-dial's wait when a network arrives; `docs/app/decision.md` §1 prices our own transport against the page before that. *Decides:* what is left for our own transport on Android at a network change, in the words of a reader: the wait for the frame on screen, frames late at a reading pace. Arms in the same emulator, the same switch, the same series, interleaved in a seeded order: the shipped page in the app's web view at the release's tip; our Rust client reconnecting on the system's word; the same, the new connection opened before the old dies; the same, moving. Moments: Wi-Fi lost in a fill, lost while reading ahead, a jump just after, Wi-Fi back. The server carries `bbr-min-rtt-from-start` in every arm or in none, said which. Reuse the cells that exist (`frames-over-http3.md` §The phone cell in the app's web view; `first-version-trial.md`; the Compose trial's client): build only the joining. *The page first:* outcomes, each with what it leads to, and predictions, pushed before the first counted run. An emulator orders the arms and gives no phone's time. Where the page and native tie, say so plainly: that is a result. If theory predicted otherwise, the mechanism of the difference is found before the verdict is written.

### NATIVE-GAIN-ANDROID-REVIEW

As §Reviews; also check that the page's arm is the release's tip and at its best, and recompute each difference from the rows.

### NATIVE-CHANGE-ON-APPLE (the app-routes session, 2026-12-25)

*Common to these seven rows.* **The owner, 12-25 afternoon: our own transport is the point of an app.** A page that dials for itself (its own WebTransport, or its own HTTP/3 `fetch`) is held to what the web engine's network does, so an app around it costs an app and gives next to nothing: it is the baseline here, never a route recommended. The routes compared are those where our Rust holds the connection: (A) the page draws, frames cross a link; (B) the page keeps its controls, the app holds network, decoding and paint; (C) no web page. *This row.* No client of ours has crossed a network change on Apple's system; every such cell of the app's pages says *theory*. `docs/transport/evidence/apple-network-change.md` already takes the address away under a live connection on the macOS runners, with Safari. *Decides:* which of the three ways our own transport has on an iPhone: quinn reconnecting on the path monitor's word, quinn moving by a rebind, Apple's own `Network.framework` QUIC with `.handover`. Arms in that fixture, interleaved: the three, and Safari's page as the control if it runs unchanged. Read: when the path monitor speaks against the loss, whether the connection lives, whether every frame owed arrives exact, sent bytes for each byte needed. First, from Apple's documents and headers, what `.handover` needs (an entitlement, a server's support, the kind of interface) and whether a runner can show it at all: where it cannot, say so and do not run that arm. macOS is not iOS and a runner has no mobile network: name what carries over, by the shared framework, and what does not. The page with its outcomes and predictions pushed before the first counted run. *Checked by:* the monitor's word dropped on purpose.

### NATIVE-CHANGE-ON-APPLE-REVIEW

As §Reviews; also read the monitor's times against the interface's own, and argue what an iPhone could do that the runner cannot show.

### FEATURES-NATIVE-ROUTES (the app-routes session, 2026-12-25)

*Common to these seven rows.* **The owner, 12-25 afternoon: our own transport is the point of an app.** A page that dials for itself (its own WebTransport, or its own HTTP/3 `fetch`) is held to what the web engine's network does, so an app around it costs an app and gives next to nothing: it is the baseline here, never a route recommended. The routes compared are those where our Rust holds the connection: (A) the page draws, frames cross a link; (B) the page keeps its controls, the app holds network, decoding and paint; (C) no web page. *This row, reading only.* The owner wants to see which of the things we have and want each route supports. `features-by-route.md` crosses the **web engine's** needs with the routes; this page crosses the **product's features**. Rows, the reader's words first: what we have at the release's tip (opening a series, the four presets, stepping, scrolling, jumping, cine, contrast, zoom and pan, *Lossless*, the check of every frame, the AV1 view and the HTJ2K original, the cache of a visit, two slices side by side, the strip, full screen, the report, shared links, the WebSocket where UDP is blocked) and what we want (going on across a network change, a connection opened early or kept ready, moving, 0-RTT, the ordered list of wanted frames, memory that follows the device, the choice of network, frames kept on the phone between visits, a threaded or hardware decoder, computers). Columns: A, B, C with screens in Swift and Kotlin, C in Compose, C in React Native, C in Flutter, C all in Rust, C in Valdi; Android and iPhone apart where they differ. Each cell one of: works today (the trial or the file named); our Rust has it, not shown there; to write, with an estimate of lines and from what; needs something of the platform (named); not possible (its source). The Rust client is read, not assumed: PLAN-PARITY-RUST lists what its plan lacks. Close with what each route has to write to equal today's viewer, summed, and which wants only some routes can give.

### FEATURES-NATIVE-ROUTES-REVIEW

As §Reviews; also open twenty cells of "our Rust has it" in `client/native`, and run what its tests can show.

### VALDI-TRIAL (the app-routes session, 2026-12-25)

*Common to these seven rows.* **The owner, 12-25 afternoon: our own transport is the point of an app.** A page that dials for itself (its own WebTransport, or its own HTTP/3 `fetch`) is held to what the web engine's network does, so an app around it costs an app and gives next to nothing: it is the baseline here, never a route recommended. The routes compared are those where our Rust holds the connection: (A) the page draws, frames cross a link; (B) the page keeps its controls, the app holds network, decoding and paint; (C) no web page. *This row.* The smallest trial that `routes-wide-search.md` §7 specifies on `claude/valdi-our-view`, as corrected by its fix: our painter on a Metal layer and on a `SurfaceView` or `TextureView` inside a Valdi `<custom-view>`, one slider in Valdi's TypeScript, our Rust core behind it. *Decides:* whether Valdi stays beside React Native and Compose as a way to write the screens once. The checks are the Compose trial's: exact at the read-back, a drag moves the slice, leave and return, the threads a gesture crosses. What its build system asks of ours is part of the answer, in lines and minutes. If its build does not stand in CI within the row, end with what stopped it. Emulator and simulator: behaviour only.

### VALDI-TRIAL-REVIEW

As §Reviews; also look for the picture drawn by a copy rather than by our surface.

### UNDER-PAGE-PHONE-KIT (the app-routes session, 2026-12-25)

The trial of the paint under our page (`docs/native/evidence/paint-under-page.md`) builds for the x86_64 emulator only and proposes a phone run it cannot give. *Decides, on the phone:* | a step under the page, from the finger to the picture on the screen, stays within a refresh of the page's own paint | one small message a step costs the reader nothing seen, and form B stands on that point | ; | it is a refresh or more later | that delay is form B's price, stated beside form C |. *Build:* (1) an arm64-v8a APK in a CI artifact with `SHA256SUMS`, both arms in it (the app's paint under the page; the page's own paint). (2) Phone commands that build nothing on the machine that drives the phone (adb and the repository's Python only), rehearsed on the emulator. (3) How the time from gesture to present is read **in both arms, on one clock**, and what that reading leaves out; if the two arms cannot be read alike, say so and give the nearest pair that can. (4) **No server host:** the frames travel in the APK or are pushed by adb, for the question is the step and not the network. (5) The table, the counts, the interleaving and the void rule, pushed before the first counted row; a sitting's part of 15 minutes at most. *Checked by:* one rehearsal on the emulator with every command as written, and the trial's mutants still caught. Runs nothing on a phone. Fixtures: public ones only, named with their limits.

### UNDER-PAGE-PHONE-KIT-REVIEW

As §Reviews; also follow the phone commands word by word from an empty folder, and check that the two arms' times start and stop at the same events.
