state: done
started: 2026-12-09 01:16 UTC
heartbeat: 2026-12-09 01:18 UTC
by: A4sspmhh
outputs: findings in this file. Read: claude/transport-host-results bd42e5e59 (PR 511, draft, into claude/release-v0), its two merges
919d45c53 and 9cef68b35, docs/queue/V0-INVENTORY.md at f9db8da63, and the raw rows on claude/work-ledger (HOST-T7-PUBLISH/ b1-b6,
HOST-FIRST-RUN-FIX/net-check-48146274843.txt) and the status files of HOST-FIRST-RUN-FIX, HOST-T7-PUBLISH, HOST-EXACT-4434 and their
reviews. Nothing pushed to the branch, nothing merged, no row appended (no blocker).
## Resume
Done. Nothing left for this row.
## Result

**Verdict: no blocker.** Every number folded into `docs/lines/transport.md`, `docs/transport/network-mode.md` §7,
`docs/transport/design.md` and V0-INVENTORY T6/T7 matches its source.

* **Re-derived** (a script of this session over the seven raw logs, before reading the author's tables): 54 of 54 T7 checks and 18
  of 18 fix checks 64/64 exact; WT fill and first-exact medians and ranges of blocks 1-6 equal to §7's table (2 767.5 → 2 768,
  3 465.5 → 3 466, 2 423.5 → 2 424 rounded); ws fills 3 378/2 505/3 053 (block 1, P, nginx 443) and 2 371/2 380/2 493 (block 6, H);
  the fix run's ts 2 958-3 206, wasm 3 420-4 040, ws 2 782-3 021. HOST-EXACT-4434's figures (9 of 9, `l` to label 1 197-1 848 ms,
  129 ms) and fill/RTT 24.3-25.0 H, 22.6-24.3 P are the reviews' own, quoted faithfully and labelled derived.
* Both merges are at the commits their reviews read (d983baa8f, cafc29796). No host value in the diff (searched for addresses, dashed
  forms, domain names). On the branch: `scripts/check_links.py` 0 unresolved of 4 495 links; comment budget ok. The whole gate was
  not run (as the author: no WASM client build in a cloud container); docs only.
* **M1 (minor)**: the T6 row of transport.md's table and of V0-INVENTORY says the WebSocket's fill was "no slower" off the host,
  without the qualifier the In-flight bullet keeps: through nginx's 443 (block 1, P, the matched region) its median was 3 053 against
  WebTransport's 2 768 ms, two of three slower. Three checks, one region: a reading either way, but the table's line should carry
  "direct to the server's TCP 4433; through nginx's 443 slower in one block". A gather or the next edit of the row can add it.
* **N1**: "kept the view" for the tampered digest is read from the label, not a checked paint (HOST-EXACT-4434-REVIEW's S2); the
  bullet could say so. **N2**: §7 is a measured result in `network-mode.md`, the subject's existing file, not a
  `docs/transport/evidence/<question>.md`; acceptable under "extend the file that owns the subject", noted for the release's docs pass.
* No transport line doc on this ledger to update: `docs/lines/transport.md` lives on `claude/release-v0`, where gather rows push.
* Fixtures (as the rows): one small lab host (about 50 Mbit/s up, rootful Docker), GitHub-hosted runners in US regions at 114-197 ms,
  headless Chromium on SwiftShader, `usb_cine` and `dbts_b1-q8-g8` with `dbts_b1`, 3-6 rounds a cell. No owner decision.

**For the owner, in plain words**: the row that wrote yesterday's lab-host tests into the transport documents got its numbers right:
I re-read the GitHub machines' raw logs myself and every figure in the documents comes out the same. One sentence is a little too
broad: it says the WebSocket fallback was "no slower" than WebTransport, which is true when it talks to the server directly, but in the
one fair comparison where it went through the web server's port 443 it was somewhat slower (about 3.1 against 2.8 seconds, three
tries). That is a hint, not a finding, and the phone's cellular sitting is what will decide it. Nothing to decide now.
