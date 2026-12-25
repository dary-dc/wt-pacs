# APP-SHELL-PHONE-CELL-FIX-REVIEW: findings

Reviewed blind (this session wrote none of it): `claude/app-shell-phone-cell` `f76be0311` (draft PR 844 into
`claude/release-v0`), the fix's commits `fa97dcebe..f76be0311`, against `docs/queue/APP-SHELL-PHONE-CELL-REVIEW/findings.md`,
the fix's brief (`docs/queue-measure-2026-12-22.md` §APP-SHELL-PHONE-CELL-FIX) and `docs/queue/PHONE-PLAN-NATIVE/page.md`
§A at the ledger's `2b19e2c8c` (last changed for §A at `638cc5323`).

**Verdict: one blocker, one major.** APP-SHELL-PHONE-CELL-FIX-2 and its review appended. Not ready to merge.

## Blocker

**B1. Two pre-registered tables give two outcomes for one result.** The page (`docs/app/evidence/client-cost-emulated.md`
§On a phone) says "The decision on the phone is the native phone plan's A3 table, its bound kept" and gives "no kill,
**2.05 ×** or under | the emulator's figure stands". The plan's A3 table, which the page says it is, still reads "| 2.12 × or
under | the emulator's figure stands for this phone; the route stands on memory |", and its A3 text still quotes the
emulator as "PSS 1.98 × at peak (1.78–2.12), 1.56 × after (1.55–1.68)". A phone median in (2.05, 2.12] "stands" by the
plan and "replaces the emulator's number in §4" by the page: the original M2's fault (two outcomes for one result), now
between the two documents. The recomputation that moved 2.12 to 2.05 is right (below); the plan was not corrected with it.
*Fix:* the plan's A3 table and its quote corrected in place to the recomputed figures (1.90 ×, 1.71–2.05; 1.49 × after),
dated, before any phone run.

## Major

**M1. The kill rule's "web view's processes by pid only" has no test for an `am_kill`.** Mutants redone here on `costs.py`
(`costs_test.py`, OK at the tip): 10 applied, 7 killed, 2 survivors equivalent (m1; an empty `before.jsonl` read as one empty sample), one *not*: `int(f[1]) in pids or
f[2].partition(":")[0] in packages` → `f[2].partition(":")[0] in packages`. With it, an `am_kill` of the shell's own
sampled renderer (`com.google.android.webview:sandboxed_process0…`, the very case the fix routes through the pid) is not
counted, and every test passes: the only counted `am_kill` in the tests is matched by package (`net.app:service`), and the
`killinfo` test covers lmkd's line only. The code at the tip is right (read); the claim is unguarded. *Fix:* one test, an
`am_kill` of a sampled web view pid (reason `cached`) counts; mutated.

## Minors

* m1. `kills`: the clause `if ":" not in p["name"]` is dead. A kill's package is `f[2].partition(":")[0]`, which holds no
  colon, so it can never equal a sampled name that does; removing the clause survives every test and changes no result
  (an equivalent mutant). Simpler without it, the docstring saying why.
* m2. The other apps' processes that the before-launch sample leaves in: one **started during the visit** under the web
  view's name (another app's renderer woken by a notification, a widget) is still counted as the arm's. *Theory*, not
  seen on the emulator; on a phone in use it can occur. The page's §What is the arm's should state it as a limit.
* m3. The dry-run rerun's `before.jsonl` files are not in its artifact (the upload line came with `f76be0311`, after run
  51691446433). Recomputed here from the artifact's raw samples, less the two pids alive before the launch (3897
  `webview_service`, 4023 `webview_apk`): the kept rows' peak, after and ticks match `rows.jsonl` exactly on both series
  (660677 / 489996 / 816 and 694825 / 542652 / 812 KB, KB, ticks; *derived*). The next run carries them.
* m4. A5's void reads `session path`, which the server logs when a QUIC session ends (`server.rs` `ended` →
  `report_path`); a session still open when `run.sh`'s trap stops the server may not log, and one that fails after the
  handshake logs `session ended`. The relay's log (`sessions.py`) is the second witness and held here (70 of 70 "QUIC
  handshake: timed out"). For APP-SHELL-WEBSOCKET-FALLBACK's form, count `session path` or `session ended`.
* m5. A copy for the gate, `claude/release-app-shell-phone-cell`, was pushed again at 31298a997 after the owner's
  12-25 rule "No branch is copied to start the gate" (added to the queue file at `581346e1c`, 00:39 UTC; the first copy,
  00:38, preceded it). Process only: the run (51708207319, `gate`, success) is on exactly the merged tree (`git merge-tree`
  of `claude/release-v0` `2b7610d05` and `f76be0311` gives `dc33d100b`, `31298a997`'s tree). Not deleted here.

## Checked and holding

* **B2 (was)**: `arms_own` drops every pid alive in the visit's `before.jsonl`, one sample taken after the three
  force-stops and the `pm clear` (`sample.py` with its stop file present writes exactly one sample); `kills` counts by
  package only the arm's main process. Mutants killed: `not in` → `in`; the filter dropped; `before` read as empty in
  `rows`; the old `partition` package set; the kill's package compared unpartitioned; the package branch dropped; m1's `inexact`. The emulator's counted run
  recomputed here from its committed samples, each K visit's first sample standing in (it holds pids 3976 and 4085 and
  none of the shell's in all 7 rounds, read): K ÷ C at peak **1.90 ×** (1.71–2.05), after **1.49 ×** (1.47–1.61),
  processor 1.73 × (1.65–3.56), B ÷ K 1.10 × (0.97–1.22); old reading 1.98 × (1.78–2.12). All as the page says.
* **M2 (was)**: within the page, one table, one outcome per result (kill; above 2.5 ×; 2.05 × or under; between), the
  2.5 × bound named against the plan with its reason, processor and after-visit PSS and Chrome with no bound. Its tie to
  the plan is B1 above.
* **M1 (was)**: the plan's §A corrected to the laptop with its reasons at `638cc5323` (§A only, 17 lines); the commands
  already took the laptop and did not move.
* **B1 (was)**: `udp_dropped.sh` adds `INPUT -p udp --dport $SERVER_PORT -j DROP`, removes it in an `EXIT` trap, 5
  rounds of the first visit (`VISITS=first`), void on `session path` in the server's log. The relay dials `127.0.0.1`,
  so the IPv4 table holds the leg. The code reading holds: `client/viewer/head.js:44` gives a fallback to `ts` only;
  `MainActivity.kt:241` `connect-src 'self' ws://127.0.0.1:*`; `serve.sh` writes `client ws` and no `--websocket`.
  The emulator run (51691446433 at `78eec708a`, success): rule present before, `-P INPUT ACCEPT` alone after, 0 QUIC
  sessions, 5 of 5 visits 0 frames, 70 relay sessions timed out. APP-SHELL-WEBSOCKET-FALLBACK appended for it.
* m1 of the first review (the `inexact` mutant) is now killed; nothing outside the brief changed (`decoders-in-app-shell.md`
  gains a commit on a pointer; `docs/lines/app.md` the row's entry).

## Fixtures and limits

The fix's own: one x86_64 Android 16 emulator on one GitHub runner, WebView 133, one round of the dry run, `dbts_a1` and
`dbts_b_max`; the counted emulator run 51510052099 (7 rounds, `dbts_a1`). Nothing here ran on a phone, the lab host or a
browser; no gate run in this container (CI's read instead). Every "on a phone" reading is *theory*.
