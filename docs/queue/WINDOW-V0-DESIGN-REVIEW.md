state: done
started: 2026-12-02 03:26 UTC
heartbeat: 2026-12-02 03:29 UTC
by: 8LEmPkGL
outputs: claude/window-v0 2386f6fe8 (ask-model.md §12.10 Review; docs/lines/client.md); queue rows WINDOW-V0-DESIGN-FIX, -FIX-REVIEW, WINDOW-REFETCH-DIAGNOSIS-REVIEW appended (a7a0cce38)

## Resume

Done. Next: WINDOW-V0-DESIGN-FIX (§12.10's B1 and B2), then its re-review; WINDOW-V0-BUILD waits on both and on PR 458.
No gate run: docs only, no PR opened.

## Result

* **Verdict: two blockers**; the shape is right and small, and the fill is a case of the window where W < n.
* **B1**: the keep part (frames fetched, never decoded) has no way into PR 458's cache, which keeps a frame only after a
  decode that did not fail (downloader.js dispatch/keep; cache-plan §11.3 N1, §11.5 D4; the owner's answer (a),
  Amendment 2). As written nothing of the keep part is kept. Also 458's disk writes wait for quiet, so keep-part bytes
  sit uncapped in memory (up to ~107 MB, exact dbts_b1 on CLEAN). The fix names an admission rule (provisional) or
  decodes the keep part, and adds the memory row.
* **B2**: the jump cell that decides the swap is not pre-registered; by §12.4's own prediction (+0.33 s on CLEAN vs a
  30 ms tolerance) rule 1 passes or fails by when the jump lands. The fix fixes the cells and states the predicted verdict.
* Not blocking: the decode part is 16 frames (two groups), not 15; the cost cap is W + G·T; G's span undefined; row 25
  is lossless crops, so b̄ is an upper bound, not "the opposite"; PR 453 had no review row (appended).
* Arithmetic and measured inputs all reproduced (23.2 MB, 2.06 s, 18.6 Mbit/s, 3.7 MB a group, 0.40 s waits, 34 frames).
* Fixtures: none opened; bytes from FIXTURES.md and cache-plan §11.2 (dbts_b1, largest, 107 MB exact), rates the lab
  relay's lines; no phone, no radio, nothing run.

*For the owner:* the window design is sound in shape: one rule that ranks slices around you, decodes the nearest and
downloads more ahead as compressed bytes; the old fill is just the case where that reaches the end. But two things it
leaves unsaid would break it. First, the cache PR 458 built only stores a slice after it has been decoded once (your
answer last Tuesday, because the AV1 view has no per-slice checksum), while the design deliberately does not decode
the slices it downloads ahead, so as written none of them would be stored. Second, its own numbers say a far jump while
that download runs gets slower by up to a third of a second on Wi-Fi, which the adoption rule counts as a regression;
whether the measured jump lands during or after the download decides the verdict, so that timing must be fixed before
measuring. A fix row is queued for both; no decision is needed from you unless the fix keeps undecoded slices in the
cache, which it will mark provisional for your confirmation.
