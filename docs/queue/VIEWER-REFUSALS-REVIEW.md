state: done
started: 2026-12-09 10:41 UTC
heartbeat: 2026-12-09 10:49 UTC
by: GxckmLpJ
outputs: findings in this file; raw runs in docs/queue/VIEWER-REFUSALS-REVIEW/; claude/viewer-refusals read at 5960c0173, not changed; nothing merged, no PR
## Resume
2026-12-09 10:41 UTC: claimed. Next: worktree of claude/viewer-refusals at 5960c0173; diff bd367a682 against 5ae01d87e; refusal strings and order before and after; awaits' order; the viewer check on a dialling link and on ?fill=0.
2026-12-09 10:37 UTC: read bd367a682 against 5ae01d87e: the six refusal strings of viewer.js identical, the awaits' sequence identical (diffed), comment budget ok. Building prerequisites (wasm-pack, OpenJPH, ingest/tools.sh, nginx, .venv) for the viewer check on ?fill=0 and a dialling link end to end (lab/page-open/list-click.mjs's rig). If stalled: worktree of origin/claude/viewer-refusals; README §Prerequisites; then node client/viewer/crafted.mjs, bash client/viewer/run_check.sh, NODE_PATH=$(npm root -g) PYTHON=.venv/bin/python RTTS=40 node lab/page-open/list-click.mjs 1.
2026-12-09 10:49 UTC: done. crafted.mjs, run_check.sh and the dialling link (list-click's rig, patched locally) run on the change, the rig also on the parent; two mutants. No blocker.

## Result

**No blocker.** `claude/viewer-refusals` at `5960c0173` (the change `bd367a682` against `5ae01d87e`) is ready for API-V0-GATHER-EARLY.

* **Refusal strings and their order** (read): the six `refused:` strings of `viewer.js` are byte-identical before and after
  (`grep` of both trees). The order is the same: head.js's (series name, lab parameter, client) first, then the view, then
  window v0 without the fill, then the dialling link's fields (`dialOf`'s throws, caught as before), then the delivery's. Who
  hears a refusal is unchanged: head.js's never reach a lab harness (`hooks` was `undefined` then, `refuse(e.message)` now);
  the page's own and the delivery's go to `hooks?.report`. `lab.transport` was head.js's transport and `lab.pinned`
  `Boolean(levers.transport)`; they are now `headTransport` and `levers.transport`, at every use (`levers` is always an
  object: head.js resolves `{ opts: {} }` or `levers(q)`, so `levers.hooks` cannot throw).
* **Awaits** (read): the sequence of `await`s in the two files, diffed, is identical; `keepAhead` is now computed before the
  first await, a pure read of the URL. `View.boot()` still runs after the refusals.
* **Measured, this container (headless Chromium, SwiftShader; fixtures: crafted.mjs's two-frame stand-in host; the gate's
  3-frame 16-bit grey series; list-click's synthetic 24-frame 512x512 12-bit set, exact HTJ2K and its AV1 view Q 8 G 8,
  through the product's ingest, one `--root` server behind the deploy's nginx template, 40 ms RTT relay)**:
  `crafted.mjs` green on the change (10 refused, 3 unknown clients, 6 page refusals in order, `?client=ws`);
  `run_check.sh` green on the change, both `--fill 0` arms (ts, wasm), the strip's `--fill 0` and `--window v0` arms, tabs,
  level, finger and series checks. **The dialling link end to end**: 2 rounds on the change and then 2 on the parent (not
  interleaved; no timing claim): every dialling visit painted 24 frames with its dial issued before the metadata landed,
  connect minus metadata -44 and -46 ms on the change, -38 and -46 on the parent; the stale dialling link refused by name
  on both. The opening's overlap is kept.
* **Mutants (mine)**: M2, the transport file ignored as if pinned (`headTransport ? undefined`): `series-check.mjs` fails
  (the restart not followed). M1, the page's own refusals no longer reported to the harness (`refuse(e.message)` in the
  `dialChecked` catch): **survives** `level-check`, `series-check` and `crafted.mjs`.
* **Minor m1 (coverage, pre-existing)**: nothing the gate runs checks that a page refusal reaches a lab harness's
  `report({ error })` (M1 survives; the parent had the same uncovered line). A follow-up could add one case to crafted.mjs
  on its lab-serving host (`?check=1&view=page`, the report heard). Not a blocker: no behaviour changed.
* **Minor m2 (lab rig, pre-existing, not this branch's)**: `lab/page-open/list-click.mjs` no longer runs as committed: the
  nginx template's `${HTTP_LISTEN}` and `${WEBSOCKET}` are not substituted (nginx exits, `ERR_CONNECTION_CLOSED`), and its
  claim that a dialling link never reads the view's transport file is false on the parent too (head.js fetches it for
  `checkDial`). The local patch used here is `list-click-local.diff`; the rig's fix and its claim belong to a lab row.
* **Nit**: VIEWER-REFUSALS's `order-*.txt` end with "crafted links: 1 failing" (the WebSocket bundle unbuilt then; green here
  and in its gate log once built), while its result reads them as green.
* **Not run**: the gate whole (the brief asks for the refusals, the awaits and the viewer check; the author's gate log at
  `5960c0173` is OK, 971 s); Firefox and the cross-codec arm (no GL display, no DICOM bundles).

## For the owner, in plain words

VIEWER-REFUSALS rewrote how the page says no to a link it cannot honour: one function lists the checks in order and throws
the first problem, one function shows it and stops. I checked that nothing a user sees changed: every refusal message is the
same text, they fire in the same order, and the page waits on the same things in the same order, so it still opens as
early as before. I ran the viewer's checks on the change (on demand with `?fill=0`, the fill, two tabs, several series) and,
end to end, a dialling link, the kind that starts the connection before the series' description arrives: it still connects
about 40 ms before the description lands and paints all 24 frames, as on the parent. Two things are worth a later row, both
older than this change: no test checks that a refusal is reported to a lab harness, and the lab rig that times the
dialling link has drifted from the web server's template and no longer runs as committed. Nothing for you to decide; the
branch can be gathered.
