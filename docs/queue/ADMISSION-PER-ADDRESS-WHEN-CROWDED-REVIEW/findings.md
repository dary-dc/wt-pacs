# ADMISSION-PER-ADDRESS-WHEN-CROWDED-REVIEW: findings (2026-12-25)

Reviewed: PR 918, `claude/admission-when-crowded` at `d19eb0d86` into `claude/release-v0` at `f238db911` (the merge base:
the merged tree is the branch's). Blind: this session wrote none of the work.

## Rerun (measured, behaviour only)

* `cargo test -p series-server --lib` at `d19eb0d86`: 195 passed, 4 ignored (this container, loopback).
* Mutants of `admission.rs` `admit`'s `let crowded = …` (redone here): `true` (the parent's rule), `false`, and `>` for `>=`.
  Each fails the new server test `one_address_is_bounded_only_once_half_of_the_bound_in_all_is_taken` and the new unit test
  `under_half_of_the_bound_in_all_one_address_is_not_bounded` (`true`) or the crowded tests (`false`, `>`). The retry's test
  `half_of_either_bound_taken_is_crowded` is untouched by the diff and passes.
* Browser (the brief's check): headless Chromium 159.0.8154.112, 17 pages (tabs) from 127.0.0.1, each holding one WebTransport
  session, against the branch's and the parent's `series-server` (debug builds), arms in the order of `rows.jsonl`, two each:
  branch at the defaults 17/17 open; branch at `--max-sessions 32` (16 = half) 16 open, the 17th refused
  (`WebTransportError source=session`, server log "the admission bound is reached"); parent at the defaults and at 32, 16 open
  and the 17th refused. Script `probe17.cjs`, rows `rows.jsonl`, this folder. *Stand-in:* a bare page with the browser's
  WebTransport, not the product's viewer (its bundles need wasm-pack, not in this container); one address, loopback, no NAT.

## Blocker

**B1. CI's `deploy` job is red on `d19eb0d86`** (run 51845055835, job 160284476876, `pull_request` on PR 918): the step
"Through nginx, one reader's 17th WebSocket refused and another reader's first admitted" (`.github/workflows/gate.yml:253`)
printed `one reader: opened=16 refused=0; another reader: opened=1 refused=0; the first reader's 17th: opened=1 refused=0`
and exited 1. The change does what it says (an uncrowded server admits the 17th), and the step still expects the old
refusal. The step after it (telemetry, deploy README §Visit reports) did not run, so it is unread. The gate's jobs
(product, native, lab, parts, gate-passed) are green on that commit. The Result's "CI did not run" is wrong: it ran.

## Minor

* m1. The Result says CI did not run; it ran on the PR (gate green, deploy red).
* m2. `deploy/README.md:225`: "The 16 is shared by everyone behind one public address" now holds only once 128 are open;
  the sentence's next clause could say so.

## Simpler form

Looked for: removing the bound outright (option 2) is rejected in WIRE.md with a reason that holds against the code (the
retry is gated by `crowded()` and proves an address, it does not cap one). `admit` repeats `in_all >= max_sessions / 2`
from `crowded()`; one helper for the in-all half would make the shared threshold one expression (nit, no fix row).
