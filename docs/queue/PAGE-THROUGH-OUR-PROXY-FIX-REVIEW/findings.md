# PAGE-THROUGH-OUR-PROXY-FIX-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/page-through-our-proxy` at `aeda60ee2` (PR 909, draft, into
`claude/app-docs-gather`), the fix of `docs/queue/PAGE-THROUGH-OUR-PROXY-REVIEW/findings.md` B1 and m1 to m4. 2026-12-25.

## B1 and m1 to m4: closed

*Recomputed here from the committed rows* (`lab/page-through-our-proxy/rows/`):

* **§4 as measured, which address the server saw.** Android `compose.log`: nginx's page lines come from `172.18.0.1` (495)
  and the health check's `127.0.0.1` (350); six `101` lines, 102 485 817 and 102 485 821 B, at 17:25:45, 17:26:56,
  17:28:53, 17:31:37, 17:34:22, 17:34:45. `relay-server.log`: six streams over 100 MB, 103 038 580 to 103 038 624 B down,
  closing in those same six seconds; 7 relay connections = the 6 proxied visits and the alter mutant; every direct row
  has `tunnels: 0`. iOS run 51828565565: the alter connection opens four streams to `127.0.0.1:4433` at
  18:34:20.938 to 18:34:21.600; series-server logs four `BadRecordMac` WebSocket ends at 18:34:21.09 to 21.81. The page's
  figures match; admission counting the relay is labelled *theory*; the old line is quoted as corrected.
* **§2, the index.** `lab/page-relay/src/main.rs:171` sends one index byte, `:266-268` reads it and answers "no such
  target"; the targets came with `40331ea8b` (the iOS run); Android started with one target, iOS with two
  (`relay-server.log` first lines). Matches the corrected line.
* **§4, the price.** No client authentication in the server end (read); the widened loopback target is Android's
  `127.0.0.1:443`: `run.sh` sets no `PUBLISH_ADDR`, so `deploy/compose.yml:52` publishes on `127.0.0.1`, behind the relay's
  `0.0.0.0:4434`. The fix's correction of the findings' wording holds: on iOS series-server logged `bind=0.0.0.0`, so
  `127.0.0.1:4433` was not loopback-only. Token, client certificate and public targets only are labelled *theory*.
* **m1** `1b33a95d0` is 18:04:09, the heading says 18:04. **m2** the alter connection's three streams: 192 462, 107 919
  and 6 299 B down; nginx's six `101` lines are all the proxied visits', none the mutant's. **m3** run 51818354763 is at
  `40331ea8b` (Actions API). **m4** added, labelled *theory*.
* **Nothing else changed**: `git diff 73e4a6300 aeda60ee2` touches only the evidence page's five places above and one
  entry of `docs/lines/app.md`. "For the owner" holds no corrected line.

## On the branch merged onto `claude/app-docs-gather` (`aa62b4f8d`), a scratch tree

Comment budget ok; every line doc within 12 288 bytes (`docs/lines/app.md` 6 347). CI did not run (no check run at
`aeda60ee2`; the PR is not into `claude/release-v0`). The gate's repository steps run here, two red, **both from commits
before the fix** and missed by the first review:

* **B1. Two gate steps fail on the merged tree.**
  * *no personal path in a tracked file*: `lab/page-through-our-proxy/rows/ios-51828565565/series-server.log` holds the
    macOS runner's home (`/Users/runner/...`) in 4 lines (from `2265542b2`). The base passes this step.
  * *every backticked path resolves*: `docs/app/evidence/page-through-our-proxy.md:130` backticks
    `client/contract/frames/grey-16`, a file `lab/page-through-our-proxy/ios.sh:20` writes at run time (from `1b33a95d0`);
    the base has 3 unresolved, the merge 4.

## Minors (gathered with B1's fix)

* n1. §Results, iOS: "so did 51818354763" says that run "ended at a script defect before its first unit". Its log shows
  it ran one unit (`proxied`, open): the page's load timed out (`NSURLErrorDomain Code=-1001`) and no rows were kept.
* n2. §2 still says the phone end's `CONNECT` names "the one origin it serves"; on iOS it served two.

Not ready to merge: fix rows PAGE-THROUGH-OUR-PROXY-GATE-FIX and its review appended.
