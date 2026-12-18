# USAGE-ON-LIST-REVIEW findings (2026-12-18)

Blind review of PR 568 (`claude/usage-on-list` 736ea9977) against USAGE-ON-LIST's brief, on `claude/release-v0` b6b19c4e4.

## Verdict: no blocker; merged `--no-ff` at 0570f4a1b

* Option (a), as the brief prefers: `list.js` `usageChoices` reads the kept choice with `chosen`, the radios write it
  with `choosePreset`; `client/view/presets.js` unchanged, so `presetOf` and `?preset=` with its two aliases are as before.
  The presets' names and lines are read from `PRESETS`, not copied.
* Removed from the viewer: the select, its three style rules, `dataUsageOn`, and the imports only it used
  (`choosePreset`, `PRESETS`). No `#usage` left in `index.html` or `viewer.js`.
* The radios sit inside `#extras`; its other boxes' links are built by `withExtras`, which keeps only `strip`,
  `telemetry`, `overlay`, so the choice never leaks into a link (read, not run).
* `client/README.md` says a host of one series has no list, so there the setting is `?preset=` alone; glossary updated.

## Checks run here (*measured*)

* `list.test.mjs` passes; two mutants of `usageChoices` (kept ignored; nearby always chosen) each fail it.
* `series-check.mjs` passes on the branch (headless Chromium, 360×740 touch context, local `series-server --root` and
  `dev-server.py`, the 5-frame grey HTJ2K fixture series; nothing on a phone, a real link or a remote host).
  A mutant putting an empty `#usage` back into the viewer's page fails it ("the viewer still has a data usage setting").
* Merged tree: comment budget ok; link check 3 unresolved (the parent's); every line doc within 12 288 bytes; the
  client's node unit tests pass. The whole local gate stops at its prerequisite (no built WASM client in this container,
  and building it would install), so CI's gate on the merge push is the full gate.
* Not re-run: the author's files-fetched comparison (74 files both trees; `docs/queue/USAGE-ON-LIST/fetched.json`),
  read only.

## Changed at the merge

* m1: the merge put `docs/lines/release.md` at 12 447 bytes, over the line docs' 12 288 (both sides added a line;
  the same failure as ON-DEMAND-LIMITS-REVIEW m4). Fixed in the merge commit: PR 568 folded into the fixes' bullet
  as merged, the separate in-flight bullet dropped (12 262 bytes).

## Minor, not changed

* m2: the four radios have no `fieldset`/`legend`; the sentence before them labels them only visually.
