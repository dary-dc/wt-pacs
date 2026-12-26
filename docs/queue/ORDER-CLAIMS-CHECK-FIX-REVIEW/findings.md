# ORDER-CLAIMS-CHECK-FIX, reviewed

*ORDER-CLAIMS-CHECK-FIX-REVIEW, 2026-12-26, blind (this session wrote none of the work), as §Reviews of
`docs/queue-measure-2026-12-22.md`: B1, m1, m2 of `docs/queue/ORDER-CLAIMS-CHECK-REVIEW/findings.md` closed as asked, the
new rows recomputed, any new check mutated, nothing else changed.*

Read: `claude/order-claims-check` `18e141cd9..65e9177d2` (draft PR 936 into `claude/release-v0`, head `65e9177d2`); the page
`docs/queue/ORDER-CLAIMS-CHECK/page.md` `201570440..f8707e842`; the check's status-file summary; PR 937 unchanged at `f7602318a`.

**Fixtures and limits** (the check's, unchanged): one 120-frame series, window 24, D_min 4, a tick one whole frame on the
wire, no round trip, no loss, no WebSocket, a begun frame sent whole; real controller and store in every arm, real
downloader for `ships` and `newest`, modelled for `named` and `list`. **Behaviour and order only; nothing timed.**

## Rerun

* `lab/ask-order/trace.mjs`, four rules × written 4, 2, 1: twelve rows, equal to the committed `rows.jsonl` keyed by
  (rule, written). The four earlier gestures and `owedForever` equal `18e141cd9`'s rows in every row, `owedAtStart` aside.
* B1 reproduced (**measured**, model server): jump from rest, head's wait, written 4 (2, 1): ships 1 (1, 1), newest 24 (24, 1),
  named 1, list 1. `newest 4 --trace` lands 62 63 64 58 65 … 54 77 59 61 60: the head lands 24th.
* Under `newest` at written 2 and 1 the page starts the rest jump with 1 and 2 asks counted owed (dropped in the fast
  scroll) and sends 3 and 2 asks; at written 1 the head is on the wire before the next ask, so 1. Both said on the page.
* Every cell of the evidence's and the page's tables recomputed from the rows; 72 of 76 asks farther than every owed recomputes.
* m2: every drawn example matched against `--trace` at written 4 (fast scroll stops on 40; `named` drops nothing at the
  jump, `list` drops 52–57; the rest jump). All match.
* No new test, as the brief allows: the B1 page claim (four asks in one pass, in the want's order) is pinned by *the first
  four asks are the want's first four*. Mutant redone: the batch reversed in `serveWant` fails it (`42,39,41,40`); reverted.
* Gate: `claude/release-v0` `2c2fc1849` merged with the branch `--no-ff` (scratch `a7b45f3e4`): `gate.sh --quick --brief`
  stops at prerequisites (no `transport_wasm_bg.wasm`, no `wasm-pack`; a worker installs nothing; log `gate.log` here). By
  hand on that tree: comment budget ok, line docs within 12 288 bytes, the gate's 44 node test scripts pass. CI did not run.
* Nothing else changed: the branch touches only `lab/ask-order/` (trace, rows), `docs/transport/evidence/ask-order.md` and
  `docs/lines/transport.md`; the ledger only the page and the check's status file. m3 is written as **theory**, as asked.

## Findings

No blocker.

**m1 (minor, wording).** The *passed stops* column says "stops never held apart" and gives `newest` "3 never held", but
`named` and `list` at written 4 also have one passed stop never held (`fast.neverHeld` 1) and their cells do not say it.
For the gathering row; no fix row.

## Verdict

B1, m1, m2 closed as the findings asked. Ready to merge: `claude/order-claims-check`, `65e9177d2` (PR 936); PR 937
(`claude/order-claims-write-ahead`, `f7602318a`) as the earlier review found it. Not merged (the row's rule).

## For the owner, in plain words

The fix did what the review asked, and the numbers come out the same when run again. The check now tries both kinds of
jump: right after a fast scroll, when your rule (newest request first) helps a little, and from rest, the usual one,
when it hurts badly: your image waits 24 image-times instead of 1, because the page asks four images at once and your
rule serves them backwards while each new request jumps the queue. The same small addition repairs both: each request
saying which view it belongs to, or the whole list. Its one cost is that images you scroll past arrive a little later.
