state: started
started: 2026-12-06 07:38 UTC
heartbeat: 2026-12-06 07:59 UTC
by: fTo4RtfW
outputs: findings in this file (reading claude/exact-race-run at 3aa0d7bcc)
## Resume

Fixture built (/home/user/er-out, dbts_b1 and its views); the unmutated loopback --freeze 4000 load passed (press 1 4 327 /
4 158 ms). Running: scratch mut.sh, one after another: the unmutated 1 % loss load, then mutants A, B, C each on the loopback
freeze load and the 1 % loss load, the source restored after each. Next: read the rows (presses, exact, page errors), write the
verdict. If this session ends, a resume re-runs mut.sh (in this file's history) or gives the verdict on the code read, so marked.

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
