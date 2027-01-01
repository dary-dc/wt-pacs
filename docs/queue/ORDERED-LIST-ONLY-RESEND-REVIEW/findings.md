# ORDERED-LIST-ONLY-RESEND-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/ordered-list-only` at `27eebeff2a` (PR 1110, draft, into `claude/release-v0`, which has no commit the branch lacks), against the brief of ORDERED-LIST-ONLY-RESEND and its plan. 2027-01-01.

**Verdict: ready for the trial: `claude/ordered-list-only`, `27eebeff2a`.** There is no blocker. One minor (m1) is a test only, and its patch is ready.

## What was rerun, and what was seen (measured, this container)

* **(1) The merge `05b9cbd0f1`.** `git show --remerge-diff`: only `client/transport/downloader.js` and its test conflicted. The resolution keeps the lists-only wire, and drops the release side's old ask, fill and `requestOnce` path, which lists only had already removed. It takes PR 1102's removal of the keep part: no `toCache(…, ahead)`, no `decodeFirst`, and the `keepMs` refusal is gone. Of the 42 files the release changed from the merge base, 38 are byte-equal to the release's. Each of the other 4 was also touched on the lists side. `git grep keepMs|decodeFirst` over `client` and `server` finds nothing.
* **(2) The passed step.** `view/store.js` adds one line in `want()`: each wait whose frame the new want leaves out is settled (resolved, not failed). `put()` still keeps any frame that comes. The node test *a step passed by a newer one is not waited for* passes (controller 86/86). With the line removed, it fails (85/86).
  The browser check `client/viewer/check.mjs --preset on-demand --client ts`, on `run_check.sh`'s 3-frame grey series, passes with the fix. With the line removed, it fails 3 runs of 3, at page 9, 11 and 5 of 20 ("a step still waited after 10 s"), so the 20 pages catch the fault.
  Nothing in the viewer needs the passed frame. The `show()` promise is awaited by cine for its log time, by `viewer.js` (which returns it) and by the lab's check. The evidence line in `frame-store-owner.md` is corrected in place and dated, and the table row is replaced, with the retirement said.
* **(3) The rename.** A word diff over server, common, WASM, TS, downloader, telemetry, contract and tests, with forget/resend forms masked, has identical removed and added sides. So the rename changes names only, and its rules are unchanged. `git grep -i forget` leaves only unrelated uses: `mem::forget`, the cache's, and the fallback's "forgets the host".
* **(4) `WIRE.md` §The list.** Eight lines say what the brief asks: a device that cannot keep frames, or whose copy is gone; on a live connection a frame that fails on its way is a framing fault of ours, not expected. One more clause says a passed frame is not waited for.
* **Outside the four.** `scripts/perf_counts.mjs` now counts `op === "want"`. The baseline is unchanged (fill 1, cine 24, on demand 24). CI printed "perf counts: 9 as in the baseline, on 24 frames". That is the smallest faithful port, because a want is the only ask message.
* **The gate here.** `scripts/gate.sh --quick --no-browser --parts product` stops at the prerequisite `client/transport/wasm/pkg/transport_wasm_bg.wasm` (no wasm32 target in this container), as the row's gate did: `gate.log`.
* **CI, read.** Run 53082900938 on `27eebeff2a`: `gate (product)` success ("GATE OK in 812 s"), `deploy` and `parts` success. `gate (native)` and `gate (lab)` are red, as listed (not ported). The page check ran on demand over ts and wasm.

## Minor

* **m1: nothing checks that a step still wanted is still waited for.** A mutant that settles every wait on any want (`this.#settle(i)` without `!this.#wanted.has(i)`) passes the controller tests (86/86), the view tests and the browser check (2 runs). It would end a step's wait before its frame lands whenever a newer want still lists that frame: a repeated step, the retry timer, a window change. Cine's logged time and any step timing would then read early.
  `m1-test.patch` adds the node test *a step still wanted is still waited for*. It passes on `27eebeff2a` (87/87) and fails on the mutant (86/87). This is a test only: it goes with the next row that writes to the branch, and gets no fix row of its own.

Fixtures and limits: loopback; headless Chromium with SwiftShader; `run_check.sh`'s 3-frame grey HTJ2K series; the ts client only here (wasm on CI only); nothing timed.
