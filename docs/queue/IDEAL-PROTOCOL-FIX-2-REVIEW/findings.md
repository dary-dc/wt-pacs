# IDEAL-PROTOCOL-FIX-2-REVIEW: findings

Blind review (2026-12-23) of IDEAL-PROTOCOL-FIX-2: `docs/design/protocol.md` and `docs/lines/transport.md` on
`claude/ideal-protocol`, `842fa01d4..e4cbc572e` (PR 763), against `docs/queue/IDEAL-PROTOCOL-FIX-REVIEW/findings.md`
and the fix row's plan. Docs only; nothing built or run. No blocker, one minor.

## Closed, checked

* **B1**: §4's *Bytes sent for each byte needed* bullet states the upper bound as **equal** under the `askDepth` cap,
  "at most `askDepth` = 4 stale frames a jump under A, B and C, up to 1 + 4/65 ≈ 1.06" (recomputed: 1.0615, derived);
  C's and B's gain is "only the stale asks A's server still holds unwritten when the jump lands … about the one frame
  being read … (theory, read; not measured)"; "1.00 under all three on `dbts_a1`" kept. "1.046" appears nowhere in
  the page. Sources read at `e4cbc572e`: `server/README.md` §The loop ("`pipeline.serve(frame, next) = read, then
  write`"), `server/src/transport/link.rs:223` `uni.write_all_chunks(&mut [head, body]).await`, `docs/WIRE.md`
  §Proposed's 6 MiB of credit. Carried to the one-screen recommendation (line 37) and the owner's paragraph ("It saves
  little … at most about the one frame it is reading"); the table row *asks the server holds when the want moves* holds
  unchanged and stays true.
* **m1**: B's bytes recomputed (`len` of §2's form + 4 B length, derived): without `have` 47 (`dir` 0 or 1), 48
  (`dir` −1), 49 (`dir` −1, four-digit `at`); with `have` `[[0,55]]` 63–65. The page's 47–49 and 63–65 match, in the
  one-screen table, §4's cell and B's advocate; no "58–60" or "64–65" left. C's `mix` over B: 74 − 49 = 25 to
  102 − 47 = 55, the page's 25–55 B.
* **m2**: "the ADR's second argument (… "a **second, competing**" scheme)" quoted verbatim from
  `reject-server-ordering.md` line 38.
* **m3**: §4 *Latency*: "Under A the wanted frame waits behind the old asks not yet written; under C and B it passes them".
* **Nothing else changed**: the diff's hunks are lines 26, 175, 294 and 287 (m1), 37, 199–209 and 311–313 (B1),
  210 (m3), 216 (m2), and the line doc's one entry.
* Scratch merge onto `claude/release-v0` clean: `scripts/check_links.py` 3 unresolved, the base's 3; every line doc
  within 12 288 B (`transport.md` 12 283 B). Gate not run: docs only.

## Minor (gathered at the end per §Rules of this file, no fix row)

* **m1** Three edited prose lines (210, 216, 311) run to 154–211 characters where the prose around them wraps at about 120 (tables aside).

ready to merge: claude/ideal-protocol, e4cbc572e
