state: done
started: 2026-12-16 15:36 UTC
heartbeat: 2026-12-16 15:40 UTC
by: wTZbvos3
outputs: claude/demo-licences 87ed4a423 (merge 067ba6730), PR 542

## Resume

2026-12-16 15:37 UTC: 067ba6730 pushed on claude/demo-licences: release-v0 tip merged, B1 (credit after status in the release's bar) and m1 closed; next: bar-check.cjs at 7 phone sizes + 1280x800, client unit tests, gate --brief
2026-12-16 15:36 UTC: claimed. Next: the brief.

## Result

Done on `claude/demo-licences` 87ed4a423 (merge 067ba6730), PR 542 updated, not merged.
B1 closed (*measured*): `origin/claude/release-v0`'s tip merged in, `--no-ff`, no rebase or force. In `client/viewer/index.html`
the release's bar and `#ask` text are kept whole; the only addition is the credit link `<a id="credit">`, after the status,
where 52e5020a1 had it. `docs/lines/release.md`'s conflict resolved by keeping both sides in the file's order.
m1 closed: `docs/studies.md` names the series index's `license_short_name` as the licence's source and says, in place,
that `collections_index` was named before (*source*: DEMO-LICENCES-REVIEW's reading of `idc-index` 0.13.7; not re-run here).
Checks (*measured*): the FIX's bar check on the merged page, served statically with no server (the bar only), passes at the
seven phone sizes and 1280 x 800, telemetry box shown; credit 125 x 44 px on touch; list page's link right
(`docs/queue/DEMO-LICENCES-FIX-2/bar-check.txt`). The 35 client unit tests pass. Gate `--brief` stops at its prerequisites:
this container has no `client/transport/wasm/pkg/` build and no `wasm-pack`; not worked around (`gate.log`); no CI runs on
this branch, so CI's run is read after the review merges into `claude/release-v0`.
For the owner: the demo's credit link now sits in the release's current viewer bar, next to the new telemetry box, and
fits on a phone; one wrong source name in the licence notes is corrected. DEMO-LICENCES-FIX-2-REVIEW merges it.
