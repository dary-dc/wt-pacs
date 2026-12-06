state: started
started: 2026-12-06 07:38 UTC
heartbeat: 2026-12-06 07:40 UTC
by: fTo4RtfW
outputs: findings in this file (reading claude/exact-race-run at 3aa0d7bcc)
## Resume

Code read done; findings so far below (draft). Running: the fixture build again in /home/user/er (meson and ninja were
missing; installed with pip): $SCRATCH/setup.sh = ingest/tools.sh, lab/av1/fetch_data.sh dbts_b1, scripts/demo-series.sh
/home/user/er-out dbts_b1, cargo build --release -p series-server, lab/exact-race/build.sh. Then the three mutants, each alone
(A: the owner's exact-chunk mark removed; B: `cut` read as a clean end in the guest; C: the relay's keep-alive off), each by
lab/exact-race/build.sh and node lab/exact-levers/run.mjs /home/user/er-out dbts_b1-q8-g1 --arms Cpause --rounds 1, loopback
with --freeze 4000 and the 1 % loss link "--rate-kbit 18000 --delay-ms 23 --queue-ms 20 --loss 1". A resume without the
build may give its verdict on the code read alone, marked so.

## Findings (draft, code read)

- The three faults are the lab's: fault 1 the guest's bytes not marking the one session's last byte (a product C has one
  session, one silence: frame-session.ts `lastByteAt`, downloader.js `watch`); fault 2 a cut stream told as a clean end,
  where the product's session fails nothing on a cut and names what was owed at the closure; fault 3 the relay's backend
  idling out (the relay is a lab hop; a product C has no backend connection).
- No counted race cell moved: Cpause's exact frame was at most 1 766 ms on the wire (press to label 1 927 ms) in all six
  counted files, under the 3 000 ms stall, so the mark could not have changed a counted row (*derived* from the rows); no
  counted load failed, so neither the cut nor the idle timeout met them.
- The mark quiets no stall A would take: in A the paused view's owed asks keep their own connection's bytes moving; in C
  ranked they wait behind the exact stream by design. A dead path stops both series, and the mark with them.
- `this["lastByteAt"]`: TS allows bracket access to a `private` member and it is the same property at runtime: sound today.
  But build.sh bundles with esbuild, which type-checks nothing, and the gate does not type-check lab/exact-race: a rename
  in frame-session.ts would silently bring fault 1 back. Minor.
