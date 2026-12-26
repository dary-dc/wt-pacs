# RELAY-FIRST-PICTURE-CAUSE-REVIEW: findings (2026-12-26, blind)

Reviewed: `claude/relay-first-picture` `35379e6c1..576abb791` (PR 1002, base `claude/page-whole-phone-kit`).

## What holds

* **Order.** The theory and protocol (`c2124fd4b`, 16:42:14 UTC) are an ancestor of the run's commit; run 51977163871
  (`relay-first-picture.yml`, created 16:43:06 at `43775fe40`) is one job on one runner (`ubuntu-24.04`, 16:43–17:00).
  `git diff c2124fd4b 576abb791` on the page adds §Results only: theory, prediction and rules untouched.
* **Rows recomputed.** `first_picture.py` on the committed `run-51977163871/` gives `first-picture.jsonl` byte for byte.
  Every figure in §Results re-derived from it: (a) − (b) −212, −4, +384, −421; segments as tabled; QUIC connected 3–5 ms,
  first stream 7–12, frame read 226–268, flushed 2–6; first frame painted is frame 0 in all four (a) visits.
  `rows.jsonl`: 8 of 8 counted, no void, no kill; each (a) visit `udp.unconnected 1`, each (b) `connected 1`.
* **Arms interleaved** on the one emulator, one machine; order own→relay in rounds 1, 3, 4, relay→own in 2 (m1).
* **The cause read in the code** at `576abb791`: `lab/loopback-relay/src/lib.rs` `media` → `read_envelope` reads the whole
  envelope, then `chunks(MESSAGE_BYTES)`; the writer logs "to the page" after `flush`. The page's stamps
  (`lab/viewer/hooks.js` `firstPicture`) and the relay's log share the device's clock.
* **Tests.** `first_picture_test.py` 3 pass; three mutants (difference's sign, the segment not less the one before, the
  relay stamp not less `issuedAt`) each fail one test. **Rules**: workflow `push` to the row's branch only,
  `contents: read`, no secret, actions pinned by commit; only `lab/`, `docs/` and the new workflow touched.
* **Merge** onto `claude/page-whole-phone-kit` (now `eebbe38fc`, two commits past the base) in a scratch tree: clean;
  every line doc under 12 288 bytes; `check_links.py` 5 unresolved and `comment_budget.sh` 1 file over
  (`lab/viewer-shell/serve.sh`), the same on the kit's tip alone. **Gate**: not run (this container has no WASM build);
  CI ran no gate (PR 1002's base is not a release branch: no check runs on `576abb791`).

## Blocker

**B1. The relay's cost is attributed to the wrong mechanism, and its size and slow-link growth do not follow.**
(1) *The segment is cut at different points in the two arms.* The page's own theory table says (a)'s `sessionOpen` is
the WebSocket's `onopen` on loopback, "before the relay dials", while (b)'s comes after QUIC and CONNECT. So the relay's
dial and opening ask move out of "to `sessionOpen`" (−42 to −75) into "to the last byte" (+29 to +145). Measured from
`dial` to the last byte, the transport's whole share, (a) − (b) is **+2, +94, −21, +22 ms** (*derived* from
`first-picture.jsonl`): both signs, mean +24. "The one segment of one sign" is the cut, not the relay.
(2) *Store-and-forward at one hop adds the second hop's delivery, not the first's.* Decoding waits for the last byte in
both arms (`decoded` follows `last byte` in all 8 visits), so holding the envelope adds only what comes after the relay's
last read: the page's last byte less the relay's "frame 0" line is **46, 39, 25, 43 ms** (*derived*, one clock). The
theory row's "one more frame's time … about 0.12 s" and the verdict's "accounts for" are the first hop's wire time,
which (b) pays too. The same tail on a slower link: the "1.21 MB at 5 MB/s is 0.24 s" line is wrong (*theory*).
*Asks:* §Results' verdict, the reader's cost and the plain words restated on the dial-to-last-byte split and the 25–46 ms
tail; the theory row's error corrected in place, dated (not dropped); `page-whole-phone-cost.md`'s "the relay's share
29 to 145 ms" likewise; nothing rerun. RELAY-FORWARD-AS-READ's brief rests on (2): its cost is that tail, and its
prediction is read from `dial` (noted in its brief).

## Minors

* **m1.** The seeded order put (b) first in 3 of 4 rounds; with 4 rounds a page-start warm-up favouring the second
  visit cannot be ruled out. Say it in the fixtures.
* **m2.** "The page's start and the software paint each swing 0.3 to 0.6 s between visits of either arm": within an
  arm, `to dial` swings 0.62 s in (b) and 0.14 s in (a), paint 0.18 s and 0.29 s; decode, unnamed, swings 0.18 and
  0.34 s. Give each segment's range per arm as the rows show it.
* **m3.** "The dry run's 0.8 to 1.0 s was this emulator's own spread" is an inference from another run's visits (the
  widest gap here is 0.42 s): label it *theory*.
