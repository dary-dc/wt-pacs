state: done
started: 2027-01-02 12:43 UTC
heartbeat: 2027-01-02 12:52 UTC
by: jc38soHj
outputs: docs/queue/LIST-ONLY-NATIVE-PORT-REVIEW/findings.md, reviewed claude/ordered-list-only 8e382b232b, PR 1110

## Plan
Decided by the brief: blind review of LIST-ONLY-NATIVE-PORT (PR 1110, `claude/ordered-list-only` at `8e382b232b`) per queue-measure §Reviews, the port's checks redone; ends "holds" or fix rows; nothing merged.
1. Diff the port's commits (its parent is the branch tip before 11:54 UTC): nothing outside native/lab/docs named by the brief changed; behaviour matched against `client/transport/downloader.js` (whole list on every change but a landing, resend once).
2. Rerun: `cargo test -p native-client`, the gate's lab cargo line, `scripts/gate.sh --quick --parts native,lab` (steps the container cannot run named); read CI on PR 1110 at the tip.
3. Redo the mutants the port claims (fod::want, view::tests) and one of my own on each new test.
4. Look for the simpler form; removals (none claimed) checked; docs corrected in place.
Findings to `docs/queue/LIST-ONLY-NATIVE-PORT-REVIEW/findings.md`; blockers append -FIX and -FIX-REVIEW and re-point LIST-EXACT-PRESS.

## Resume

2027-01-02 12:46 UTC: CI at 8e382b232b read (all green, native nothing skipped); native-client (19 pass) and lab cargo line green locally; mutants redone: Asking 11/12 killed (decoding filter survives unit tests), fod::want 4/5 (equivalent), phases' resend killed, Session::want's resend untested without decode. Next: gate --quick --parts native,lab, findings.
2027-01-02 12:44 UTC: Reading the port's diff eb9e5198e4..8e382b232b (fod::want, view.rs Asking match the page's ranges/sendList); tests running in /tmp/wt-rev. Next: view tests, lab diff, mutants, CI.
2027-01-02 12:43 UTC: claimed. Next: the brief.

## Result

Holds. Blind review of LIST-ONLY-NATIVE-PORT (`claude/ordered-list-only`, `b3a7fca227..8e382b232b`, PR 1110, not merged). No blocker.
* Against the page's `sendList`/`ranges`/`hadHere`: the same list, sent whole on every change but a landing. A frame had on the connection is resent once. `had` and `listed` never share a frame (derived), so a list that needs a `resend` is always sent.
* Scope: only native, `common/fod` (one added function), lab and three docs changed. No harness was removed. The `server_ab` fix is declared and needed (`pgo_build.sh` runs it).
* Rerun in one 4-core container, debug builds, behaviour only: native-client 19 pass, fod 7, the lab cargo line green. `gate.sh --quick --parts native,lab` passed in 229 s; it skipped decode/`view::`, painter and window (no ingest build, lavapipe or Xvfb here).
* CI at `8e382b232b`: every check green; native reports "nothing skipped".
* Mutants redone: `Asking` 11 of 12 killed (in a verbatim copy, since `view` needs `decode`). `fod::want` 4 of 5, the survivor equivalent. The changed transport test's `resend` is killed.
* Minors m1 to m5 for the gathering row, none a cost to the reader: an untested decoder filter (pre-existing), `Session::want`'s `resend` pass-through untested without decode, `server_ab` on-demand no longer comparable with its old figures, a stale `planner.rs` pointer, a date without its year. See `docs/queue/LIST-ONLY-NATIVE-PORT-REVIEW/findings.md`.
In plain words: the port does what the page does. The native client now asks for frames the same way the browser page does. The tests and CI pass, and breaking the code on purpose makes the tests fail, with two small gaps noted. Adopting lists only is still your decision.
