state: done
started: 2026-12-03 15:46 UTC
heartbeat: 2026-12-03 16:27 UTC
by: KyRLcxuQ
outputs: claude/memory-churn 32835e8bd (B2 c43a0a871; m6 60a6cd1b3; the rig, m3-m5; m1-m2; rows lab/viewer/rows/memory-churn-fix-timing.jsonl; navigation-memory.md section 7.2; docs/lines/client.md); no PR (none asked), not merged
## Resume
Done. Next: MEMORY-CHURN-CLOUD-FIX-REVIEW (another session). To re-run: `scripts/demo-series.sh DIR dbts_b1 dbts_a1`, then
`NODE_PATH=$(npm root -g) node lab/viewer/memory-churn.mjs DIR 8 s-b1=dbts_b1-q8-g1:10:shared t-b1=dbts_b1-q8-g1:10 s-a1=dbts_a1-q8-g1-cut:10:shared t-a1=dbts_a1-q8-g1-cut:10`.
## Result
**B1 and B2 closed, m1 to m6 done; no slowdown and no gain resolved** (`claude/memory-churn` 32835e8bd, not merged, no PR asked).
* **B1**, *measured*: `lab/viewer/memory-churn.mjs` records `firstPictureMs`, the view worker's first `shown` event reaching the page,
  from the navigation. The controller's `firstShownMs` counts an exact frame only, so it is never set for a view. A load without one
  stops the rig; its mutant (the match broken) stopped with "no first picture". 8 rounds on the branch's tree, default (transferred)
  against `pixels: "shared"`, 10 s of cine, each arm first in 4 of 8 rounds a series (`lab/viewer/rows/memory-churn-fix-timing.jsonl`).
  Transferred ÷ shared, mean and 95 % (t, 8): dbts_b1 fill 0.92 (0.80–1.03), first picture 0.99 (0.90–1.07), cine decode rate 1.00
  (8.4 a second each); dbts_a1 fill 1.01 (0.96–1.07), first picture 0.96 (0.86–1.05). Up to 7 % slower is not excluded on dbts_a1's
  fill and dbts_b1's first picture. The earlier "fill ×0.84, 8 of 8" came from an order that ran shared first in 6 of 8 rounds; it is
  corrected in §7.2, and the old rows are kept. Memory in the same loads: dbts_b1 peaks 2 266–2 367 MiB shared, 717–779 transferred.
* **B2**: `docs/ARCHITECTURE.md` (the flow, §What crosses each hop, the hop drawing, §The decoders), `client/README.md`,
  `docs/client/design.md` and `consumer.js`'s refusal (and its test's comment) now say the frame is a transferred `ArrayBuffer`.
  Isolation is still required, now for the cine's `wait` clock.
* m1, m2: §7.1 corrected in place, dated. A decode adds 16.5–16.8 MiB (17.0–19.6 on the 10 s loads). The first collection came at
  30–35 s from the navigation, from 4.3–5.4 GiB; a timer is *theory*. m3: the order is now balanced. m4: the levers refuse
  `pixels: "transfer"` (test, mutant killed). m5: dated. m6: `sab` renamed `pixels`, the message's own word, across the codec modules,
  `decoder.js`, the tests and every lab, script and ingest caller; `lab/av1/audit/c_arm.js` reads either, since it loads older tips.
* Gate: `scripts/gate.sh --quick` on 32835e8bd: GATE OK in 564 s (skips: --quick's rebuild and absence checks, the native painter and window checks, the stacks end to end, the cross-codec arm and Firefox, nginx), after building the WASM client and fetching the decoder vendor here.
Fixtures and limits: dbts_b1 (50 × 2560×3328, 10-bit, Q 8 G 1 view) and dbts_a1 (56 × 1142×1785, Q 8 G 1 cut), built here; one
4-core, 15 GiB container (another host than §7.1's: the fills differ); headless Chromium, software decode, loopback; PSS. No phone,
no Firefox or WebKit; the lab benches the rename touched outside the gate were not run.

**In plain words.** The earlier fix stops the browser's memory from climbing during a cine: each decoded slice is handed over
instead of shared, so the browser cleans it up. Its review found two gaps, and both are closed. The time to the first picture had
never been recorded: the page only reports a first picture once an exact frame is shown, and a view never shows one. The test rig
now times the first painted slice itself, and it stops if it cannot. Measured eight times each, with the old and new versions taking
turns going first, the change makes the first picture, the fill and the cine's decoding neither faster nor slower beyond the noise.
On the large volume, the cine's memory peak drops from about 2.3 GB to about 0.75 GB. The faster fill claimed before came from an
unbalanced order and is withdrawn. The architecture documents now describe handed-over slices. Owner decisions: none; merging the
change waits for its re-review and your word, and Firefox and the phone remain unmeasured.
