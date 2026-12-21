state: done
started: 2026-12-21 22:38 UTC
heartbeat: 2026-12-21 22:45 UTC
by: 9irDKRCk
outputs: claude/paths-inventory a9eb6ca0e, PR 595 (draft)

## Resume

2026-12-21 22:43 UTC: steps 1-4 pushed be1c0faa8; next: line doc, PR 595 body note, gate --quick, done
2026-12-21 22:41 UTC: steps 1 and 4 pushed f9801d684; next: step 2 §Proposals in docs/paths-inventory.md, step 3 groups replacing §Proposed for settling first
2026-12-21 22:40 UTC: step 1 pushed 43b78c1bd (findings closed); next: step 4 the four doc lines, then step 2 proposals section, step 3 groups
2026-12-21 22:39 UTC: started 22:40 on claude/paths-inventory d4f389a3e (PR 595, = release tip aa8e4958e + inventory); next: (1) close review findings in docs/paths-inventory.md, (2) proposals per row, (3) groups, (4) four stale doc lines; push after each
2026-12-21 22:38 UTC: claimed. Next: the brief.

## Result

Done on `claude/paths-inventory` a9eb6ca0e (draft PR 595 into `claude/release-v0`, not merged); docs only, base `aa8e4958e` (the release's tip).
(1) The review's M1, m1-m5, n1-n2 closed in `docs/paths-inventory.md`; six places added (C16 overlay/strip, S12 `--allow-origin`, S13 the listen fallback, D11 `--cert`, D12 `-stats`, D13 `WS_URL`), the firewall left out with its reason. Re-reading found two more errors, corrected: S1's `--force-pool-reads` is the store's miss lever, not a third read-path switch; S5's removal keeps `parse_opening_ask` (it is the opening ask). Also a third stale `?view=page` caller (`lab/viewer/navigation-memory.mjs`).
(2) §Proposals: decided places say so; 13 kept by function; remove: C8's clock sources, C10's `startOnNeed`/`readMin`, S5's flag, S6's three unused levers, D1, D2, D12; merge into one: C14, D6; move to `lab/`: D10; measure first: C9 (a phone), S2 (T1); keep with argument: C2, C12, C13, C16, S7, S9, D3, D11, D13, X1.
(3) Seven groups, text-only first, measure-first last, each naming what it needs from the owner.
(4) The four stale lines corrected (`client/README.md`, `transport/design.md` §Decided, `client/design.md`, `CLIENTS.md`).
Checked: each claim re-read by text search at the tip; nothing built, run or timed; no fixture. The gate could not run here (no WASM client build); link check and comment budget pass.
In plain words: every place with two ways to do one thing now has a recommendation with its case against; the cheapest are dead build scripts and unused server switches. Owner: whether any workstation still uses `Containerfile.prebuilt` or an old deploy script, whether the clock protocol's GPU run is wanted, and C9's phone run.
