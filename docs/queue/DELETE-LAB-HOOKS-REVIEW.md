state: done
started: 2026-12-06 09:21 UTC
heartbeat: 2026-12-06 09:40 UTC
by: unNuhFNF
outputs: findings in this file; claude/delete-lab-hooks at b8e35c57b read, nothing pushed to it, not merged
## Resume

Done 2026-12-06 09:40 UTC. Nothing to resume. M1 is for whoever adopts a kept deletion (API-V0-OPTIONS, or the owner's word).

## Result

**No blocker.** Blind review of `claude/delete-lab-hooks` b8e35c57b against `claude/release-2026-12-04` abc59e2c7 and `docs/client/evidence/lab-hooks.md`.

1. **Kept deletions** (`b3c61c639`+`5701ac1ca` startOnNeed, `8e69011fd` recycleAtBytes, `649658586` readMin, `fa44282b1` View.tick): each alone
   in its commit; nothing in `client/` names a removed switch; the page passes none of them (`viewer.js` and `head.js` read, *checked*);
   `retire`, `openSession`, `reaskOwed` still used by `resume`. The TS bundle rebuilds to its new pin (*checked*).
2. **Mutants** (*measured*, node, the branch's own tests): the pool clause `asksFirstAtMostPerDecoderEach` kills fill-before-asks, one decoder
   at the start, and perDecoder+1 at both guards; it does not see "first free, not least busy" (it claims no such thing). The cut-frame test
   kills a wrong byte count and a cut delivered as a frame. 5 of 6 killed; the survivor is outside the clause's claim.
3. **Reverted probes, reasons checked against the code**: survival (the downloader tests and 64 dispatch-rig lines set deadlines through it);
   cfg.transport (`viewer.js` passes the client's module, line 108); View lab/ledger/check (the viewer check's only channel); lab_frame_cache
   (the gate's arms-patch step, `fit-zeroed.patch`, `ring-no-coop.patch`); lab_levers (`perf_counts.mjs` dials with `--force-pool-reads`).
   The tip's diff touches nothing under `server/` and only tick in `view*.js`: the reverts are exact.
4. **Gate on b8e35c57b** (full, one 4-vCPU container, headless Chromium, PYTHON the ingest venv): every step green through the client and
   server steps (contract 244/244, dispatch 770/770 ts and 92/92 wasm, viewer check whole on ts and wasm, perf counts 9 as baseline); 5 skips
   (cross-codec arm and Firefox, stacks end to end, native painter, native window, nginx). The decoders' rebuild failed twice on Docker Hub's
   429 (environment): the branch changes nothing under `client/decode`, the committed builds matched their manifests; not run. The three
   absence checks, run alone after it: OK.

**Findings** (none blocks; the branch is a probe, not an adoption):
* **M1** (minor, fix at adoption): two lab rigs still pass the removed options and would now measure the default path while their names
  say otherwise: `lab/session-survival/` (`page.js` sets `recycleAtBytes`, reads `recycledAt`; `recycle_cells.sh`) and `lab/downloader-cost/`
  (`reads.mjs`, `page.js`: BYM's `readMin` arm). Two lab READMEs name startOnNeed's arms (`lab/av1/delivery/total-time`, `lab/decode-bench/netrules`).
  The brief asked what only `lab/` needs to move there; a deletion adopted should delete or mark these in its own commit.
* **M2** (nit): `client/view/clock.js` still documents `posted` as "ticks the page sends"; with View.tick gone it is only the clock tests' seam,
  and a page playing with source `posted` would freeze. One line.
* **M3** (nit): `client/transport/ts/test/run.ts` line 43, a double blank line left by readMin's tests.
* **M4** (nit): the evidence page's skip counts disagree with each other (six, then "the same 9 kinds").
* Docs naming the removed switches (`client/README.md`, `ARCHITECTURE.md`, `CLIENTS.md`, levers) are uncorrected, as the page says: owed with any adoption.

Fixtures and limits: the gate's synthetic series and fake sessions; nothing timed; no phone; the stack-to-page and cross-codec checks skipped.

**For the owner.** I read the branch that tried deleting ten test-and-lab switches, without having written it. The four it removes
(`startOnNeed`, `recycleAtBytes`, `readMin`, `View.tick`) are really gone and nothing in the page used them; the full check passes on it
except one step that could not download a Docker image here, which these changes do not touch. I broke the code on purpose five times and
the rewritten tests caught each one. The six it put back are needed for the reasons it gives. One thing to fix if you take a deletion: two
lab experiments still set the deleted switches and would quietly measure the default instead, so they should be removed or marked in the
same commit. Not a decision for you: which deletions to take is still API-V0-OPTIONS' and yours.
