state: done
started: 2026-12-03 16:31 UTC
heartbeat: 2026-12-03 16:47 UTC
by: GyZ1Vm3V
outputs: findings below (blind re-review of claude/memory-churn 32835e8bd against the review's 0299a59c7); no blocker; nothing merged,
nothing pushed to claude/memory-churn; docs/lines/client.md not touched (not this row's branch; the fix row updated it)
## Resume
Done. Next: the merge of claude/memory-churn is the owner's word (Amendment 12: the ring first if it holds; FRAME-RING-REVIEW). Re-run
any check with the commands under Checks.
## Result
**No blocker: B1 and B2 are closed, m1 to m6 done, and the product changed by renames, one refusal's text and docs only.**

**B1 closed.** `lab/viewer/memory-churn.mjs` wraps the page's `Worker` and stamps the first `{kind: "event", type: "shown"}` reaching the
page (`client/view/view-worker.js` line 32 posts it; `view.js`'s `onmessage` is untouched, the listener is added beside it); a load
without one throws. Re-derived from `lab/viewer/rows/memory-churn-fix-timing.jsonl` (32 rows, no error): each arm first in 4 of 8
rounds within its series; transferred ÷ shared, mean and 95 % (t, 8): dbts_b1 fill 0.916 (0.804–1.028), first picture 0.986
(0.899–1.073); dbts_a1 fill 1.014 (0.957–1.072), first picture 0.956 (0.860–1.051); peaks 2 266–2 367 against 717–779 MiB on dbts_b1,
548–551 against 566–570 on dbts_a1; equal cine decode rate (*derived* from the fix's *measured* rows). §7.2 states all of it, the
withdrawn ×0.84 corrected in place with the old rows named. Not re-run here: the rig's mutant ("no first picture") is the fix row's.

**B2 closed.** `docs/ARCHITECTURE.md` (the flow, §What crosses each hop, the hop drawing, §The decoders), `docs/client/design.md`,
`client/README.md` and `consumer.js`'s refusal now say transferred `ArrayBuffer`; isolation kept for `client/view/clock.js`'s `wait`.

**Minor (none blocks).**
* n1. `docs/ARCHITECTURE.md` line ~1322 still says in the present "The downloader's pixels are a `SharedArrayBuffer`, which can back
  `texImage2D` but never an `ImageData`, so the 2D route's copy is structural"; on the branch that reason no longer holds (the copy
  stays structural for the lookup table). Date it or reword. Lines ~1167 and ~607 are dated measurement history and fine.
* n2. §7.1's "31 × 8–10 × 17 MiB = 4.2–5.3 GiB" is 4 216–5 270 MiB = 4.1–5.1 GiB (MB taken for MiB). Its collection times re-derived
  from memory-churn.jsonl match: first drops between 30.3–34.5 s and 32.4–36.5 s, from 4 368–5 538 MiB.
* n3. `lab/av1/decode/settings/profile.mjs` line 55 destructures `sab` from `client/decode/av1-dav1d.js`'s `decodeFrame`, which that
  module has not exported since before the branch: pre-existing, not the rename's. `client/contract/fake-decoder.js`'s local `sab`
  is a real SharedArrayBuffer and posts it as `pixels`: harmless.

**Checks.** `node client/decode/decoder.test.mjs`, `lab/viewer/levers.test.mjs`, `client/transport/consumer.test.mjs`,
`client/decode/av1.test.mjs` (721 ok): pass. Mutants, 6: levers accepting any `pixels` (killed); htj2k.js returning `sab` (survives
htj2k.test, killed by level.test); av1-frame.js returning `sab` (killed); decoder.js transferring `r.sab` (killed); decoder.js posting
`pixels: undefined` (killed). The rows re-derived with a short Python reader. `scripts/gate.sh --quick` on 32835e8bd after building
the WASM client and fetching OpenJPH and XXH3: **GATE OK in 647 s**; skipped: --quick's decoder rebuild and absence checks, the ingest
builds and numpy steps, the native painter and window, the stacks end to end, the cross-codec arm and Firefox, nginx.
Fixtures and limits: no memory or timing cell re-run here; the review's own runs are unit tests, mutants and the gate, one 4-core
15 GiB container, headless Chromium (SwiftShader); no phone, Firefox or WebKit.

**In plain words.** The fix for the cine's runaway memory had two gaps from its first review, and both are closed. The test rig now
really times the first picture (it listens for the viewer's first "shown" message and stops if none comes), and with the old and new
versions taking turns going first, the change neither slows nor speeds the first picture, the fill or the cine's decoding beyond the
noise of eight rounds, while the large volume's memory peak drops from about 2.3 GB to about 0.75 GB. The architecture documents now
describe slices handed over rather than shared. What remains is cosmetic: one older paragraph still speaks of shared slices in the
present tense, and one derived number used megabytes for mebibytes. Owner decision: whether to merge `claude/memory-churn`, or wait
for the ring of slots (Amendment 12) if its review passes in time; phones and Firefox remain unmeasured.
