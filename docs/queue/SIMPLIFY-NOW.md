state: done
started: 2026-12-25 15:59 UTC
heartbeat: 2026-12-25 16:25 UTC
by: Dt2VooRA
outputs: claude/simplify-now, 41a9c39d9, PR 895

## Resume

2026-12-25 16:20 UTC: steps 1-4 pushed (e20ce657d); step 5 left out (the brief's loader misses the dav1d @T lab pages); running the gate: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/SIMPLIFY-NOW/gate.log
2026-12-25 16:18 UTC: steps 1-4 done on claude/simplify-now (e20ce657d); next: step 5, the threaded decoders' hooks out of the product
2026-12-25 16:15 UTC: steps 1-3 done on claude/simplify-now (64f9420e7); next: step 4, --fill-resumes-after-asks and --hold-sessions
2026-12-25 16:10 UTC: steps 1-2 done on claude/simplify-now (8743b9a73); next: step 3, fill:A-B once in common/fod
2026-12-25 16:07 UTC: step 1 done (721de13b7, 95f8d1175) on claude/simplify-now; next: step 2, --opening-ask gone
2026-12-25 15:59 UTC: branch claude/simplify-now at 851d5130c; next: step 1, the byte trigger and --stall-after-bytes
2026-12-25 15:59 UTC: claimed. Next: the brief.

## Result

Done on `claude/simplify-now` `41a9c39d9`, draft PR 895 into `claude/release-v0`, one commit a step; not merged.
Steps 1 to 4 are removed, as the brief gives them. (1) The byte trigger `recycleAtBytes`, its two clauses, `recycle_cells.sh` and the server's `--stall-after-bytes` with the link's cut frame. `recycle()` stays for `networkChange: "recycle"`, and the clauses' two claims move to `aRecycleAsksOnlyWhatIsOwed`. (2) `--opening-ask`. (3) `fill:A-B` defined once, in `common/fod` (`ask_in_address`, `address_with_ask`), read by the server and the relay (its `frame:N` gone) and written by the WASM client and the lab harnesses; `openingAskUrl` is the copy in `wire.ts`. (4) `--fill-resumes-after-asks` (with the planner's `served` set) and `--hold-sessions`.
Step 5 is not done. The brief's loader misses two lab pages that pass `threads` to the product's dav1d decoder (`lab/av1/delivery/fill/page.js`, `lab/av1/decode/settings/index.html`). DECODER-THREADS-OUT and its review are appended with a design that covers all four lab users.
Mutations seen to fail: `reaskOwed` dropped; the opening ask's read set to `None`; the fod round trip reversed, and any prefix read as `fill:`. Survived: arrived's `wanted.delete` dropped (the want's `clear` also removes the frame); no test claims it.
`scripts/gate.sh` stopped at its prerequisites: no WASM transport build here, and a worker may not install one (`gate.log`). In its place (`checks.log`, cloud container): the server's tests under every feature set the gate uses, the absence check, the node tests, the type-check, the crates' tests, the comment budget, line-doc sizes and patch checks all passed. The link check has 3 unresolved links, the same 3 as on the base. The browser rigs, the WASM build and the decoders' rebuild were not run; nor were the lab scripts the gate does not run. CI has not run.
In plain words: four things the product carried but no reader ever used are gone. One was a safety valve that reconnected before a byte limit; Safari's real freeze turned out to be a picture limit, so it could not have helped. Four test-only server switches also went, and the address's "send these frames first" now has a single definition instead of five copies. The one part left out, removing the threaded-decoder hooks, would have broken two lab pages the plan had overlooked. It is now its own row.
Owner: removing `recycleAtBytes` closes api-v0.md's decision (2), "keep until an Apple device is checked". It was removed on your yes to this row; the iPhone itself is still unchecked.
