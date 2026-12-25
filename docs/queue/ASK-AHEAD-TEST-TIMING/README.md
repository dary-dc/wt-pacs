Raw rows, `claude/exact-own-file` at `5ada02cb4` with a scratch `eprintln!` of `at`, `order.len()` and the first 40
finishes (not committed). One 4-vCPU cloud container.

* `before-full-suite.txt`: 30 runs of `cargo test -p series-server -q -- --nocapture`, one line each.
* `before-alone.txt`: 10 runs of the test alone.
* `trace-server-uni-streams.txt.gz`: one alone run with quinn-proto's `STREAM` trace: `<time s> <server uni stream>
  <offset> <length>` per STREAM frame the server wrote; stream 0 is HTTP/3's, fill frame k is stream k+1, the ask
  (frame 63) is stream 65, opened at 49.006315.
