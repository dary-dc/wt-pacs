# FRAMES-OVER-HTTP3-DESIGN-REVIEW (2026-12-23)

Blind review of `claude/frames-over-http3-design` at `90f7cf3ba` (draft PR 701), page
`docs/transport/evidence/frames-over-http3.md`. The reviewer wrote none of it. The advocate for (a), WebTransport alone,
wrote [`advocate.md`](advocate.md) before reading the page's Results or Verdict (a separate session, pushed at `7e1ebcd9b`).

## What was checked, and how

| check | how | finding |
| --- | --- | --- |
| page pushed before the first counted run | `e8aec4745` (01:44:55Z) is an ancestor of `dbdc319c5`, the head of run 51221367734 (created 01:45:07Z); `git diff e8aec4745 90f7cf3ba` on the page has no removed line | holds: the rule, predictions and refutations are as registered; Results and Verdict are additions only |
| rows are what the page says | 30 rows in `handover.jsonl` and `rounds.jsonl`, 0 `drop_void` | holds |
| the counts recomputed | own script (switch windows from `handover.jsonl` on the emulator clock + 352 ms from `clocks.txt`; moves and new connections from `lab-get.jsonl`), not `handover.py` | `fetch-fill` moved 10/10 drops, 10/10 returns; `fetch` moved 10/10 drops, 5 moved + 5 new connection at returns; open `GET` at the stamp (page `gets`) 3 of 10 drops, 3 of 10 returns, all 3 returns among the moved: the page's 9 "moved with none open" (7 + 2) recomputed. `built`: 3 sessions in each round's span (`path.jsonl`), every switch `closed_by: error`, the re-dial after the close 20/20 (`order.jsonl`; at round 1 and 8's drop `ready` is not recorded, the dial's index still after the close) |
| the handover's parts from their sources | `design.md` l.132, `network-change.md` l.112, 147, 199, 214, 218, `fill-cut-cost.md` table | 1.6–2.7 s, 0.10–0.28 s, `S + D_os + R + X(f)`, "at most 1.5–2.6 s", 0.10–0.55 s (the bold medians 100.5–551.1 ms) all as sourced; one wording slip, m1 |
| the stand-in's limits kept out of claims | every derived time on the page and in the plain-words paragraph | holds: the emulator times (0.35–0.49 s, 4.1–4.7 s, 1.00–1.18 s) are each "an order on this runner, never a phone's"; the pace is named as not a link; no reader's wait is claimed |
| code: tests rerun | `cargo test -p series-server --features lab-get -- lab_get get_path` (8 pass); `python3 -m unittest handover_test emulator_networks_test` (OK) | holds |
| mutants redone | `under()` admitting `..` → `a_path_outside_the_root_is_refused` fails; `in_flight` never true → 2 `handover_test` failures | killed |
| nothing outside the brief | server diff against `claude/release-v0`: every product line behind `#[cfg(feature = "lab-get")]`, the gate step added; `comment_budget.sh` ok | holds; m4 |

## The advocate's case, against the verdict

The emulator verdict, "the fill moves", stands: it is behaviour, the advocate does not dispute it, and the rows give it.
The advocate's case lands on the **recommendation**. Its strongest points:

* (a) has two answers to a network change already in the client, off by default: `cfg.networkChange` `"redial"` or
  `"recycle"`, "a session dialled at a network change" (`client/transport/consumer.js` l.38, `downloader.js` l.645–647,
  "The lab's answers to a network change ... off unless asked"). The page's options table and handover table do not name
  them, and its smallest trial sets `fetch-fill` against `built`, i.e. (a) as shipped, not (a) at its best.
* The page's refutation, "the reader's longest wait at the drop not shorter than WebTransport's 1.6–2.7 s", compares a
  new sitting to the 2026-12-10 phone rows of (a) by default, not to an interleaved (a) arm.
* The advocate's own loss condition (advocate.md §4): (b) wins if, on the phone, interleaved against (a) at its best, the
  fill's longest wait at a Wi-Fi drop is shorter in most rounds. That is the trial the page should register.
* Where the advocate's case is weakest (its §10): if the phone's noticing dominates the wait, re-dialling on the OS event
  may not reach it and (b) wins on Android. That is what the trial decides; it is not a reason to skip the arm.

## Findings

**B1 (blocker, the recommendation; §Reviews "is any arm below its best").** The smallest trial and its refutation set (b)
against (a) as shipped. Fix: name `networkChange` `redial`/`recycle` as (a) at its best in the options and handover tables
(sourced to the client lines above and `network-change.md` §6, l.152, l.265); the trial interleaves `built`, `built&change=redial` and
`built&change=recycle` (the lab page's keys for `cfg.networkChange`, `network-change.md` §6 l.265), and `fetch-fill`; the
refutation reads (b) against the best (a) arm of the same sitting, not against the 12-10 rows.

**Minors** (gathered into the fix row, since it exists):

* m1: §What a handover costs, row (a): "1.6–2.7 s ... of which the dial 0.10–0.28 s, the rest ... 1.5–2.8 s" — the parts are
  of switch → re-dialled session ready, 1.77–2.90 s (`network-change.md` l.199, l.218), not of the reader's 1.6–2.7 s
  (1.5–2.8 + 0.10–0.28 exceeds it). Say which whole they split.
* m2: `docs/lines/transport.md` is 12 945 bytes on the branch and on its merge onto `claude/release-v0` `d38be878b`, over the
  gate's 12 288.
* m3: "50–100 client lines" in the Recommendation has no derivation on the page (the table gives `fetch-range.js`, 38 lines);
  derive it or label it an estimate.
* m4: `server/src/transport/lab_get.rs` is the `claude/htj2k-transports` file copied and extended (+181 −31), not merged
  from it: say so on the page, so the two branches' later merge is expected to conflict there.

Not ready to merge: B1. Fix rows FRAMES-OVER-HTTP3-DESIGN-FIX and its review appended; FETCH-FILL-PHONE-TOOLS's brief
told to carry the (a)-at-best arm.

## For the owner, in plain words

The emulator test was run as promised and its numbers check out: the background download over HTTP/3 survived every
Wi-Fi loss and return, and our WebTransport session died each time. The weak spot is the next step it proposes. It
would compare the new path on your phone against WebTransport as it ships today. But the client already has a switch,
off by default, that reconnects as soon as the phone reports a network change. The fair test puts that one in the race
too, in the same sitting. If the new path still wins, the second wire has earned its place. If it doesn't, flipping a
setting is enough.
