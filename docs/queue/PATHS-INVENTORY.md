state: done
started: 2026-12-21 20:14 UTC
heartbeat: 2026-12-21 20:20 UTC
by: yF3WjDSB
outputs: claude/paths-inventory d4f389a3e, PR 595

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

done: `docs/paths-inventory.md` on `claude/paths-inventory` d4f389a3e, draft PR 595 into `claude/release-v0`. It is read from the code at `aa8e4958e` by text search. Nothing was run, removed or decided.
- 38 places: 15 client, 11 server, 10 deploy, 1 common. For each: the paths, the default, the users (product, lab, tests), the evidence linked, what removing the others deletes, and what decides it. The owner's keeps are marked decided with their sources.
- Cross-origin isolation: the guard's stated reason is stale. The product's cine runs on the `timeout` clock, and no caller outside the tests uses the `wait` source. Pixels have been transferred since 12-03, and the shipped decoders are single-thread. Isolation is still needed for the lab's arms (`pixels: "shared"`, `wait`, `simd-mt`), for the contract and paint checks, and for a 5 us timer instead of 100 us (W3C hr-time, quoted).
- Proposed to settle first: the guard's reason (after the transfer-or-shared choice); the four unused clock sources; the server levers with no user (`--hold-sessions`, `--reply-repeated-initial`, `--fill-resumes-after-asks`, `bbr-bound`); the one-value switches (`--opening-ask`, `?view=`, `VIEWS`, the per-frame wire buffers); the unused build paths (`Containerfile.prebuilt`, `build-arm64.sh`).
- Found, not changed: four stale doc lines. `client/README.md` has the `pixels` setting inverted. `transport/design.md` names `cubic-restart` as the default where the code has `bbr`. `client/design.md` mentions a "ring of slots" lab setting that does not exist. `CLIENTS.md` lists a lab user of the race that does not exist.
- Gate not run: docs only, no code changed.
In plain words: the product has many places where two or more ways to do the same job sit side by side. The page lists them all and names what would settle each. Its first finding is that the page still demands a security mode for a reason the code no longer has.
Owner: settle the short list after PATHS-INVENTORY-REVIEW. First, the transfer-or-shared choice for frame memory, which decides whether isolation stays.
