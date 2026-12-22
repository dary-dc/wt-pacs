state: done
started: 2026-12-22 00:09 UTC
heartbeat: 2026-12-22 00:17 UTC
by: xdnaXDnw
outputs: claude/switch-arms-fixes 90e692e50, PR 602; docs/queue/SWITCH-ARMS-ADVOCATES/page.md

## Resume

2026-12-22 00:14 UTC: Fix pushed claude/switch-arms-fixes ecd39bce5 (4 mutants killed). Next: gate --brief --log to ledger, page.md, PR, review row, done.
2026-12-22 00:12 UTC: Read §7 and PR 583's code; writing the three readings to docs/queue/SWITCH-ARMS-ADVOCATES/page.md; fixes planned on claude/switch-arms-fixes from claude/lab-tools: change options act only on a type change to a network; follow=failure's read not awaited.
2026-12-22 00:09 UTC: claimed. Next: the brief.

## Result

Done 2026-12-22. All three options were below their best form, each for a reason that is not its idea; each fixed on
`claude/switch-arms-fixes` `ecd39bce5` (line doc `90e692e50`), draft PR 602 into `claude/lab-tools`. Readings, read from code at
`41066cd87` (not run on a phone): `docs/queue/SWITCH-ARMS-ADVOCATES/page.md`.
* `change=redial`: acted on every `change` (estimate-only too) and `online`, closing live sessions (§7's "fired early"), and on
  `none`, dialling with no network then sleeping 1 s through the change to the new one. Now acts only when the type moves to a
  network; an unknown type (desktop Chromium, measured undefined in a worker) acts as before.
* `change=recycle`: the same gate; an estimate-only recycle could swallow Wi-Fi's return and leave the session on mobile.
* `follow=failure`: the read was awaited before the re-dial's sleep, so each failed dial paid `T` it exists to avoid; now not awaited.
Tests: 3 new, 4 mutants killed; 30 node tests and the comment budget pass. Not run: the gate's first step (no WASM build here,
`gate.log`), CI (none on this base), any phone. SWITCH-ARMS-FIXES-REVIEW appended; the phone sitting's build now includes PR 602.
Owner: the phone round of §7 waits on PR 602's review and its merge into `claude/lab-tools`.
