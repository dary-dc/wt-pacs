state: done
started: 2026-12-27 07:40 UTC
heartbeat: 2026-12-27 08:26 UTC
by: 8sA35WR9
outputs: claude/viewer-page-cache-hold-fix-2, 79ff9f7824, draft PR 1066 into claude/release-v0

## Resume

2026-12-27 08:13 UTC: 08:31 CI gate run 52078817156 on 79ff9f7824: lab, native, parts, deploy green; product running. Next: its result, then ledger.py done
2026-12-27 08:03 UTC: 08:20 rows 36d0616e64, results 79ff9f7824 (0 of 30 refused; tap 30/30). Next: CI gate on PR 1066, then done
2026-12-27 07:56 UTC: 08:05 line doc 1066 pushed (12 285 bytes merged on release-v0). Waiting on run 52076957224; then: gh api .../actions/runs/52076957224/artifacts, commit rows as lab/page-cache-hold/rows-52076957224.tsv and touch-52076957224.tsv, results in admission.md, done
2026-12-27 07:56 UTC: 08:00 draft PR 1066 open; local gate stops at prerequisites (wasm-pack absent, not installed): CI's gate on PR 1066 read instead; --leave run here green, mutant red. Next: run 52076957224's rows, results in admission.md, line doc (PR 1066), done
2026-12-27 07:45 UTC: 07:46 fix 69dcea3762 (listeners dropped, --leave taps during a slow leave), protocol a24f2921b5, workflow eee3f15d6c pushed; next: wait for page-cache-hold-fix-2 run (gh api repos/dary-dc/wt-pacs/actions/runs?branch=claude/viewer-page-cache-hold-fix-2), commit rows, results in admission.md, line doc, gate, draft PR into claude/release-v0
2026-12-27 07:40 UTC: claimed. Next: the brief.

## Result

Done: plan (1). `viewer.js`'s `beforeunload` close kept; the `pointerdown`/`keydown` reload and its comment dropped (`69dcea3762`). The viewer starts no navigation that does not unload: its list and credit links, the report's `a.download` (read).
Checks: the gate's `--leave` now drives the product's viewer through a slow leave (next page answered 1.5 s later, a tap and a key 300 ms in) and must reach the next page; here (Chromium 159) green, red with the listeners put back. `touch-during-leave.mjs` now injects `viewer.js`'s listener as it stands; red (0 of 3) with the listeners put back.
Measured (run 52076957224, `eee3f15d6c`, GitHub ubuntu-24.04, Chromium 141.0.7390.37 under playwright 1.56.1, loopback, one page at a time, one place an address, leave by goto about:blank; protocol pushed first at `a24f2921b5`): fix `da2e3de60c` refused 0 of 30, restored 30; fix-2 refused 0 of 30, restored 30. Stand-in: viewer's listener reached the next page 30 of 30 (tap), 30 of 30 (key). Rows `lab/page-cache-hold/rows-52076957224.tsv`, `touch-52076957224.tsv`. Behaviour only.
Docs: admission.md's design corrected in place, new section with protocol, rows, verdict, plain-prose; client design's leave line; release line (12 285 bytes merged onto release-v0).
Gate: local run stops at its prerequisites (no wasm-pack in this container, not installed); CI gate on PR 1066 at `79ff9f7824` green (run 52078817156: product, lab, native, parts, deploy). A second workflow run started by the rows' push was cancelled (not counted).
For the owner: the earlier fix's "reload when touched" net, for a case the viewer never causes, sent a reader who tapped during a slow next page back to the viewer. It is gone; the early hang-up still gives the place back every time, and the tap now lands on the page asked for.
