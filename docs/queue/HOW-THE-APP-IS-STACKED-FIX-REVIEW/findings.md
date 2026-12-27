# HOW-THE-APP-IS-STACKED-FIX-REVIEW: findings

Blind review, 2026-12-27, of `claude/how-the-app-is-stacked` at `c5d3ea7e0` (PR 1016, into `claude/app-docs-gather` at
`863b412e6`, unchanged since the first review) against `docs/queue/HOW-THE-APP-IS-STACKED-REVIEW/findings.md` and the
fix's plan. This session wrote none of the work. Read, not run.

**Fixtures and their limits.** Documents only. The diff `5b6a61451..c5d3ea7e0` read word by word. [wt] read at
`37119c864`, [srn] at `4882f9218`, [pow] at `0daf67277`, `docs/app/evidence/port-to-worker.md` and `docs/app/README.md`
at the branch's tip. The eight new sources re-opened 2026-12-27 UTC (Apple's through their documentation JSON, the rest
as HTML stripped to text by a script). Nothing timed or measured.

## Closed

* **B1.** "renderer" is gone as the web view's process: page and glossary say **the web view's process** (WebKit's
  *web content process*); the one "renderers" left (§4 (a)) is labelled as Chromium's word for Cefrium's processes.
  *relay* is gone; the glossary's **QUIC part** is used and pointed to. *shell* is the glossary's **app shell**, with a
  *plain* one said as Kotlin or Swift alone. Glossary: one row renamed, no new collision found
  (`git grep renderer docs/glossary.md`: the status line's only).
* **B2.** Drawing (a) now has the app's process (screens, the engine as a library: its API) apart from the engine's
  process(es) holding the page; Cefrium's "renderers as Android services" matches [wt] §3.2 l.147 (its source C2:
  "Multi-process with renderer running as an Android `Service`"); the others *not read*; what the app reaches stated,
  labelled *theory*. Q6 unchanged.
* **M1.** [wt] at `37119c864`, [srn] at `4882f9218` in the text and link targets. Each new [wt] claim holds there:
  Chromium 158, CEF branch 8127, Min API 29, pre-1.0, WebTransport and its hashes not documented by Cefrium (§3.2);
  the modules Hermes runs, by file (§4, l.172–178); Hermes' "early preview" without SIMD (§The answer, §3.1);
  `JavaScriptEngine` in the WebView's process and Node.js a packer (§3.1, §3.3). [srn] §1 ("used by default",
  "JavaScript thread") and §2 (`ProxyConfig`, the patch for a scheme on iOS, the WebSocket only) hold. No ledger
  citation and no "still to land" remain.
* **M2.** Every term the findings list has its clause at first use, and §9 gains them. New quotes hold word for word
  (case of a first letter aside): A5 UIScene, A6 BrowserEngineKit and `BEWebContentProcess`, A7 Network, A8 Metal, G1
  (both cached-process quotes), G6, G7, M3, W1 (both). The iPhone's main-thread mechanism is labelled *theory* and
  matches `port-to-worker.md` §Predictions; its scope (iOS 18.6 to 26.5 simulators, behaviour only) matches README l.176.
* **m1–m7** handled as given: *measured* in the legend; G1 quoted from its cached-process passage; iOS's "UI thread"
  dropped (now "Android's pages", G2); route 0's nested decoders and pixel ports as [pow] §0 draws them; A's survival
  rules and the system's news in §7 and §8 as [pow] l.309, l.312 count them; D's finger reaches the network; the
  wording fixed and the labels renumbered (G4 filled).
* **Nothing else changed:** every hunk of the diff traces to one of the above. Commits authored and committed as
  `CLAUDE.md` names, no trailer.

## Checks

On a scratch merge onto `claude/app-docs-gather` (`863b412e6`): no conflict; `check_links.py` 4 unresolved, the base's 4;
every line doc within 12 288 bytes (`docs/lines/app.md` 12 284); `comment_budget.sh` ok. `scripts/gate.sh` not run in
full (documents only); CI did not run.

## Minors (wording only, for the gathering row; no fix row)

* **n1.** §7 B's drawing labels the native side "carrier (Kotlin/Swift)" with no clause, and the glossary's *carrier*
  is how a submission package travels from the PCS to the PACS. Pre-existing (the first review missed it); [pow] uses
  the word the same way. Say "the Kotlin or Swift side that passes the messages" or explain it once.
* **n2.** Route 0's new label names HTJ2K and dav1d without a clause (both are in the glossary's rows, not defined as
  words); "upstream Chromium" (§4 (a)) assumes the word *upstream*.

## Verdict

ready to merge: claude/how-the-app-is-stacked, c5d3ea7e0. B1, B2, M1, M2 closed; m1–m7 handled; no blocker. Not merged.
