# FILL-NOT-ASKED-AGAIN-FLAKE-REVIEW: findings (2026-12-25)

Reviewed: `claude/fill-not-asked-again-flake` at `0bf3991cb` (draft PR 872 into `claude/release-v0`, base `2b7610d05`, the release's tip; the merge is clean).

## Checked

* **Scope.** 11 files: the page `client/contract/ask-during-fill.html`, the loop `lab/ask-during-fill-loop/run.sh`, its workflow, the evidence page and four raw-row files, `docs/CLIENTS.md`, `docs/lines/client.md`, `.gitignore`. Nothing outside the brief; no product code changed.
* **Protocol before runs.** Each counted run was made by the push of the commit that holds its protocol: run 51732472239 at `d6d0d951e` (05:31:37, run 05:31:41), 51734628239 at `f1c93ea4d`, 51739665805 at `250020a65`, 51742420381 at `dc8b8353f`. All four `success`.
* **Workflow.** Push to the row's branch only, `permissions: contents: read`, no secret, a new file.
* **Counts recomputed from the raw rows** (*derived*): 400 + 1 600 + 600 = 2 600 pages of the old page, 0 red; 800 of the fixed page, 0 red. Longest pause after the ask, max: run 2 busy WT 295, run 3 busy 80, run 4 busy WT 470 and WS 427 ms. All as the evidence page states.
* **Mutants redone** (*measured*, this container, 4 cores, debug server, synthetic 200 x 256 KiB series, loopback, Chromium headless; 3 pages each): no re-ask (`issueFill()` dropped from the ask's release) red 3 of 3, 25 to 28 of 120 within 3 000 ms, 0 re-dials; a 700 ms busy-wait on the 63rd arrival green 3 of 3 (longest pause 702 to 704 ms).
* **The fixed page** (*measured*, same fixtures): `downloader` 25 of 25 green idle and 25 of 25 under one `yes` a core. The rest of the fill, from the ask to the last frame (a scratch log line, not committed): idle median 276 ms, max 365; busy median 435, max 508. `downloader-ws` could not run here (the TypeScript `dist/ws-session.js` is not built in this container); not a finding.
* **Gate.** `scripts/gate.sh --quick --no-browser` stops at its prerequisites (no WASM client: `wasm-pack` not installed): `gate.log` here. Run instead: comment budget ok; `check_links.py` 3 unresolved, the same 3 on the base; line docs within 12 288 bytes (`docs/lines/client.md` 12 280). CI ran no gate on PR 872 (no gate on a PR into the release yet).

## Blockers

None.

## Minors (for the gathering row)

* **m1.** The new wait is 3 s in all from the served ask, not 3 s of silence, while its comment says "a fill silent this long". *Measured* here: a mutant pausing 2 500 ms on the 63rd arrival (under the downloader's stall deadline, so no re-dial) was green with the fill ending 2 646 to 2 661 ms after the ask, 0.35 s inside the window; a pause near 2.8 s would be red with the product working. The margin on the real page is wide (rest of the fill under 0.51 s here; longest pause seen on runners 470 ms in 3 400 pages), so no fix row. The form that says what the comment says: wait until the fill is whole or `got.length` has not changed for `STALL_MS`; or reword the comment to "the whole rest within the downloader's stall deadline".
* **m2.** `STALL_MS = 3000` copies `deadlines.stallMs` in `client/transport/downloader.js`; a change there does not move the page. The comment names the source, which is the right floor.
* **m3.** `docs/lines/client.md` is 8 bytes under the gate's 12 288: the next entry on that line trims first. This review adds none there for that reason.
* **m4.** The verdict is provisional by its own page (the red not reproduced). The page now logs, on a red, whether the rest came and its last arrivals, so the gate's next red decides it; nothing to do before then.

Ready to merge: `claude/fill-not-asked-again-flake`, `0bf3991cb`.
