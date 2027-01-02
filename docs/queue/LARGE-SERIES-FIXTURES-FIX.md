state: done
started: 2027-01-02 13:14 UTC
heartbeat: 2027-01-02 13:42 UTC
by: 8nzkbt7R
outputs: claude/large-series-fixtures c93c61da6e, PR 1120; ledger dada44eece

## Resume

2027-01-02 13:35 UTC: All work pushed (branch c93c61da6e, ledger page dada44eece, logs in docs/queue/LARGE-SERIES-FIXTURES-FIX/). Waiting on CI of PR 1120 at c93c61da6e, then ledger.py done.
2027-01-02 13:23 UTC: Page §1 corrected on the ledger (dada44eece); branch commit pushed (B1 first sentence, m2-m5, line doc). Next: scripts/gate.sh --brief --log /tmp/wt-ledger/docs/queue/LARGE-SERIES-FIXTURES-FIX/gate.log, then done.
2027-01-02 13:20 UTC: Whole-series ingest measured twice: 1877 frames, 712 989 532 B htj2k, every one exact, 26-28 s, 5.1 GB one process, 8.9 GB host peak; bundles byte-identical (scratchpad, not committed). Next: viewer check on demand (client/viewer/check.mjs --series vhp --decoder htj2k --preset on-demand), then page/FIXTURES/line doc/m1-m5.
2027-01-02 13:18 UTC: Fetched the 1877 objects (3 437 284 480 B, 17 s) to the scratchpad; licence quoted from IDC's collection page; tools built. Running: /usr/bin/time -v venv/python ingest/from-dicom/from_dicom.py ingest/.build vhp vhp.sbnd --jobs 4. Next: serve + viewer check on-demand, then page §1, FIXTURES.md, line doc, m1-m5.
2027-01-02 13:14 UTC: Claimed; plan is the brief's. Next: build ingest tools (cargo build --release -p pack-series && ingest/tools.sh), venv with ingest/requirements.txt, fetch s3://idc-open-data/387f1869-1d7b-4997-820c-1b5dc7f704ef/ to /tmp/vhp, then from_dicom.py ingest/.build /tmp/vhp /tmp/vhp.sbnd under /usr/bin/time -v
2027-01-02 13:14 UTC: claimed. Next: the brief.

## Result

B1 closed: `nlm_visible_human_project`'s whole-body CT (1 877 single-frame objects, 3 437 284 480 B stored) fetched whole in 17 s and ingested whole by `from_dicom.py --jobs 4`, twice: "1877 frames, 712989532 B htj2k, every one exact", 26-28 s, the largest process 5.1 GB, host peak 8.9 GB, the bundles byte-identical (measured). 0.71 GB coded, 4.82 : 1.
The viewer check on demand on it: "every frame complete, exact and drawn" (3 of 1877 asked; headless Chromium, SwiftShader, TS client).
Licence quoted from the collection's page: "As of 2019, a license is no longer required to access the VHP datasets. Courtesy of the U.S. National Library of Medicine."; the index says CC BY 4.0; the analysis result's Zenodo record was not read (429).
Page §1's table and verdict rewritten in place (ledger dada44eece); `docs/FIXTURES.md` §Large series' first sentence and the line doc's Owed runs and Waits for the owner corrected on `claude/large-series-fixtures` c93c61da6e (PR 1120).
m1: MR, XC, SEG, ANN and the 4 other US series named with why each is out (`m1.py`, `m1.txt`). m2: determinism scoped to one machine, across job counts. m3: the pointer is a commit link with a descriptive text (the `delivery.md:180` way). m4: `--spread` outside [0, 1) refused (the old code accepts 1). m5: `dbts_b1`'s 2.1 MB a frame derived from `server/session-cost.md` T1.
Fixtures and limits: one cadaver CT of one body, 0.7 GB, one frame shape; one 4-CPU 15 GB container; no byte fetched or made is committed.
Gate: not runnable here (no wasm-pack; not installed); comment budget ok, links: the same three pre-existing failures; CI on PR 1120 at c93c61da6e green (gate product, gate lab, parts, deploy).
Plain words: a real, freely usable whole-body CT goes through our ingest, packer, server and viewer as it is, at 0.7 GB as we store it; the run can use it for its first size. Bigger real series still need the ingest to take multi-frame ultrasound.
