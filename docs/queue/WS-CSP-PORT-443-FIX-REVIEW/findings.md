# WS-CSP-PORT-443-FIX-REVIEW: findings

Blind (§Reviews), on `claude/ws-csp-port-443` `bb5fe414a` (draft PR 791 into `claude/release-v0`), 2026-12-24, against
WS-CSP-PORT-443-FIX's brief and B1 of `docs/queue/WS-CSP-PORT-443-REVIEW/findings.md`.

## Checked

* **B1 closed.** `4ca0abf5b` adds one `check` to `deploy/server_start_test.sh`, beside the `compose.host.yml` server check:
  web's service carries `WS_URL: "${WS_URL:-}"`. Passes on `bb5fe414a` (measured, this container).
* **Mutants of `deploy/compose.host.yml`** (measured), each killed, the file restored after each (0 FAIL):
  M1 web's `WS_URL` line deleted (the brief's): 1 FAIL. M2 (mine) web's `WS_URL: ""`: 1 FAIL. M3 (mine) the line moved
  from web to the `exact` service: 1 FAIL (so the check is scoped to web, not to the file).
* **Nothing else changed.** `11ca8b7fa..4ca0abf5b`: `deploy/server_start_test.sh` +1 line, `deploy/README.md` one clause (m1:
  "(a name: an IPv6 literal is refused)"). The merge `bb5fe414a` (`--no-ff`, parents `4ca0abf5b`, `8d8f81d40`) resolves a
  conflict in `docs/lines/release.md` only: release-v0's side kept (the two items it had removed stay removed), PR 791's line
  added, and other lines' wording shortened to fit (m2). No code file differs from `11ca8b7fa` + `4ca0abf5b` against release-v0.
* **Merged tree**: `claude/release-v0` is still `8d8f81d40`, a parent of `bb5fe414a`, so the merge is the branch's tree.
  Run there and passing: every `deploy/*_test.sh` (7), `agent_test.py`, `compose_test.py`, `visit_kept_test.py`, the comment
  budget, the line-doc size (every `docs/lines/*.md` within 12 288; `release.md` 12 285). `gate.sh --quick --brief` stops at
  the WASM client's prerequisite (no `client/transport/wasm/pkg`; nothing installed): log `gate.log` here. Not run: client
  bundles, type-check, browser steps. CI: no check run on `bb5fe414a` (no gate on this branch name).

## Blockers

None.

## Minor (wording only; no fix row, per §Rules of this file)

* **m3.** The trim in `docs/lines/release.md` turns "whether T3 moves to the Rust writer is open" into "T3 on the Rust writer
  is open", which reads as T3 being written there and open; the question was whether it moves.

ready to merge: claude/ws-csp-port-443, bb5fe414a
