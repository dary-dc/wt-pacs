# RELAY-HOP-COST-FIX-REVIEW: `claude/relay-hop-cost` at `d487a748b` (PR 611)

Blind review, 2026-12-22, by a session that wrote none of the work (authors VGsr1Zjc, sGr2EmxM, HyKcZMsE; this one 5p1ySR8C).
Read against `docs/queue-measure-2026-12-22.md` §RELAY-HOP-COST-FIX and §Reviews, and `RELAY-HOP-COST-REVIEW/findings.md`.

## Scope of the fix (checked)

`git diff 269a3f1e5 d487a748b`: one commit, four files, +42 −27: `docs/native/evidence/relayed-page-cost.md`,
`lab/loopback-relay/README.md` (one path), `lab/loopback-relay/summarize.py` (the log read), `docs/lines/native.md` (B2's link
and the line's dated entry). No product code, no rows, no protocol section beyond the in-place correction. Nothing else changed.

## Each finding

* **B1 closed.** Corrected in place, dated "*Corrected 2026-12-22, on review*", in all four places: §Predictions (line 76–80),
  the Results bullet (125–129), the verdict (147–149), the plain words (164–167); "as predicted" dropped. Each names the cause
  (the direct arm's `want` a round trip after its CONNECT) and the theory: `docs/WIRE.md` §The raw QUIC mapping, row *the opening
  ask*, verbatim at line 454: "the client's first FoD message rides its first 1-RTT flight, the flight a WebTransport client's
  CONNECT rides, so it reaches the server when `?ask=` does: a cold fill's first frame ties". Labelled theory, "not measured here".
  The table's measured column stays, which is right: the rows are what they are. No rerun, as the brief allows.
* **B2 closed.** `scripts/check_links.py` here: 5 unresolved at `269a3f1e5`, 3 at `d487a748b`; the 3 left are
  `docs/av1/queue.md:180` and `docs/cloud-queue.md:9,230`, untouched by the branch and resolved only through git history, which
  this shallow clone lacks. CI's gate at `d487a748b` (run 50951795544): "0 unresolved", gate **success**, deploy success.
* **m1 closed.** Recomputed with `summarize.py` from the committed rows: interval tops 1.021, 1.018, 1.020 (the three cells'
  1.8–2.1 %) and 1.045 at 200 Mbit 0 % (1.053 at 20 rounds, the table's note); "the fill's median costs at most 1.6 %" is 1.016.
  The verdict now says "the fill's medians tie within 2 % (every interval below the 5 % bound)".
* **m2 closed.** "The relayed arm's extra", holding the hop and quinn against Chromium's QUIC, "not split here"; the phone
  paragraph follows ("that 2.2 ms").
* **m3 closed.** Beside the table: seeds and order 1–20 reused, rounds restarting at 0, pooled after the undecided look, "the
  40-round interval does not correct for that look".
* **m4 closed, mutated.** `summarize.py` reads `link-<cell>.log` and every `link-<cell>-*.log`. Mutant (copy of the rows, `VOID`
  appended to `link-200000-20-0-more.log` only): the fix prints `verdict: void (host)` for that cell and `ties` for the rest;
  `269a3f1e5`'s `summarize.py` on the same copy prints `ties`. Unmutated, the fix reprints the page's table exactly.

## Nits (no blocker; for whoever next touches the line)

* **n1.** `docs/lines/native.md:36` still owes "the gate's run on CI"; it ran green at `d487a748b` (run 50951795544).
* **n2.** B2's link to the native design is an absolute URL into `claude/lab-tools`; it goes stale when that branch moves or
  merges, and wants a relative link once PR 601 is in the same tree.

## Not run here

`scripts/gate.sh` (this container has no `wasm-pack`, and the clone is shallow); CI's gate at the tip read instead.

## Ends

ready to merge: claude/relay-hop-cost, d487a748b (into `claude/release-v0`, by whoever the merge rules name; not merged here).
