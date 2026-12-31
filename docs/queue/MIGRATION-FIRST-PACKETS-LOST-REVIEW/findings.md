# MIGRATION-FIRST-PACKETS-LOST-REVIEW: findings

Blind review of §8 of `docs/transport/evidence/migration-by-the-system.md`, the README's third table and the five
`lost-*`/`writes-slowly` cases in `lab/migration/`, on `claude/migration-what-decides-it` at `c3d531cf2e` (PR 1105).
Run first, then read. The reviewer wrote none of the work.

*Fixture:* another cloud container, Linux 6.18, veth, no delay, debug build of `lab/migration` at `c3d531cf2e`,
quinn 0.11.11 / quinn-proto 0.11.19, `nft` present, iproute2 installed with apt. Behaviour only, no times quoted as a
phone's. Raw rows beside this file: `rerun.txt`, `watcher.txt`, `mutants.txt`.

## What was run (*measured*)

* The five cases, 5 runs each, 25 side by side: 24 of 25 pass. **`lost-keep-alive` 4 of 5** (run 3: `given_up` false,
  the rest of its facts as expected). `lost-owed-ack` 5 of 5 moved first and timed out (the page's rows: 6 of 15).
* `lost-keep-alive` again, 2 × 10 runs: 20 of 20 pass. Then 3 × 15 runs with a scratch build that also reads the
  client's address every 1 ms beside the 10 ms tick: 45 of 45 pass, the tick and the 1 ms reader saw the same moves and
  returns in every run. Together: 1 failure in 70 runs of `lost-keep-alive`.
* The page's numbers recompute exactly from its rows (`rows/2026-12-31-first-packets-lost.txt`): back 3.07–3.09 s after
  the move, again 0.36–0.93 s (writes) and 0.93–1.34 s (keep-alive), the waits, the drop's counts, 6 of 15, 9 of 20 moved
  within 44 ms of the cut, 164–210 packets let through in the control. The rerun lands in the same ranges for every case
  except `lost-keep-alive`'s (below, m5).

## The brief's questions

* **Was the first flight really dropped, and only it?** Yes. In the rerun the `nft` output rule dropped 2 packets,
  2,582 bytes (6 in `lost-padded`), and nothing else: the server sends nothing over `lte` before the move, and the rule
  is gone 2 s after the cut. The input rule counts the client's packets arriving (6–12 a run). The 2,582 bytes are 2 ×
  1,263 bytes of UDP payload, the phone's 2,526 (*derived*, + 28 bytes of headers each).
* **Does the fourth case count only cuts that moved first?** It counts only those, but nothing makes it count any: B1.
* **Each sentence on quinn at 0.11.19:** found, with two wordings to correct (m1, m2). `:3238` and `paths.rs:160` are
  verbatim; "path validation failed" is at `:1223`; padding is `sent.requires_padding = true` (`:3243`).
* **Each RFC quote verbatim:** "three times the amount of data received from that address" is RFC 9000 §8's opening,
  verbatim ("an endpoint MUST limit the amount of data it sends to the unvalidated address to three times the amount of
  data received from that address").
* **Does §8 decide anything it should not?** No. "What to take from it" keeps the owner's conclusion; the native
  keep-alive's options are tabled, "none chosen", each figure labelled measured or derived.

## Blockers

**B1. `lost-owed-ack` passes with no run counted.** A run that did not move prints `stayed` and exits 0, and nothing
asks that any run moved, nor that a `stayed` run's client really sent nothing. Mutant M4 (the `nft` verdict on what the
server *receives* over `lte`, so the owed acknowledgement is lost): 5 of 5 `stayed`, `run.sh` exits 0, though each
hold counted the client's packet arriving (1 packet, 65 bytes). In the page's 9 genuine `stayed` runs the hold counted
nothing received. *Simplest fix:* a `stayed` `lost-owed-ack` run fails when its hold counted a packet received on
`lte` (one condition in `run.sh`'s verdict); and `run.sh` fails a `lost-owed-ack` batch in which no run moved.

**B2. "Given up" is a sample, and the case asserts it.** The server reads its client's address only at its 10 ms send
tick (§8 says so), and `given_up` is "a return was seen at a tick". One `lost-keep-alive` run in 70 failed on it:
`PATH_CHALLENGE sent 4` as in every given-up run, the client's longest wait 3,105 ms (the 3.07 s timer plus 35 ms).
Two readings fit, and the rows cannot tell them apart: a return and a new move inside one tick (the next client packet
came 0.02–1.49 s after a return in the rerun, so a gap under 10 ms is about 1 in 150, *derived*), or a validation just
before the timer. The row's own plan named the means: quinn's own log (`trace!("migration initiated")`, `:3064`;
`debug!("path validation failed")`, `:1223`), which the cases do not read. *Simplest fix:* count those two lines from
quinn's log in the server's output (`tracing-subscriber` is already in the release's lock) and assert the count, not the
sample; keep the tick's timeline as the times. Rerun `lost-keep-alive` until the failure recurs or 100 runs pass, and
say which reading it was.

## Minors (wording, at no cost in the fix row)

* **m1.** §8 item 1: the timer is `3 * cmp::max(self.pto(SpaceId::Data), prev_pto)` (`:3101`), three times the larger of
  the new path's and the previous path's probe timeout, not "three probe timeouts"; 3.07 s here because the old path's
  is smaller (veth).
* **m2.** "0.11.14 has the same lines": the same code, at other lines (`mod.rs:3088`, `:3222`, `:1202`; `paths.rs:154`).
* **m3.** "under the 861 that would let it send again (2,582 / 3)": quinn counts UDP payload (`total_recvd`, `:1147`) and sends once three times that exceeds what it sent ("If there is any anti-amplification budget left,
  we always allow a full MTU to be sent", `:593–594`). In payload the bar is 842 (2,526 / 3, as the phone paragraph
  has it) against received figures given in IP bytes. The verdict, blocked, does not change.
* **m4.** "it was an acknowledgement the client owed at the cut": inferred from the 26–44 ms timing, not seen; label it.
* **m5.** `lost-keep-alive`'s spread rests on 5 runs. In 25 more at `c3d531cf2e` it moved again 0.02–1.49 s after the
  return (the page: 0.93–1.34 s) and the longest wait was 3.11–6.05 s (the page: 4.03–5.63 s). "The next doubled probe"
  is not shown: the spread looks like up to one 1.5 s keep-alive interval. The options table's figures derived from it
  (≈ 19.4 s, "the interval + about 4.4 s", "about 4.0–4.4 s") move by about a second each way; quote them from more runs.
* **m6.** *The drop, counted* gives the bytes in the 2 s of the hold; the brief asked for those "before it could speak
  again", which is the move plus 3.07 s and more. Name the window as it is.
* **m7.** "Predictions written before any run (the table's middle column, kept as written)": the column is the brief's
  table; the page's own earlier table (`1212f04673`) was reworded and gained the control's row. Say which.
* **m8.** M3 (the 3 s idle limit for `lost-keep-alive` only) failed 1 run of 3: in two, the keep-alive moved it again
  before either end's 3 s ran out (waits 3.11 and 3.57 s). "3 s would hide everything" (the brief) is so for some runs,
  not all; the 30 s limit stands.

## The review's mutants (`mutants.txt`, each a temporary edit, restored)

| case | mutant | runs failed |
| --- | --- | --- |
| `lost-writes` | M1: the drop on what the server receives over `lte`, not what it sends | 3 of 3 |
| `lost-padded` | M2: 25 numbers a write (100 bytes) instead of 250 | 3 of 3 |
| `lost-keep-alive` | M3: the idle limit 3 s | 1 of 3 (m8) |
| `lost-owed-ack` | M4: as M1 | **0 of 5: survives** (B1) |
| `writes-slowly` | M5: drop 0.3 s instead of letting through | 1 of 3: the run whose move fell inside the 0.3 s; the other two moved after it (0 packets dropped) |

## What could be cut

* The README's results table repeats §8's measured column cell for cell: two copies to keep true. Keep §8's and point
  to it from the README with the rows' links.
* Nothing in the cases: the input counter proves the client's packets arrived, and `PATH_CHALLENGE sent` is the only
  quinn-side figure that tells a given-up run (4) from one that was not (2, 7).

## Verdict

Does not hold yet: B1 and B2, one fix row and its review appended (MIGRATION-FIRST-PACKETS-LOST-FIX and its review).
