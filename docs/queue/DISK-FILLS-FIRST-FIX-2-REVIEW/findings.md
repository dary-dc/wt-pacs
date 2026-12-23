# DISK-FILLS-FIRST-FIX-2-REVIEW: findings

Blind review (`docs/queue-measure-2026-12-22.md`), 2026-12-23, of draft PR 678's second fix: `claude/disk-fills-first`
`e121c3e24..afa040b2c` (one commit) against `docs/queue/DISK-FILLS-FIRST-FIX-REVIEW/findings.md` B1 and m1. The
reviewer wrote none of the page, its fixes or the findings.

## What was checked, and how

* **Nothing else changed.** `git diff --stat e121c3e24 afa040b2c`: `what-binds-first.md` (§3 *Measured beside it*, one
  cell of §What the runs add) and one line of `docs/lines/codecs.md` ("refixed 12-23"). No code, nothing rerun.
* **The quotes, verbatim** (`docs/transport/link-conditions.md` on the branch, whitespace folded): "It is +0.7–1.4 % at
  18 Mbit/s behind 360 and 800 ms FIFOs, and +5–11 % at 103 Mbit/s behind 20 ms and CoDel" found, starting at line 288;
  "an ask 0.3–2.1 s sooner and 1.5–4.5 MB less server memory a session, against a fill 30–210 ms longer" found, lines
  296–297; "a trade-off, not adopted" (243); "**174 of 320 runs were `VOID`**" (250); "**309 Mbit/s is past this
  host's ceiling**" (252).
* **The figures against the source's table** (measured there, row 171): RSS where the window binds at 103 Mbit/s,
  9.4 → 6.0 (46 ms, FIFO 20), 9.4 → 6.7 (46, CoDel), 9.5 → 7.2 (92, FIFO 20), 9.7 → 7.9 (92, CoDel): each matches; 8 of
  16 bold cells matches; the struck "+0.7 to +0.9 %" is the 18 Mbit/s, 46 ms, 360 and 800 ms cells, as the note says;
  "about tenfold" is +5–11 % against +0.7–0.9 %, 6–12× (derived).
* **m1.** The clause names the fewest-sessions cell as the baseline, 1.0 by construction, and a reading under 1 as the
  advice shrunk, pointing to §4 item 4, which is the shortening of the advice (line 208). Closed.
* **No stale figure left:** grep for "0.9 %", "0.7 to", "under 1 %" over `docs/disk-access`, `docs/adr`, the line doc:
  only the struck text. The ADR quotes no fill cost.
* **Gate:** `claude/disk-readers` is an ancestor, so the merge is the tip; the line-doc size step passes there
  (`codecs.md` 12 286 bytes, under 12 288); `comment_budget.sh` passes; `scripts/gate.sh --brief --quick` stops at its
  prerequisites (no `client/transport/wasm/pkg/transport_wasm_bg.wasm` in this container), as the earlier rows':
  [`gate.log`](gate.log). No CI runs on this branch (not `claude/release-*`).

## Blocker

None.

## Minor (wording; for the end-of-file minors row, no fix row)

* **m1.** PR 678's body does not name this fix and still reads "not to be merged without DISK-FILLS-FIRST-FIX-REVIEW".
* **n1.** The rule's quote is cited at line 297; it begins on 296. The line doc is 2 bytes under its size: any added
  word there needs a trim.

## Verdict

B1 and m1 closed as the findings asked, every quote found verbatim, nothing else changed. Ready to merge:
`claude/disk-fills-first`, `afa040b2c` (PR 678, into `claude/disk-readers`).
