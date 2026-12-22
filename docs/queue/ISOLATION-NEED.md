state: done
started: 2026-12-22 20:34 UTC
heartbeat: 2026-12-22 20:43 UTC
by: jge5MA7W
outputs: claude/isolation-need 77c8ed5b8, draft PR 665; page 549065bec

## Resume

2026-12-22 20:37 UTC: code+docs pushed ad333f40f; next: gate --brief --log /tmp/wt-ledger/docs/queue/ISOLATION-NEED/gate.log, line doc docs/lines/client.md, draft PR into claude/release-v0
2026-12-22 20:37 UTC: page pushed 549065bec on claude/isolation-need; next: code commit (refusal dropped, lab pixels:shared guard, tests failing first done locally), docs lines, gate, draft PR into claude/release-v0
2026-12-22 20:35 UTC: branch claude/isolation-need from release-v0 524e57ed0 (local, nothing pushed); step 1 read: product needs of isolation traced (built decoders single-threaded, non-shared memory; clock default timeout; wait and pixels:shared are lab's); next: sources quoted, deploy costs, page + test
2026-12-22 20:34 UTC: claimed. Next: the brief.

## Result

Done. Page `docs/client/evidence/isolation-need.md` (549065bec); change and docs on `claude/isolation-need` 77c8ed5b8, draft PR 665 into `claude/release-v0`, not merged.
Read, not run (scope: the shipped client at release-v0 524e57ed0 and PR 637's tree; MDN quoted): nothing the product runs needs cross-origin isolation. The cine's default clock is `timeout`; `wait` is reached only from a lab; the shipped decoders are built without -pthread and their WASM memory is not shared (section flags 1); the transport's WASM has no atomics; frames are transferred ArrayBuffers, SharedArrayBuffers only under the lab's `pixels: "shared"`; a 100 µs timer (non-isolated, per MDN) moves no millisecond decision (theory).
Change: `configOf` no longer refuses a non-isolated page; the lab's `pixels: "shared"` is refused on one. Both tests fail on the parent; the lab guard's inverted condition also killed. Deploy headers kept, so the deployed reader sees no change.
Checked: node unit tests the gate runs, deploy shell tests, check_lab_absent, comment budget (gate.log on the ledger). Not run: the full gate and contract run (no wasm-pack here, so no transport WASM pkg); no CI fires on a PR into claude/release-v0.
For the owner, in plain words: the page used to refuse to start unless the server sent three "isolation" headers, saying the playback clock needed shared memory. That clock is now a lab tool; the product's own clock is an ordinary timer, and nothing else it runs uses shared memory. So the refusal guarded nothing and is dropped; the lab feature that does need shared memory now checks for itself. The headers still cost something: the viewer cannot be framed by, or opened and messaged from, another site's page (e.g. a records system), derived from the browsers' rules, not tried.
Owner decision: keep the three isolation headers on the deploy, or drop them (one nginx block, two deploy checks, one README paragraph).

Note 2026-12-22 21:45 UTC (LAB-OUT-OF-PRODUCT-FIX): the `wait` clock, the refusal's stated reason, is deleted on `claude/lab-out-of-product` cc8173018 (PR 637) with `raf` and `channel`; no caller remained. Its reason is gone from the tree, not only from the product.
