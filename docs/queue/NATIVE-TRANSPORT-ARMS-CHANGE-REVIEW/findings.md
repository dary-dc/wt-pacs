# NATIVE-TRANSPORT-ARMS-CHANGE-REVIEW: findings

Blind review, 2026-12-25, of `claude/native-transport-arms-change` at `e18b94876` (draft PR 925), against its brief and
`docs/transport/evidence/native-transport-arms.md` §12. This session wrote none of the work.

## What holds (checked)

* **Pre-registered.** §12 pushed at `7a511234d` (21:04 UTC) before any run; amended at `1d974a23a` (committed 22:14:21),
  and the counted run 51855914214 ran on `1d974a23a` (created 22:14:26), so the amendment is in the commit every counted
  row cites. Pilots 51849905653 (`1963caec9`), 51852236329 (`e6aeda7f0`, failed) and 51854238416 (`0c950db8c`) not
  counted. Read with `gh api .../actions/runs/<id>`.
* **The rows are what the page says, and recompute.** From `rows/counted/read-mutant-counted.jsonl` with a reader of
  this session's: 140 counted visits, 0 void, 10 plain and 10 switch an arm; every median F, end count, median A and its
  range, median G and wire count in §12.6's table recomputed to the printed digit. From `visits-…jsonl`: F equals frame
  15's `last_byte` in all 146 visits; every frame 0–15 carries one length and one digest across every visit (so all
  agree with each other; agreement with `series.bin` is `summary.py`'s, not redone here).
* **The mutant.** 0 of 3 moved built with migration off, 3 of 3 in the control beside it; and, stronger and not said on
  the page, HE3-off moved 0 of 10 against HE3's 5 of 10 in the same interleaved rounds (*derived*).
* **The code.** `summary.py`, `wire.py`, `run.py` tests pass (11); two mutants redone on the rule (bar + 1 s; 7 of 10
  whole for 9): each fails `summary_test.py`. Comment budget ok. Nothing outside `lab/native-transport-change/`, its
  workflow (push to its branch only, `contents: read`, actions pinned by commit) and three docs changed.
* **Each platform client set as its documentation advises for a change of network** (the brief's added check):
  * HE3: `setDefaultNetworkMigration(MIGRATION_OPTION_ENABLED)`, `Fills.kt` l. 38. Verbatim (`ConnectionMigrationOptions.Builder`,
    developer.android.com, read 2026-12-25): "If enabled, active QUIC connections will be migrated onto the new network
    when the platform indicates that the default network is changing." The other two setters are for a degrading path,
    not a change of default: "Sets whether to enable the possibility of migrating connections if the current path is
    performing poorly." and `setAllowNonDefaultNetworkUsage` "Requires setting `setPathDegradationMigration(int)` to
    `MIGRATION_OPTION_ENABLED` to have any effect." **Set as documented; lacks nothing for this change.**
  * HE2: no documented setting for TCP at a change. **Nothing lacking.**
  * OK2, OKWS: `retryOnConnectionFailure` default (quoted on the page). The one documented setting about connectivity
    loss they **lack is `pingInterval`** (default 0): "This keeps the connection alive and may detect connectivity
    failures. … The default value of 0 disables client-initiated pings." (`OkHttpClient.kt`, master, read 2026-12-25).
    Here it moves nothing (*derived* from the rows: every TCP arm's error came 0–74 ms after `onLost`, the sockets ended
    by the platform); on a path that goes silent rather than ending, it is what the docs offer. Not a blocker: m1.
* **Fixtures in the claim.** One emulator, a ~1 ms path, 20 Mbit/s, Wi-Fi lost with cellular up; no phone time claimed.

## B1 — a defect found and left without its fix row (the queue's standing rule)

§12.6 finds `lab/switch-client`'s reconnect holding frame 8 on the dead Wi-Fi connection to quinn's 30 s idle timeout in
10 of 10 switches (`keep conn=0 frames=[8]`, then `closed … timed out`): its make-before-break (`run.rs`
`make_before_break`, README §Run "While the old address stays … a reconnect makes before it breaks") takes Wi-Fi lost,
address still listed, for Wi-Fi appearing. The Result only asks the owner whether to fix it. The file's rule: "A row that
measures or reads a defect … appends its fix row and that row's review before it ends, or says in its Result why nothing
is to be done. 'Open' and 'noted' are not actions." The reconnect is our wire's stand-in at a change (§12.1), so the
reader would pay 24 s for it. Appended: SWITCH-CLIENT-KEEP-ON-LOST and its review. The outcome does not move (it takes
ours at its better, NQM).

## Minors (wording; gathered at the file's end, no fix row of their own)

* **m1.** OK2 and OKWS run without `pingInterval`, the one OkHttp setting documented for connectivity failures; say so in
  §12.3's row with why it moves nothing here (above).
* **m2.** The verdict should say that HE3-off meets the same rule (10 of 10 whole, median A 0.38 s ≤ 0.46 s), so L-HE3
  holds for HttpEngine with the app's re-ask whatever its migration setting; and that the 0.08 s margin is thin: a
  bootstrap of the ten A each of HE3 and NQM meets the bar in 69 % of 10 000 resamples (*derived*, seed 1). The rule's
  outcome stands as pre-registered; its scope is what changes.
* **m3.** "HE3's 5 of 10 is HttpEngine's own" leans on the mutant's 0/3 against a 3/3 control; at the counted rate
  (5/10), 0 of 3 has odds 1 in 8 by chance (*derived*). Cite HE3-off's 0 of 10 beside it.
* **m4.** §12's header names three pilot runs, §12.6 two: say 51852236329 failed (at `e6aeda7f0`) and left no rows.
* **m5.** Why HE3 moved in half is not read: across all 18 HE3 switch visits on file, the gap from `onLost` to the new
  default (24–68 ms) does not separate moved from re-dialled (*derived*); the page's *not measured* stands.

## Verdict

One blocker (B1), fix rows appended; five minors. The measurement itself is sound: pre-registered, recomputable, inside
its fixtures. Not merged (the row's brief: "not merged").
