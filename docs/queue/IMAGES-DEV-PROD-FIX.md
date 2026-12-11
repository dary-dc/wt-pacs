state: done
started: 2026-12-11 00:30 UTC
heartbeat: 2026-12-11 00:32 UTC
by: e53qi4BQ
outputs: claude/work-ledger e3f449716 (docs/queue/IMAGES-DEV-PROD.md §Result corrected in place, seven dated lines, the old text kept); claude/images-dev-prod 18b0746e4 (docs/lines/release.md, the clause changed to match); nothing built, nothing run, no PR. Gate not run: documents only
## Resume
2026-12-11 00:32 UTC: done. Nothing to resume. Next: IMAGES-DEV-PROD-FIX-REVIEW (a session other than ZdLKkXWf, sGXhxXtk and e53qi4BQ).
2026-12-11 00:30 UTC: claimed.
## Result

Every finding of `docs/queue/IMAGES-DEV-PROD-REVIEW.md` re-read against `claude/release-v0` `62a084283` before writing
(`docs/CLIENTS.md` lines 461-465 and 552, `client/viewer/check.mjs` line 104, `head.js` line 5's `asked`, `lab/net-client/exact.mjs`,
`deploy/compose.yml`, `server-start.sh`, `Containerfile.prebuilt`, `build-arm64.sh`, the nginx template's CSP, `lab/viewer/levers.js`,
`cc_trace.rs`); each held. Fixtures: none; nothing built, nothing timed. Corrected in place, each a dated line under the item it corrects:

1. **B1**, item 10 and the plain words: the owner's 2026-10-16 word quoted verbatim ("We want two product clients"; "... is
   considered another product path. We keep them.") beside the 12-10 "one candidate per seam"; a "`wasm` dev only" answer named
   a reversal that also breaks compose's `CLIENT=wasm`; recommended: prod keeps `wasm` unless the owner reverses it.
2. **M1**, items 1 and 9: `check.mjs`'s `**/lab/**` route named (the one carrying lab parameters); `exact.mjs`'s serves nothing in
   its documented use (derived); `check.mjs`'s stays while checks run against prod hosts; Firefox under `--url` has no route.
3. **m1**, item 3: `Containerfile.prebuilt` and `build-arm64.sh` (dev = the builder's features), and compose's `x-build` gains `WEB_SET`.
4. **m2**, item 5: which lab parameters a dev host honours under `connect-src 'self' ${WT_ORIGINS}` (derived).
5. **n1**, item 4: `WTPACS_CC_TRACE` and `WTPACS_LOSS_TRACE` added.

**For the owner, in plain prose.** The proposal for dev and prod images now tells you that the WASM question was yours already:
on 10-16 you kept the WASM client as a second product client. Dropping it from prod for "one candidate per seam" would reverse
that and break the restart-only switch to it, so the proposal now recommends keeping it unless you say otherwise. The other
corrections are small facts about other recipes and test drivers. Your decision, if any: keep the WASM client in prod (the
default), or reverse the October word.
