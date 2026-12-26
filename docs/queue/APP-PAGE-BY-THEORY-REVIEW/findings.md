# APP-PAGE-BY-THEORY-REVIEW: findings

Blind review (this session wrote none of it) of `claude/app-page-by-theory` `df27685b6`, draft PR 997 into
`claude/app-studies-gather` (tip `789a547ae`, unchanged since the branch was cut). Read only; nothing pushed to the reviewed branch.

## What was checked, by the brief

1. **Scope.** `git diff --stat 789a547ae df27685b6`: eight pages under `docs/` (`docs/app/README.md`, `decision.md`, five
   evidence pages, `docs/lines/app.md`), nothing else. No code changed.
2. **The core fault is real** (*read*): `lab/viewer-shell/android/.../Carrier.kt` at `63d2333c8` opens an OkHttp WebSocket to
   `ws://10.0.2.2:47100/` (l. 50, 131); `lab/viewer-shell/serve.sh` there starts `loopback-relay` on the host before
   `series-server --raw-quic` (l. 17, 21); `lab/app-client-cost/run.sh` at `4faf52b55` serves it (l. 34) and `adb reverse`s
   the relay's port (l. 36). The page-kept arm held no QUIC client, as the work says.
3. **No ratio of A3 or its twin stands as route A's cost** (`git grep` of 1.90, 1.98, 1.73, 1.71, 1.56, 1.21, 1.82, 2.03,
   "twice" over `docs/`). Every hit in `docs/app/` is scoped: `client-cost-emulated.md` §The arms, its verdict, §On a phone
   item 3 and its plain words; `decision.md` (3 places); `routes-compared.md`; `resources-by-route.md` §4 (and D2 there
   since 12-24); `routes-without-a-link.md`; the README's row "no: not a cost of route A". Hits outside `docs/app/` are other
   subjects (AV1 timings, sent bytes, a bundle's bytes).
4. **Viability words.** Each route's Android and iPhone word checked against its source: the baseline (`probe.md` n12;
   `features-by-route.md` §7 for 26.5 and the app scheme's origin; Lockdown Mode there), A, B (`under-page-whole.md`
   verdict: outcome A on both systems), each C toolkit (`compose-app.md`, `swift-app.md`, `ways-into-an-app.md` O40, O43,
   O46, O82; `engine-without-web-view.md`; `routes-wide-search.md` §7). Each has a source; m1 is a wrong link, not a missing
   source.
5. **Every result kept, what ran on the device, at its commit** (a subagent of this session read the code; I re-read rows
   162, 164, 170, 173): 15 of 18 rows match their code (e.g. 162: `Relay.kt` `System.loadLibrary("loopback_relay")` at
   `9eac7216b`, iOS links `-lloopback_relay` at `611e3e8e1`; 163: `switch-client` from `adb shell` at `773c7936c`; 168, 169:
   the relay an `adb shell` process, its PSS counted (`read.py` `NOT_COUNTED = {"series-server"}` at `93d36e816`); 173:
   `serve.sh` starts the relay on the runner at `ff017f008`). Rows 172, 178, 179 rest on the ledger's sitting A rows, which
   name a kit run and a branch tip rather than a run commit; their "what ran" matches `PHONE-SITTING-A-2026-12-25.md`.
   No row says our QUIC ran in the app where it ran on a host; no row leaves arms on two networks unsaid.
6. **Gaps** listed as 15 questions; **no verdict on building** (§The owner's choices asks, plain words: "Nothing is a verdict").
7. **Line doc**: `docs/lines/app.md` 12 251 bytes, under 12 288; the merge is a fast-forward of the base.

## Blockers

None.

## Minors (none blocks; for the gathering row)

* **m1.** README §C, all Rust: "a 200 ms flick 15 of 15" links `claude/rust-app-drag-fix`'s `rust-app.md`, where the 200 ms
  swipes are the ones that fall short (§The drag, 2). The 15 of 15 is `claude/rust-app-flick`'s (l. 377–379). Carried from
  the page at `789a547ae`; the link should name that branch.
* **m2.** Results row "ours notices a change on Apple's system": "under 0.1 s"; the source says the send failed "93–113 ms
  after the cut began" (`native-change-on-apple.md` l. 152). "About 0.1 s".
* **m3.** `page-kept-whole.md` §8's new scope note cites `run.sh` l. 23 at `ff017f008` for the relay behind `adb reverse`:
  l. 23 is the `serve` call, `adb reverse` is l. 24.
* **m4.** Results row of the lone frame: 14.3 ms is the server's `bbr-bound` arm, not plain `bbr`; the row links no page
  (`asked-frame-steps.md`, `link-total-cost.md`).
* **m5.** `client-cost-emulated.md` §The decision still frames the outcomes as the page kept's family cost; the verdict's
  scope note covers it, but a reader starting at the table meets the unscoped framing first. `resources-by-route.md`'s plain
  words (l. 11) likewise, with its own caveat nine lines down.

## Gate

`scripts/gate.sh --quick --no-browser --parts lab` on `df27685b6` (the merged tree: a fast-forward): GATE OK in 196 s; skipped by name: the fetch rate test (pydicom, numpy, FFmpeg absent), the link profile namespace test (no root); `--quick` skips the decoder rebuild and the absence checks; product and native parts and browsers not run (docs-only change). CI did not run. Log: `gate.log` beside this file.

Ready to merge: claude/app-page-by-theory, df27685b6.
