# IPHONE-SHELL-RELAY-KEY-REVIEW: findings (2026-12-28, blind)

Reviewed: `claude/iphone-shell-relay-key` at `e27b70968e` (PR 1095) against its base `claude/app-routes-joined-2` at
`9997bf093` and the brief. No blocker. **Ready to merge: `claude/iphone-shell-relay-key`, `e27b70968e`.**

## Rerun (*measured*, behaviour only)

Workflow `iphone-shell-relay-key-review.yml` on `claude/iphone-shell-relay-key-review` at `74574297d3`, run 52323576707:
the fix row's three cells unchanged, plus `mutant-script` (`named-link.sh` launches the shell with `--relay-key ""`)
and `all-links` (`ARMS="buffer buffer-slots scheme ws" ROUNDS=1`, then the script's own two slow-buffer visits). Each cell
on its own macOS runner, Xcode 27.3, the iOS 27.2 simulator; fixture `dbts_a1` (56 frames, HTJ2K); one visit per link,
no time quoted. Rows: [`run-52323576707/`](run-52323576707/).

| cell | the relay's log | the visit |
| --- | --- | --- |
| before (the base's shell) | 6 × `403 Forbidden` | "the app's scheme answered 502", nothing received |
| after | no refusal | check-scheme 56 of 56 exact |
| mutant (key dropped in `Carrier.relay`) | 6 × `403 Forbidden` | as before |
| mutant-script (empty key from the script) | 6 × `403 Forbidden` | as before |
| all-links | no 403 in 18 sessions | check: buffer 56, buffer-slots 56, ws 56 of 56 exact; scheme 50 of 50 exact at its 300 s deadline (m2); the four load visits ran; slow buffer 56, its built-in mutant 0 as designed |

The fix row's claims hold: refused before, exact after, the mutant refused. Its untested claims (the named buffer's
dial and the `ws` transport file) now hold on one visit each.

## Read, not run

* Nothing outside the brief changed: three lines of the iOS shell, two of `named-link.sh`, the row's workflow, its rows,
  one evidence section and the line doc.
* `run.sh`, `gone.sh` and `lean.sh` launch the shell with no `--relay-key` and no `--link`: their page reads the keyed
  address `serve.sh` writes, the shell's dial becomes `?key=&key=<key>`, and the relay accepts any `key=` field
  (`lab/loopback-relay/src/lib.rs:150`). Not broken by this change; not run here.
* Gate on a scratch merge into the base (`d12a3d8577`, local): line docs within 12 288 bytes, comment budget ok, links 3
  unresolved as on the base; `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no WASM client build in
  this container). CI's gate does not run on a PR into this base.
* Simpler form looked for: the shell could take the key from the site's transport file it already rewrites, with no
  script change; not simpler by enough to ask for (the file is read per request, `Carrier.relay` is fixed at launch, and
  a launch argument is how the scripts pass the shell's other values).

## Minors (no fix row)

* **m1.** Both workflows' `refused:` counts `WebSocket upgrade`, which also matches a handshake not finished: all-links
  printed `refused: 1` for session 3's `Handshake not finished`, no 403. The fix row's counts were all 403s (its logs).
  A one-off lab workflow; nothing to do.
* **m2.** all-links' first visit (scheme) stopped at 50 of 56 at its deadline, its sessions reset and redialled with the
  key: the short stop `docs/app/evidence/scheme-check-stops-short.md` already reads on a loaded runner, not this change
  (after's scheme visit was 56 of 56). One visit; not a claim.
