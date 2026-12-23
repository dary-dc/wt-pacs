state: done
started: 2026-12-23 05:52 UTC
heartbeat: 2026-12-23 05:57 UTC
by: XU8o1FQB
outputs: claude/fill-one-buffer cbf03fb32, PR 705 (draft)

## Resume

2026-12-23 05:56 UTC: 5cf828723: the test lab_lever_fill_one_buffer_reaches_a_sessions_fill, M4 and M5 fail it, default 174 / telemetry 180 / lab-levers 184 pass; next: line doc, gate --quick --no-browser, PR 705 body, done
2026-12-23 05:52 UTC: claimed. Next: the brief.

## Result

B1 fixed with a test only, no product change: `lab_lever_fill_one_buffer_reaches_a_sessions_fill` (server.rs, `lab-levers`)
builds the pipeline through `Sessions::pipeline` and reads one fill frame: the fill reader names 1 frame with the lever, 2 without.
It replaces the test that asserted only the `Sessions` field. Visibility: a `#[cfg(test)] pub(super) fill_stats` on the pipeline,
also used by the pipeline's own lever test (so no dead code in builds without `lab-levers`).
Mutated (measured, 4-vCPU cloud container; no time quoted): M4 (`Sessions::pipeline` drops the lever) and M5 (`onto` drops it)
each fail the new test (183 pass, 1 fail). Unmutated: default 174, `telemetry` 180, `lab-levers` 184 pass; comment budget ok.
`scripts/gate.sh --quick --no-browser` stops at its prerequisites (the WASM client not built; nothing installed): gate.log.
Line-doc size on the tree merged onto `claude/disk-fills-first`: codecs.md was 12 345 bytes, trimmed to 12 288.
Outputs: `claude/fill-one-buffer` at `cbf03fb32`, PR 705 (draft) body updated. Not merged; FILL-ONE-BUFFER-FIX-REVIEW next.
For the owner: the one-buffer switch could have been silently lost between the server's settings and the code that reads
from disk, and the lab runs would then have compared the old behaviour with itself and reported a false tie. A test now
fails if that link breaks, and it was checked by breaking the link on purpose.
