state: done
started: 2026-12-22 13:55 UTC
heartbeat: 2026-12-22 14:45 UTC
by: XHh2uu2J
outputs: claude/release-gather-studies 55da266aa, draft PR 624 into claude/release-gather-product

## Resume

2026-12-22 14:26 UTC: 2026-12-22 14:26 UTC: waiting on CI gate at 55da266aa (PR 624); next: on green, done; on red, fix and push
2026-12-22 14:16 UTC: 2026-12-22 14:16 UTC: CI gate red at 502de48dd on check_personal_paths (one-run workflows, rootless env.txt); left out at 55da266aa, docs point at the commits; next: wait CI gate, then done
2026-12-22 14:04 UTC: 2026-12-22 14:04 UTC: draft PR 624 open at 502de48dd; local gate cannot run (no built WASM transport); next: wait CI gate on 502de48dd, then done
2026-12-22 14:03 UTC: 2026-12-22 14:03 UTC: line docs rewritten at 8da10a37f (PR number placeholder #NNN); next: gate --brief, draft PR into claude/release-gather-product, replace #NNN
2026-12-22 14:01 UTC: 2026-12-22 14:01 UTC: every PR of the brief merged at f09556301 but 603 (left out: server/src lab_get); next: line docs rewritten under 12 288 bytes, check server/src client ingest diff, gate --brief, draft PR into claude/release-gather-product
2026-12-22 13:58 UTC: 2026-12-22 13:58 UTC: 547f947ea holds 601..598 of the brief; PR 603 left out (it adds server/src lab_get.rs and three optional deps, outside the brief's server/src exception); next: merge 607 onward, trim line docs, gate, PR
2026-12-22 13:57 UTC: 2026-12-22 13:57 UTC: claude/release-gather-studies a7b82fb39 holds 601 614 602 615 617 606 600 599 (conflicts kept both sides); next: merge 597 onward from the brief's list, then trim docs/lines/transport.md under 12 288 bytes, gate, PR
2026-12-22 13:56 UTC: 2026-12-22 13:56 UTC: commits read (602 at ecd39bce5 its review's code commit; 615 33756f7cc, 617 183f9c832, 606 23048eb7b, 599 16d3d984f, 598 b32a2cc05, 608 110ba2809, 616 8d6648d3d from their reviews; all passed); next: branch claude/release-gather-studies from origin/claude/release-gather-product 822bfd511, merge --no-ff in the brief's order
2026-12-22 13:55 UTC: claimed. Next: the brief.

## Result

Done. `claude/release-gather-studies` `55da266aa` is over `claude/release-gather-product` `822bfd511`, as draft PR 624. CI's gate run 51079709247 is green. The local gate could not run: this container has no built WASM transport client.
Merged `--no-ff`, each at its reviewed commit: 601, 614, 602 (`ecd39bce5`, its review's code commit), 615, 617, 606, 600, 599, 597, 595, 598, 607, 608, 610, 611, 612, 613, 616 and 618.
Left out: PR 603 (`3f1c108eb`, reviewed, no blocker). It adds a lab-only HTTP/3 GET path to `server/src` (`lab_get.rs` and three optional dependencies), which the brief does not allow here. Also left out, as the brief says: PR 605.
Kept only at their reviewed commits, with each document pointing there: six one-run workflows, and the rootless run's two `env.txt` files (they name the runner's checkout path, which the gate's personal-path check refuses).
Conflicts: both sides were kept in documents. `migration-mechanics.md` §5's note takes 599's redo and carries 600's pin correction. `lab/switch-client/` was merged three-way from 585's `3687932f5` (the harness's Path plus make-before-break); `cargo test -p switch-client` passes 24 of 24.
Changes to `client/` over #623: only the lab options of 583 and 602, plus four stale doc lines that 595 corrected in `client/README.md`. `server/src` and `ingest/` are unchanged.
The line docs (transport, native, client, release) are rewritten under 12 288 bytes; the longer text stays at `f09556301`.
For the owner: this PR holds every study and lab tool reviewed on 12-22, ready for one reading after #623. The one thing missing is the HTJ2K-under-loss protocol (PR 603), because it changes server code. Decide whether it joins the product's gather or waits.
