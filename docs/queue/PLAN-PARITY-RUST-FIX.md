state: done
started: 2026-12-25 14:21 UTC
heartbeat: 2026-12-25 14:29 UTC
by: V68yTig3
outputs: claude/plan-parity-rust-review, 5eac1b221, PR 882

## Resume

2026-12-25 14:23 UTC: 2026-12-25 14:23 UTC: line doc trimmed 5eac1b221 (size step green merged onto claude/plan-parity-rust); gate --quick --parts lab,native running, ingest/tools.sh building into scratch for the rig; next: rig+wire --expect, gate log, done
2026-12-25 14:23 UTC: 2026-12-25 14:23 UTC: (a) done dbef1ba88 on claude/plan-parity-rust-review (T8, §3, §4 row, §5, m1-m4, design line, line doc); (b) ruled out, every loss claim read; next: rig+wire --expect, gate, line-doc size step on merge onto claude/plan-parity-rust
2026-12-25 14:21 UTC: claimed. Next: the brief.

## Result

Done 2026-12-25: B1 and m1 to m4 closed on `claude/plan-parity-rust-review` `dbef1ba88`, `5eac1b221` (PR 882 into `claude/plan-parity-rust`), docs only.
B1, *read* at `2b7610d05`: T8 and §3's lost-link row corrected in place (they hold for a loss one dial mends, the rig's case).
§4 has a new row. The browser re-dials six times a second apart (`downloader.js` `resume`), then its controller asks the lost frames again a second later while it still wants them (`controller.js` `refused`). A failed dial in the Rust window ends the process (`view.rs` `redialling`, `window.rs` `on_thread`).
Price, *estimate*: about 8 lines in `redialling`, against the browser's 25 + 15 + 6. The total for reader-facing differences moves from about 50 to about 60; §5 and design.md's line say the same. The verdict's outcome is unchanged.
Plan (b), a rig case, is ruled out: every claim about a loss longer than one dial is labelled *read*.
m1: a preset change mid-session is named as not run (§2). m2: 23 against 19 of the 39 frames passed. m3: eviction shapes 5 of the 16 cases. m4: T6 holds for one jump only.
Not run here: the rig and wire `--expect`. `ingest/tools.sh` needs meson, which is absent, and nothing under `lab/` changed since the review's green run.
Gate `--quick --parts lab,native`: green on the second run. The first failed on a flaky timing assertion in `lab/phone/viewer_cells_test.py` (0.04999… ≥ 0.05). That test passes 5 of 5 alone and is not in this change; both logs are beside this file.
Link check: 3 unresolved in `docs/cloud-queue.md` and `docs/av1/queue.md`, the same at `da79093cf`. Line-doc size step green on the branch merged onto `claude/plan-parity-rust`. CI did not run.
For the owner: the Rust app closes when the network is gone for longer than one reconnect, as in a lift, where the browser keeps trying. About 8 lines would fix it. That is now on the page's price list.
