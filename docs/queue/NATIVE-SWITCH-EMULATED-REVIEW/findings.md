# Review of the emulated switch run (`claude/native-switch-emulated` 45d4b9475, draft PR 613)

Blind review, 2026-12-22, by a session that wrote neither the theory, the switch client nor the run. Read against the
queue's §Reviews and the page's own decision table (`docs/native/evidence/migration-arms-emulated.md`).

## What was checked, and held

* **Pre-registered before the first counted run.** The page landed at `07621f4bc` (00:40 UTC); the first runner run at
  `5d32299d8` (00:43). From `07621f4bc` to the tip the page's protocol text changed only by the labelled in-place
  correction of the initial window (12,000 to BBR's 240,000, quinn-proto source quoted) and the disclosed ARP fix in
  the driver, both before any counted round. The rounds ran at `b76b09bcc`, the driver unchanged since `fc68c784d`.
* **The rows are what the page says.** 12 cells, 20 rounds, 4 arms, 960 runs (`runner-cells/*/runs.tar.gz`);
  per-cell `order.tsv` seeded; misses kept (the 78 C0 timeouts are in the rows).
* **Recomputed by a script of the reviewer's own from the raw client rows** (`rows.tsv` in each `runs.tar.gz`, not
  `runs.tsv`): `done` per cell and arm, a `move` per E run, a second `dial` per D1 run. Every count matches the page
  but m1. 882 `done`, 78 `timeout`; E-err on Wi-Fi appears, fill: 0/40 moved; every other bound arm 20/20 per cell.
* **The reader reproduces.** Run 50949525501's artifacts (with the router's captures; they expire 2027-03-22) for
  `lost-0-loss1-fill` and `appears-loss0-pace`, read by `emulated_rows.py` at the tip: `runs.tsv`'s lines identical.
* **No passive move of a bound arm (0/720), with margin.** In every bound run the first datagram from the new address
  reaches the router at least the link's one-way delay + 1 ms after the arm's own move or dial (from `runs.tsv`'s
  `first_new_ms − action_ms`), so the capture's downstream lag hides none.
* **The bands.** Pace 117/118/114/113 of 120 inside (462/480); 18 misses, 11 above (8 at 1 % loss), 7 below: as written.
* **The host.** `cpu_max` at most 0.15 on any run: nothing near the 80 % rule.
* **The workflow** obeys the queue's CI rule: push to the row's branch only, `contents: read`, no secret, actions
  pinned by commit. Comment budget ok; `check_links.py` 4 unresolved, none new but PR 585's README path.
* `scripts/gate.sh` was not run here either (no check run exists on 45d4b9475); the run changes no product code.

## Blocker

**B1. D1 is not the arm the theory times on Wi-Fi appears, and the verdict sends the phone run ahead with it.**
*NM* §4's "mobile to Wi-Fi" row is "make-before-break: in-flight answers finish on the old connection; new asks
`2R_w + X(F)` on Wi-Fi once dialled", and §5.3 decides on it ("*make-before-break reconnect is preferred* if E-os − D1
is ≥ 0 in at least 9 of 12 pace rounds"). The switch client closes the old connection 37 µs after it dials the new
one and 41 ms before the new one's handshake (`appears-loss0-pace/03-D1/rows.tsv`: `dial conn=1` at 6,845,794 µs,
`closed conn=0` at 6,845,831, `handshake conn=1` at 6,886,807; `run.rs:226`), in every Wi-Fi-appears run. The page
sees it ("the tool's D1 is not make-before-break; that row's D1 is not what the phone run would measure") but its
decision table's third row ("an arm does not move [as the theory says] … that arm is fixed in the switch client,
with its review, before the phone run") is not applied: the verdict says D1 re-dials "as the theory says on every
switch" and the plain prose says "the phone test can now go ahead as planned". Run as planned, the phone's
Wi-Fi-appears decision compares E-os against a D1 below its best. Fix: NATIVE-SWITCH-EMULATED-FIX.

## Major

**M1. C0's fill: what the phone run does with it is not said.** C0 dies in 78/80 Wi-Fi-lost fills (recomputed), a
refutation of §4's C0 "next ask, ACK or probe" for that state: the client has nothing ack-eliciting in flight, so it
sends no probe. The page says "I7 on the phone decides it there", but §5.3 runs the fill on Wi-Fi lost with C0, so the
sitting would spend up to 120 s per C0 fill round on a run already known to stall. The verdict should apply *NM*
§5.1 I1's consequence for the fill ("C0 is a dead arm and §4's C0 column is struck") or say why not, and scope the
finding to a client that sends no keep-alive (the switch client sets none; quinn's default is none): a keep-alive
under the 30 s idle timeout would move C0 at its first PING (*theory*, not run).

## Minor

* **m1.** The arms table gives C0 on Wi-Fi appears, pace as "80/80"; that cell has 40 runs (40/40).
* **m2.** C0's fill on Wi-Fi appears is inside the band in 6 of 40 (34 below: the in-flight frame keeps arriving over
  `cell`, as for E-os); the page reports E-os's and E-err's and not C0's.
* **m3.** "the 40 below the band all on Wi-Fi appears" for E-os and E-err on the fill: 39 below and 1 above each.
* **m4.** C0 "never finished (the client's 120 s limit)": the connection closed at quinn's 30 s idle timeout
  (`closed conn=0 timed out` at 30.29 s in `lost-0-loss0-fill/00-C0`); the 120 s is the run's limit. The two C0 fills
  that finished (`lost-0-loss0-fill/10-C0`, `lost-0-loss1-fill/01-C0`, the change 1.4–2 ms after frame 8's first byte)
  are not explained; a datagram read after the route moved, answered by an ACK from `cell`, would do it (*theory*).
* **m5.** The 0/720 rests on captures not committed; the artifacts expire 2027-03-22. Name the run and the expiry
  beside the claim, and keep the captures (headers only) of any rerun.

Ready to merge: no. Fix rows appended: NATIVE-SWITCH-EMULATED-FIX, NATIVE-SWITCH-EMULATED-FIX-REVIEW.
