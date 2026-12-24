# APP-SHELL-PHONE-CELL-REVIEW: findings

Reviewed blind (this session wrote none of it): `claude/app-shell-phone-cell` `fa97dcebe` (draft PR 844 into
`claude/release-v0`), the row's own commits `e1bc5b4b6..fa97dcebe`, against its brief with both amendment lines
(`docs/queue-measure-2026-12-22.md` §APP-SHELL-PHONE-CELL) and `docs/queue/PHONE-PLAN-NATIVE/page.md` §A at the
ledger's tip (corrected by PHONE-PLAN-NATIVE-FIX at `2341b189f`, 12-24 21:05). The phone cell's predecessor,
APP-CLIENT-COST-EMULATED (`10d5d65d8` and before), is not reviewed here beyond what this cell leans on.

**Verdict: two blockers.** APP-SHELL-PHONE-CELL-FIX and its review appended. Not ready to merge.

## Blockers

**B1. §A5 is not built.** The brief's line added 12-24 21:20 by PHONE-PLAN-NATIVE-FIX: "One cell more, §A5 (the decision
page's item 5): the shell's page with the server's UDP port dropped at the lab host for the cell, 5 visits, void when a
QUIC session reached the server; say whether the shell lets the page fall back to its WebSocket at all." *Read:* no
file on the branch names A5, a dropped UDP port, a firewall rule or a fallback (`git grep` over `docs/native`,
`docs/app`, `docs/lines/app.md`, `lab/`); the row's Result does not mention it. The plan's §A5 says "*Ready when:* the
line added to APP-SHELL-PHONE-CELL's brief (12-24) and its review", so sitting A cannot run A5.

**B2. The page kept's cost and its kill rule take other apps' web view processes.** `run.sh` samples the kept arm with
`prefixes="$KEPT $WEBVIEW"`, every process whose name starts with `com.google.android.webview`, and `costs.py` `kills`
counts an `am_kill` of any process whose package part is in that set. Every app's WebView renderer bears that name, not
its host's. *Measured, on this branch's own rows:* in the dry run (`docs/app/evidence/client-cost-emulated/dry-run-51681425642-50d3fc189/`)
the kept visit's samples hold pids 4514 (a `sandboxed_process0` renderer), 4560 (`webview_apk`) and 4498
(`webview_service`), all below the shell's pid (6829; 8100 in the `dbts_b_max` visit, after the shell was stopped and
started again) and the same in both visits, so alive before the shell started: 47 MB of the 635 MB peak on `dbts_a1`
(7.4 %), no ticks. In the counted emulator run (`run-51510052099-4faf52b55`) pids 3976 and 4085, there before the shell
in all 7 rounds, are 3.5–4.1 % of every kept peak. *Theory, for the phone:* a phone in use keeps more apps with live
WebView renderers (a mail app, a search app), so the kept PSS and ticks take more of others' memory than on a clean
emulator; and arm peaks of 0.6–1.6 GB makes the system end cached apps, so an `am_kill` of another app's renderer (reason
`cached` or `empty`) is counted as a kill of the page kept, the table's **refuting** outcome. Either error pushes A3 toward
refuting the route for a reason that is not the route's. *Fix, simplest first:* the pids of the arm's prefixes alive
before the launch (one sample right after the force-stops) are not the arm's, in the samples and in `kills`; a kill by
package name counts only the arm's own package (`net.wtpacs.viewershell`), the web view's processes by pid only. Then
`costs_test.py` gains one test of each, mutated, and the dry run is rerun. Whether the emulator's counted ratios
(1.98 × and the rest, which the phone's bounds lean on) move by the 3.5–4.1 % is said on the page, recomputed from its
rows, since the phone's bounds are built from them.

## Majors (fixed in the same row)

**M1. Where the frames come from differs from the plan.** The plan, corrected at 21:05: "A holds the lab host: A1's frames
come from its `series-server --raw-quic` (APP-SHELL-PHONE-CELL's brief), and so do A3's and A5's"; the brief: "the frames
from the lab host's `series-server --raw-quic` through `lab/loopback-relay`". `viewer-in-app-shell.md` §On a phone,
pushed 21:07, item 2: "The host is the laptop … No lab host (the native phone plan gives sitting A none)", and A3's
servers are on the laptop at `ADDR`. Either the commands take the lab host's server (the relay on the laptop dialling it;
for A3 `ADDR` the lab host's, the browser's and Compose's servers there), or the plan is corrected to the laptop with its
reason, by the fix row in the same push; the void rules and the totals of §A follow whichever. A5 needs the lab host's
firewall in the plan's form.

**M2. A3's table is not the plan's bound, and adds a processor bound the plan rules out.** The plan: "above 2.5 × |
**refutes**"; "Processor and Chrome ÷ the page kept are reported beside it with no bound: no page acts on them yet"; "between
| the phone's number replaces the emulator's in the decision page's §4". The page: refuting at "≥ 2.97 × (1.5 × 1.98) or
processor ≥ 2.60 ×", "between … the route stands". The plan allows a better bound "with its reason"; the reason given (P1's
1.5 × for "heavy") is one, but the page does not say it replaces the plan's 2.5 ×, and the processor bound has no page that
acts on it. Also the rows "as emulated" (≤ 2.12 ×, ≤ 3.56 ×) and "within 1.2 × on both" both hold for one result. *Fix:* one
table with one outcome per result, the PSS bound named against the plan's with its reason, processor reported with no bound
or the plan amended to act on it; pushed before any phone run (none yet).

## Minors

* m1. `costs.py` `exact_page`: replacing `p.get("inexact") == 0` by `True` survives `costs_test.py` (redone here; the other 7
  mutants of `kills` and `exact_page` are killed).
* m2. `bench_read.py` and the pre-registered table differ: the table's gap is "more than 10 % slower at its saturation count",
  the code's any count either way; a web view 15 % slower at a non-saturating count is neither tie nor gap in the table. Any
  `bench.failure` is reported "not isolated", a decode failure included. Three mutants survive `bench_read_test.py`
  (`abs(r - 1)` → `r - 1`; the failure clause dropped; the isolation clause dropped). The Chrome drift the page says is
  "reported beside it" is not computed.
* m3. No gate was run on the branch: the container lacked `wasm-pack` (the row's own note), and no push to a
  `claude/release-*` name was made for CI's gate (`docs/queue-network-change-2026-12-20.md` §Merges). Not run here either
  (`wasm-pack` absent). `git merge-tree` onto `claude/release-v0` `2b7610d05` is clean. No code changed after the dry run's
  commit `50d3fc189` (`git diff 50d3fc189 fa97dcebe -- lab .github` empty), so the dry run is of the code as pushed.

## Checked and holding

* The kit is the dry run's: SHA-256 list in the branch; every series the commands name is in it.
* The shell's site is baked into the APK at CI with CI's certificate hash; the dry run installed the kit's APKs against a
  freshly generated certificate and passed, so that hash is not read on the `ws` and `port` links (*measured*, emulator).
* Every server the phone's Wi-Fi reaches binds `[::]` by default at `63d2333c8`, `91cd4ac4e` and this branch (`server.rs`),
  so `ADDR` is reachable from a phone, unlike a loopback bind that `10.0.2.2` would have hidden on the emulator.
* `?preset=on-demand` for the refused `?fill=0`, in both platforms' `run.sh`; `serve.sh`'s guard for a missing
  `app-session.js`; tests rerun: `costs_test.py` 10 OK, `bench_read_test.py` 3 OK.
* Nothing timed is quoted as a phone's; nothing ran on a phone or the lab host.

## Fixtures and limits

The dry run's: one x86_64 Android 16 userdebug emulator (`sdk_gphone64_x86_64`, 4 GB) on one GitHub runner, WebViews 133 and
162, Chrome 133, one round; series `dbts_a1`, `dbts_b_max`, `dbts_b1` (demo DBT). No user-build phone was at hand, so B2's
phone part and every "on a phone" reading here are *theory*.
