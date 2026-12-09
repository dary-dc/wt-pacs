# VIEWER-REFUSALS

state: done
started: 2026-12-09 08:37 UTC
heartbeat: 2026-12-09 09:08 UTC
by: 7upZtBHq
outputs: claude/viewer-refusals at 5960c0173 from claude/release-v0 5ae01d87e: bd367a682 (viewer.js), 254d693c8 (crafted.mjs, the order check), 5960c0173 (docs/lines/client.md); gate log docs/queue/VIEWER-REFUSALS/gate-5960c0173.txt; no PR (the brief names none), not merged
## Resume
2026-12-09 08:37 UTC: claimed. Next: branch claude/viewer-refusals from origin/claude/release-v0; read client/viewer/viewer.js 44-64 and the viewer check, crafted.mjs.
2026-12-09 08:42 UTC: pushed claude/viewer-refusals: bd367a682 the refusals in one place (refuse, dialChecked, levers and headTransport named); 254d693c8 crafted.mjs checks six links' refusal words and order, green on the parent and on the change. Mutants m1 (view and window checks swapped) and m2 (dial link checked before the window) each fail one case. Next: m3 (head's refusal not shown), the gate whole, the line doc, done.
2026-12-09 08:44 UTC: m3 (head's refusal not caught by refuse) fails 14 cases; all three mutants killed, the tree restored. Next: scripts/gate.sh whole on 254d693c8 (running, log to be pushed under docs/queue/VIEWER-REFUSALS/), then the line doc and done. If stalled: cd a worktree of claude/viewer-refusals; scripts/gate.sh.
2026-12-09 08:47 UTC: line doc pushed (5960c0173). The gate's first try stopped at its prerequisites (no WASM client in this container); installing README §Prerequisites (wasm32 target, wasm-pack 0.15.0, cargo-audit 0.23.0, vendor, .venv, meson, dockerd), then scripts/gate.sh whole.
2026-12-09 08:57 UTC: prerequisites in (wasm-pack 0.15.0, cargo-audit 0.23.0, vendor, .venv, meson 1.9.1, the WASM client, dockerd); PYTHON=.venv/bin/python scripts/gate.sh running on 5960c0173, past the client's unit tests and the contract, at the viewer's page check.
2026-12-09 09:08 UTC: done. Gate whole OK on 5960c0173 (971 s, skips named in the log). Next: VIEWER-REFUSALS-REVIEW (a session that wrote none of it).

## Result

* **What changed** (`client/viewer/viewer.js`, one commit): the object `lab` that mixed the lab's levers, head.js's transport, a
  derived `pinned` and the page's refusal is gone. `levers` and `headTransport` are named on their own; `dialChecked(transport)`
  returns the link's dial or throws the first of the page's own refusals (the view, then window v0 without the fill, then the
  dialling link's fields); `refuse(why, hooks)` is the one place that shows a refusal, tells a lab harness and stops, used for
  head.js's refusals, the page's own and the delivery's. `pinned` became `levers.transport` at its one use. 29 lines in, 27 out.
* **No behaviour change, no await moved**: the same two awaits (head.js's promises, then the dial) in the same places.
* **Test** (`client/viewer/crafted.mjs`, headless Chromium, the product's host without lab/): six links whose status line must be
  exactly `error: <refusal>`, two of them with two refusals at once to pin the order (view before window, window before the
  dialling link) and one with the series' name before the view. Green on the parent 5ae01d87e and on the change, the same words
  (`order-parent-5ae01d87e.txt`, `order-change-bd367a682.txt`). Mutants, each run: m1 view and window checks swapped, 1 case fails;
  m2 the dialling link checked before the window, 1 fails; m3 head.js's refusal not routed through `refuse`, 14 fail.
* **Fixtures and limits**: crafted.mjs's own two-frame stand-in host (no real series, nothing dialled); Chromium only, headless,
  SwiftShader. The gate's viewer check ran on the grey series with `--window v0` and `--fill 0` arms green; its cross-codec arm and
  Firefox were skipped (need the DICOM ingest's bundles and a GL display), as were the other named skips. Nothing timed: the brief
  asks for no behaviour change and no await moved, so the boot stamps were not re-measured (theory: nothing on the opening path
  changed order).

## For the owner, in plain words

When the page opens, it may refuse a link it cannot honour: a malformed series name, a lab parameter on the product's host, an
unknown transport client, `?view=page`, `?window=v0` with `?fill=0`, or a half-written dialling link. Before, those checks wrote
into a shared `lab` object (`lab.refused = ...`), each guarded by `if (!lab.refused && ...)`, with a `try` around the dial and a
separate block that finally showed the error. Now there is one function, `dialChecked`, that reads like the list above and throws
the first problem, and one function, `refuse`, that puts it on the status line and stops the page; the delivery's refusal uses the
same `refuse`. The lab's settings are called `levers` and the transport head.js chose `headTransport`, so a reader sees which is
which. Nothing the user sees changed: the same messages, in the same order, which a new check now pins, and the page still dials
as early as before. Nothing for you to decide.
