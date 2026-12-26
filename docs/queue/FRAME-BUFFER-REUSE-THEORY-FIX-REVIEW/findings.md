# FRAME-BUFFER-REUSE-THEORY-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/frame-buffer-reuse` at `1e09c1d15` (draft PR 987 into
`claude/release-v0`), against FRAME-BUFFER-REUSE-THEORY-FIX's brief and `../FRAME-BUFFER-REUSE-THEORY-REVIEW/findings.md`.
The diff from the reviewed `20734025a`: `docs/client/evidence/frame-memory-ownership.md` §Reusing a let-go frame's buffer,
one line of `docs/client/design.md`, one of `docs/lines/client.md`. Docs only; nothing built or run, here or there. 2026-12-26.

## What was rechecked

* **Sources at the branch.** `link-conditions.md` rows 31-33: cellular 18 · 103 · 309 (world), p90 625 (US); Wi-Fi
  40 · 218 · 468 (world), 135 · 387 · 618 (US), 63 · 265 · 474 (Europe); one TCP stream 27-85 at the country medians,
  Q75 73-207. `client/decode/av1-webcodecs.js:169` `const buf = new ArrayBuffer(size);` then `frame.copyTo(buf)` (m1);
  `client/view/view-worker.js:50` `return gl.ready ? draw() : gl.promise.then(draw);` (m7). `dbts_c1`'s coded exact frame
  is 1.02 MB (`exact-decode-and-frame-memory-on-a-phone.md`:80), so "at most 2.15 MB" holds.
* **Numbers, recomputed (*derived*, from the page's inputs: 78-109 ms `dbts_b1` decode a decoder, three decoders,
  factors 1.385 / 1.271 and, without row 6's 0.478 ms of 10.553, 1.340 / 1.226).** 2.15 MB is 167, 79, 56, 44, 37, 28,
  28 ms at 103, 218, 309, 387, 468, 618, 625 Mbit/s; 25 frames a second of it is 430 Mbit/s; the link caps 22.5 at 387 and
  27.2 at 468; 19.9-22.5 -> 21.7-22.5 at 387; first pass 19.9-27.8 -> 21.7-30.3; frames here 20.5-28.7 -> 22.4-31.4,
  `dbts_c1` 72-102 -> 79-111; crossing 22.9-25 (26 %) on either gesture; 12.4 ms of 146-151; jump 105-146 -> 96-134,
  crossing for a decode under 81.6 ms, 11.6 % of the band; `dbts_c1` jump 29-42 -> 27-38; reopened `dbts_a1` 38-53 ms off
  0.45-0.63 s. All recompute. One nit: "unchanged under 344 Mbit/s" is 342 (19.87 slices a second × 17.2 Mbit).
* **Scope of the change.** Only the sections B1 and m1, m4-m7 touch, design.md's line (the verdict's wording moved) and
  the line doc; design.html's claim ("no reuse of a let-go frame's buffer is built") still holds. The jump and reopen rows
  were recomputed with m5's factors beyond the brief's letter: the same fact, rightly carried.
* **Line doc** on a scratch merge onto `claude/release-v0` (`2c2fc1849`, which the branch already contains): `docs/lines/client.md` 12 276 bytes of 12 288; the comment budget passes. The full gate was not run here (docs
  only). CI's `gate (product)` on `1e09c1d15` is red at `deploy/seccomp-uring.sh --check`, `curl: (22) ... error: 503`
  fetching the pinned profile: the network, not this diff; not re-run from here.

## Against the brief

* **B1 closed.** §2's first-pass row is split at ~430 Mbit/s, each half naming the links it holds at, labelled *derived*;
  the 387 case (partly decode-paced, link-capped under 25) is handled correctly.
* **The verdict is restated under the brief's rule as written**: a first pass is a common gesture, one gain may be seen in
  it, so the rule asks for the cell and no change; the crossing band is unchanged; the cell is said not to change but for
  the engine. Correct by the rule.
* **m1, m4, m5, m6, m7 taken**, one sentence each, true at the lines cited. The plain-prose paragraph matches.

## Minors (for the gathering row; none moves the verdict)

* m-a. **Which rate is one session's.** `link-conditions.md`'s own answer: one TCP stream to an off-net server "is closer
  to one session to a cloud PACS" and measures 27-85 at the country medians, Q75 at most 207. The fix quotes that range
  but sets the ~430 line against Ookla's multi-stream p90 alone, and the plain prose says "roughly the fastest tenth of
  phone speed tests on Wi-Fi". To a far server, 430 is past every country's one-stream Q75 (*derived*); it is reachable to
  a near server on fast Wi-Fi (Chromium's 6 MiB stream window binds no idle RTT there, `link-conditions.md` §4). One
  clause in §2's row and the prose: "to a near server; to a cloud region a single session rarely reaches it".
* m-b. **The jump in the verdict and the cell.** The recomputed jump row now crosses 100 ms in 12 % of the band, and a jump
  is a common gesture (`README.md` §Purpose, "low latency on every jump"); the verdict lists it with the untouched, and the
  cell's criterion names only the scroll. The same measurement decides it: add "or a cached `dbts_b1` decode that puts the jump within a
  tenth of 100 ms (a decode under about 82 ms)" to the reopening criterion, and the jump to design.md's line.
* m-c. The 344 above (342).
* m2 and m3 of the earlier review were left to the gathering row, as that review allowed.

## Verdict

B1 is closed, the verdict is restated under the brief's rule, the minors asked for are taken, and nothing else changed:
**ready to merge: `claude/frame-buffer-reuse`, `1e09c1d15`** (by the row that merges it, gate green on the merged tree;
CI's red here is a 503 at the seccomp fetch and wants a re-run). Not merged by this row. m-a, m-b, m-c go to the gathering
row with m2 and m3; no fix row, since none is a blocker.

**In plain words, for the owner.** The earlier review found that on very fast connections the first scroll through a
large tomosynthesis series is paced by decoding, not by the network, so reusing picture memory could show there too; the
fix now says so, with the connection speeds at which each case holds, and every number in it checks out. The conclusion
is unchanged: no code change, the ring of memory slots stays closed, and one measurement on an Android phone would
settle it. Two small corrections remain for later: that 430 Mbit/s is a speed one connection to a distant cloud server
rarely reaches (it is realistic only to a nearby server), and that a jump to a slice of that series could, at best, just
cross the 100 ms "instant" line too, which the same phone measurement would show.
