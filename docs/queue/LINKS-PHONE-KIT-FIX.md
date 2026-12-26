state: done
started: 2026-12-26 08:37 UTC
heartbeat: 2026-12-26 09:18 UTC
by: 8s5bfy1y
outputs: claude/links-phone-kit dcec09706 (page 3625bb87d, code f2edd63f3), PR 971 updated, not merged; dry run 51923069213

## Resume

2026-12-26 08:50 UTC: Waiting on run 51923069213 at f2edd63f3 (kit + dry run, ~30 min from 09:02). Next: download artifact links-phone-kit-dry-run, commit as docs/app/evidence/link-total-cost/dry-run-51923069213-f2edd63f3/, page subsection, lines/app.md, PR 971 body.
2026-12-26 08:40 UTC: Option (1) chosen: page corrected at 3625bb87d (pre-registered), code/tests/workflow at f2edd63f3 (7 mutants caught). Next: wait for links-phone-kit run on f2edd63f3 (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/links-phone-kit), commit its dry-run rows and table, page's new dry-run subsection, lines/app.md, PR 971 body.
2026-12-26 08:37 UTC: claimed. Next: the brief.

## Result

B1 closed by option (1) of the brief: the S23 sitting runs the server on `bbr-bound` for every arm. Pre-registered in place at `3625bb87d` (dated, the old bar and Q2 struck, Q2 restated: under the bound `ws`'s asked frame within the bar, emulator 14.2 against 14.4 ms decode off, 37.3 against 37.0 on, run 51896160970), before any phone run.
Code `f2edd63f3` on `claude/links-phone-kit`: each `visit.json` records the server's controller and `table.py` counts only `bbr-bound`; the leader (`port` or `journal`) is named only if it is on the bar by both halves, decode off and on, otherwise the socket is kept. Tests: seven new or changed; mutants caught: controller rule off, a miss counted, the 15 minutes off, the bar read decode off only, the leader read decode off (m1's four), the leader unjudged, the asked-frame half off.
Kit and dry run: run 51923069213 at `f2edd63f3` green (*behaviour*, one android-36 x86_64 emulator, WebView 162, `dbts_a1`, one runner, no phone): mobile data refused (exit 2), cable cut at the third visit and resumed, 20 of 20 counted, 21 of 21 visits on `bbr-bound`; table reproduced byte for byte: `ws` on the bar (processor 1.01 and 0.995 × `wt`, asked frame 21.4 against 21.7 ms off, 47.0 against 48.7 on). Rows at `dcec09706`. The old dry run now counts nothing (no controller recorded).
Phone command: `CONGESTION=bbr-bound ROUNDS=2 BUDGET_S=1380 OUT=phone lab/link-total-cost/android.sh kit aarch64`, kit of run 51923069213.
Gate: `--quick` stops at prerequisites (no WASM client); comment budget ok, check_links 5 unresolved as before, line docs within size on a scratch merge into `claude/ring-fewer-notices`. CI's gate did not run. PR 971 body updated; not merged.
In plain words: the test that decides whether the app keeps its simple local socket was set to judge the server's default sending mode, which overflows the app's own network code and makes every native link look slow. The test now runs the server in its mode that slows down when the receiver drops data, so it compares the links, and it only names a replacement if that replacement passes the same bar. On the emulator the socket passes; the phone decides.
