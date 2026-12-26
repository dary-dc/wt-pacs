# SITTING-C-TOOLS: mutants, each broken once (2026-12-26)

Python runs with bytecode off (`python3 -B`): a first round reused a stale `.pyc` of a same-size mutant and is replaced by these.

## cc_trace.rs (cargo test -p server-telemetry cc_trace), at 55adf6eb4

* every call at one now is one call: FAILED
* no growth subtraction (each call length added whole): FAILED
* no resync to quinn's in_flight at a batch's end: FAILED
* losses not taken off: FAILED
* the batch's last packet not reset per batch: FAILED
* older sends not passed over: FAILED
* no wall clock (unix_ms 0): FAILED
* acks taken off: survived, so removed: quinn's on_ack and on_end_acks run in one on_ack_received with no send between, and the resync sets the count

## viewer_cells.py, controllers.py (python3 -B -m unittest viewer_cells_test controllers_test), at 1e2beaeb6

* read arm preset nearby: FAILED (failures=1)
* no read arm: FAILED (failures=2, errors=1)
* no visibility kept: FAILED (errors=1)
* visibility always visible: FAILED (failures=1)
* controllers.py reads read opens too: FAILED (failures=1)

## link_facts.py (python3 -B lab/phone/link_facts_test.py), at bc0c30949

* q* no ceiling: FAILED (failures=2)
* q* no floor: FAILED (failures=1)
* persistent counted: FAILED (failures=1)
* no-byte counted: FAILED (failures=1)
* bound at q*: FAILED (failures=1)
* met queue strict: FAILED (failures=1)
* round end strict (B14): FAILED (failures=1)
* null rtt ends a round: FAILED (failures=1)
* round end strict (B13): FAILED (failures=1)
* bound 3 %: FAILED (failures=1)
* event joins the row after: FAILED (failures=1)
* event in the round before: FAILED (failures=1)
* rounds not reset: FAILED (failures=1)
* first row's in-flight: FAILED (failures=1)
* standing strict: FAILED (failures=1)
* rate over two srtt: FAILED (failures=1)
* fall at 52 %: FAILED (failures=1)
* back at 70 %: FAILED (failures=1)
* prior never trimmed: FAILED (failures=1)
* unqueued samples counted: FAILED (failures=1)
* quiet at 12 001: FAILED (failures=1)
* wake at 110 ms: FAILED (failures=1)
* 30 s windows: FAILED (failures=1)
* quarter rule 40 %: FAILED (failures=1)
* 2q*+2W: FAILED (failures=1)
* void failed: FAILED (failures=1)
* void dropped: FAILED (failures=1)
* void no cc: FAILED (failures=1)
* void loss missing: FAILED (failures=1)
* void wifi up: FAILED (failures=1)
* void address: FAILED (failures=1)
* void hidden: FAILED (failures=1)
* offset sign: FAILED (errors=1)
* withheld not counted: FAILED (failures=1)
* estimate not withheld: FAILED (failures=1)
* B13 not refused: FAILED (errors=1)
* B13 fact 3 not owed: FAILED (errors=1)

## SITTING-C-TOOLS-FIX (2026-12-26)

cc_trace.rs (`cargo test -p server-telemetry`), at `69d2102cf`:

* same-now growth subtracted (`9ffb88d6b`'s `note_sent` and `call_bytes` restored, the fixed tests kept): FAILED (both cc tests)

link_facts.py (`python3 -B lab/phone/link_facts_test.py`), at `daf23667b`:

* bound strict at 2 % (`<`): FAILED (failures=1)
* wake at 100 ms or more (`>=`): FAILED (failures=1)
* a quarter of windows at or above (`>= 0.25`): FAILED (failures=1)
* no min RTT guard in `may_skip`: FAILED (failures=1)
