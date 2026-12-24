# SERVER-TEST-PORTS raw rows (2026-12-24, cloud container, x86_64; behaviour only, no times quoted)

* `runs.txt`: `cargo test -p series-server` at `cff82e98e`, three runs per feature set the gate runs (default,
  telemetry, lab-levers, lab-classify filtered to `classify`) and three whole-suite runs with the image's features.
* `mut1.txt`: `serving` mutated back to a probed port served without waiting for the bind (lab-levers): 7 failed,
  every one a test dialling TCP; the QUIC dials passed, QUIC's own retransmission covering the bind's delay.
* `gate.log`: the local gate stopped at its prerequisites (no WASM transport build in this container); the gate's
  CI run on `claude/release-server-test-ports` stands in for it.
