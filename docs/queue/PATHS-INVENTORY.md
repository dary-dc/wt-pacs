state: started
started: 2026-12-21 20:14 UTC
heartbeat: 2026-12-21 20:17 UTC
by: yF3WjDSB
outputs: (none yet)

## Plan

Decided by the brief: an inventory only, at `claude/release-v0`'s tip; nothing removed, nothing decided for the owner.
1. Find every place: grep `client/`, `server/`, `deploy/`, `common/` for query params (URLSearchParams, `?`), env vars,
   cargo features and cfg, build scripts' variants, option objects with alternates (`pixels:`, clock sources, decoder
   and transport choices), settings read once with one value.
2. For each: paths, default, users (product, lab, tests: grep `lab/` and tests for the switch), evidence linked from
   `docs/`, what removing the others deletes (files, lines), what decides it.
3. Standing decisions marked decided, traced to `docs/lines/coordination.md` and the queue amendments (WASM kept in prod
   12-11; both window modes 12-09).
4. Cross-origin isolation: `client/transport/consumer.js`'s guard and its reason against what the code uses now
   (SharedArrayBuffer, Atomics, measureUserAgentSpecificMemory, wasm threads).
5. Write `docs/paths-inventory.md`: one row per place, then the short list to settle first. Checked by re-grepping each
   switch name for users. Push after each section.

## Resume

2026-12-21 20:17 UTC: 21:05: client, server, deploy, common surveyed; next: spot-check, write docs/paths-inventory.md
2026-12-21 20:15 UTC: 20:35: plan pushed; surveying client/ (me) and server/, deploy/+common/ (subagents). Next: write docs/paths-inventory.md on claude/paths-inventory.
2026-12-21 20:14 UTC: claimed. Next: the brief.

## Result
