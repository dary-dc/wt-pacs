# LIST-IN-THE-PRODUCT-BRANCH-REVIEW: findings

Blind review, 2026-12-26, of `claude/list-in-the-product` at `9efbea46d` (draft PR 1039 into `claude/release-next`,
base `1a5f52324`, which is that branch's tip). Read against the row's brief (amended 12-26 18:55), its plan, and
`docs/queue/LIST-PROPOSAL/page.md` §1, §2, §6 as LIST-PROPOSAL-FIX left it. Labels: **read** (code read at the commit),
**rerun** (run here), **theory** (argued, not run). Nothing timed.

## Rerun

* `cargo test -p series-server`: 216 pass; `--features lab-levers`: 241 pass; `-p fod`: 8 pass (the builder's counts).
* TS client: `build.sh` rebuilds `dist/session.js` to its pin; `test/run.mjs` all pass; `product_test.sh` ok; `tsc` typed.
* `downloader.test.mjs`, `consumer.test.mjs` ok; comment budget ok; `patch_crate.sh quinn --check` and its test ok.
* `check_links.py`: 3 unresolved, the same 3 at the base. `docs/lines/transport.md` is 12 288 bytes, at the limit.
* `scripts/gate.sh --brief --log` stops at its prerequisites (`client/transport/wasm/pkg` missing; nothing installed):
  `gate.log` here. CI does not run on a PR into `claude/release-next`.

## Mutants redone (rerun; each against the whole `series-server` or `downloader` suite)

| mutant | result |
| --- | --- |
| the bound applied without a list (`.filter(listed)` dropped) | killed (`an_ask_finishes_ahead_of_the_fill_queued_before_it`) |
| walk does not skip open frames | killed (planner and server tests) |
| walk does not skip delivered frames | killed (`a_frame_delivered_is_not_served_again_by_a_want_that_crossed_it`) |
| a message does not end the bound's wait | killed (`a_want_arriving_while_the_bound_holds_is_begun_at_once`) |
| `>=` as `>` in `begin_after` | killed |
| `--list-default` ignored | killed (`the_accept_says_list_only_when_offered_or_by_default`) |
| **`list` not written on the opening-ask path** (`if list && write_fod_msg` → `if false && …`) | **survives** |
| **a frame stopped during its write recorded as delivered** | **survives** |
| page: the list not sent (`listed()` branch of `serveWant` dropped) | killed |
| page: the server's word not acted on (`onList` empty) | killed |
| **page: `issueFill` not routed to the list under `listed()`** | **survives** |
| **page: frames a list drops kept in `wanted`** | **survives** |

## Blockers

**B1 — the newest list does not outrank what older lists began (read; theory for its cost).** The walk serves with
`Next::Tiles`, so `pipeline.serve` writes with `ask = true` and `Media::rank` gives `take_ask_priority`: "earlier asks
above later ones" (`link.rs` 258–263). Every frame of a later want is therefore ranked *below* every frame begun under an
earlier one. The proposal's server rule is the opposite (§1's figure: "keep the newest list only; serve it in its order;
a frame it no longer names: … else ranked last"; §2 carries `Ranks::take` and drops only `Ranks::raise` and
`WantRanks::step`). This is the small-jump cause's first half (`list-small-jump.md`: the head "ranked under all of them …
26 sent ahead, none overtaken, 0.87 s in quinn"), here bounded by the bound rather than removed: when a list arrives
while the bound holds, unsent bytes are at least cwnd and all of them outrank the new head (theory: at least about one
cwnd's sending time, of the order of a round trip, added to the jump). The result's "the small-jump rank repair has no
object: no raise, no rank by want here" does not hold: the object is the rank of a new want's frames against begun ones,
which `Ranks::take` sets and this build does not. The form built is the bounded trial's **L** ranking ("L's walk at the
asks' rank", LIST-OPENING-REDIALS-CAUSE's Result), which lost the small-frame jump at r150 (1 182 against 794 ms,
measured); the message-ends-wait repair was measured only on LR with `Ranks::take` (`list-jump-begin.md` §3), so this
build's jump is unmeasured. *Fix, simplest form:* the walk ranks its frames by want: a band per want above every earlier
want's, and inside it the frame's place in the want (`Ranks::take` without `raise`, `unplaced` and the lab lever), used
only for walk frames; asks keep `take_ask_priority`. Removes the claim in `docs/WIRE.md` §The list "at the asks' rank".
Test: two wants, the second's head ranked above the first's begun frames; mutated by restoring the asks' rank.

**B2 — under the list the keep part is never fetched (read).** `serveWant` returns at `if (listed()) return void
sendWant(wire)` before `if (head === undefined) return void serveKeep()`, the only call of `serveKeep`, and `wire` holds
only the decode order (`order`), never `keepOrder`. So with `?list=1`, or on every page under `--list-default`, the
presets *Wider* (`keepMs: 10_000`) and *Whole series* (`keepMs: Infinity`) keep nothing past the decoded frames: "Whole
series: every frame kept on this device" silently stops holding. Neither the result, `docs/WIRE.md` §The list nor any
test says so (no test runs a keep preset under the list). *Fix, simplest form, one of:* the list carries the keep part
after the decode part, as far as `serveKeep`'s goodput × `keepMs` reaches and the cache has room (the proposal's "every
frame wanted and not held"); or the page does not take the list under a preset with `keepMs > 0`, said in WIRE.md and the
preset's note. The fix names which and why; a test either way, mutated.

## Major

**M1 — an old WASM-client page stops reading control under `--list-default` (read).** The WASM client's
`pump_control` (`client/transport/wasm/src/session.rs` 503–513) `break`s on any decode error; an old page's `fod` has no
`List` variant, so `{"op":"list"}` ends its control reader and every later `frame_error` is lost (a refused frame then
waits for its timeout). The TS client's `onControl` ignores unknown ops, so it is safe. The brief's "old pages against the
new server: a test each" is met only for the TS client and only without `--list-default`. *Fix:* say it in WIRE.md
(`--list-default` assumes no WASM-client page older than this commit) or send `list` only to a dial that offered it,
and test an old decoder (the base's `FodMsg`) against the server's first control message under `--list-default`.

**M2 — four mutants survive (rerun, table above).** The opening-ask dial path, the product's usual one under the
default preset, has no test that `list` is said there; a stop during the write is not pinned as a stop; the page's
`issueFill` routing and the pruning of dropped frames from `wanted` are untested. A test each, mutated.

**M3 — "with it off every byte on the wire is today's, shown by the old trace": no trace.** The brief asks for the old
trace; the result says it was not run and rests on unchanged tests and the code. My reading agrees that with the switch
off the page's URL, messages and the server's writes are today's (the server's added work is bookkeeping: `OpenFrames`
and `begin_after` read only when listed), but the brief's evidence is owed: the viewer's check, switch off, with the
frames and FoD messages each side logs, against the base's.

## Minor (for the gathering row)

* m1 `link.rs`: `send_frame`'s doc comment ("`body` is the whole codestream … `media/frame_pool.rs`") now sits on
  `open_frames`; `send_frame` has lost its own.
* m2 `walk_step`'s read-ahead names (`next`) include delivered frames the walk will pass over.
* m3 the bound is read every 1 ms while it holds: a wake a millisecond per listed session (theory: cheap for one
  reader, not costed for many).
* m4 lines not recounted here; the result's +230 / −11 product lines are the builder's.

## Not in scope, said

LIST-UNDER-CUBIC started at 23:21 on `9efbea46d`, before these findings: its cells measure the asks'-rank walk of B1.
The fix's review says whether its deciding cells need a rerun on the fixed tip.
