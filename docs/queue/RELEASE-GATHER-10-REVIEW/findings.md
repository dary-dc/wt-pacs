# RELEASE-GATHER-10-REVIEW: findings

Blind review of `claude/release-gather-10` `8d193d9c8` (draft PR 912 into `claude/release-v0`), base `claude/release-gather-9`
`1e306505f`. Reviewer wrote none of the work. 2026-12-25.

## Checked

* **Each merge against its parents.** 092512274 = `1e306505f` + #894 `1fd30a51b`; 203db07f1 = that + #895 `32f265844`;
  d7b998799 = that + #887 `334b563c9`. Each second parent is the commit its review passed (UNCALLED-CODE-REVIEW,
  SIMPLIFY-NOW-REST-REVIEW, BROWSER-NOTICE-REVIEW "ready to merge: claude/browser-notice, 334b563c9"). `git merge-tree` of each
  pair: the recorded tree differs from the automatic merge only in the files that conflict (controller.js and client.md; client.md;
  telemetry.js and client.md). Resolutions read: `valueAt` dropped (nothing in `client/` or `lab/` calls it) and the release's
  `ledger()` comment kept; `browserOf` keeps the release's iOS `Version/`-first order and its two comments, `deviceOf` keeps its
  doc comment, its `mobile` test is equivalent to both sides' (an iPhone or iPad is `system === "ios"`).
* **Commits after the merges.** m1 (`b5f065a62`, screen.js one condition, three test agents, README), settings owners
  (`ebae9c7d1`), line docs, the link fix (`8d193d9c8`, docs only). Nothing outside the brief.
* **m1 rerun and mutated** (Node, this container): screen.test.mjs green on the tip; red with the new condition removed and with
  `!` dropped. The iOS agents in the test are the ones in `lab/viewer-shell/channels/runs/51738658861/ios-iOS-18-6.json` and
  `ios-iOS-26-2.json` (no `Safari/`): the measured claim is what the rows say.
* **Red without the change, #887:** its screen.test.mjs on d7b998799's first parent's screen.js and telemetry.js fails (no
  `noticeOf`); a mutant that returns null always and one that drops the iPad-as-iOS rule are red (screen and telemetry tests).
* **Settings guard** (`scripts/unset_settings.sh`) green on the tip; red with `networkChange`'s row removed and with
  `decoderWorker`'s page pointed to a missing file. The seven removed settings are absent from `client/`, `server/`, `lab/` code
  (`decodeFirst` survives only as a function parameter, not a setting); the four kept are named in the pages that own them.
* **PR 839 absent:** no `ask-depth-by-link.md`, no `function askDepth`, no "set by the link"; the `askDepth: 4` lab setting and
  its comment are the release's own (`9c7399ff8`). **`--hold-sessions` present:** `lab_levers.rs`, `main.rs`'s parse, the
  server's test (`server.rs` near 2309), the absence check.
* **Tests by hand:** 30 client `*.test.mjs` suites green, comment budget ok, every line doc within 12 288 bytes. Server tests not
  run here (CI ran them).
* **CI:** run 51833852289 (`gate`, pull_request) on `8d193d9c8`: product, lab, native, deploy, parts, gate-passed all success.
* **Scratch merge** onto `claude/release-v0` `9c7399ff8`: clean, line docs within size.
* **Simpler form:** m1 is one condition on the agent the app already sends; none simpler found.

## Minors (none blocks)

* **m1** (theory): a Mac app in WKWebView sends a Mac agent with no `Safari/`, so `browserOf` says `other` and the notice
  "Made for Chrome…" would show inside it. No computer app exists yet (`docs/app/evidence/app-on-computers.md`, provisional:
  computers wait); for whoever builds one.
* **m2** (doc wording): `docs/what-the-product-runs.md` row n1, a product row, still names `client/paint/painter.js`, now in
  `lab/painter/`; the link fix annotates it instead of dropping it from a list of product files.

ready to merge: claude/release-gather-10, 8d193d9c8
