state: done
started: 2026-12-03 05:07 UTC
heartbeat: 2026-12-03 05:48 UTC
by: WJ2cijdd
outputs: claude/several-series-sets ade2f4274 (from claude/eval-release 759e4a11a); no PR: this session has no create-PR tool (the prompt allows only mcp__github__create_pull_request), its body in docs/queue/SEVERAL-SERIES-SETS/pr-body.md; docs/queue/SEVERAL-SERIES-SETS/ (table.txt, run.log, gate.log)
## Resume
Done. Owed by someone who can: open the draft PR from `pr-body.md` (head claude/several-series-sets, base
claude/eval-release, draft). Then SEVERAL-SERIES-SETS-REVIEW (blind; under Amendment 8 it does not merge before PR 450
unless RELEASE-REVIEW allows). To make the series elsewhere: `ingest/tools.sh` (meson from pip if missing), then
`scripts/demo-series.sh demo-series`.
## Result
1. `scripts/demo-series.sh [OUT [SET ...]]`: twelve sets by default, each exact HTJ2K, its level series and AV1 views
   at Q 8 (DBT G 1 and 8, the rest G 8); `--plan` names each or refuses it by name. Q 24 and G 16 no longer made.
2. A view past AV1 level 5 kept only if `scripts/av1-webcodecs-check.mjs` decodes its first group on WebCodecs.
3. `usb_cine_long` pinned: 515 frames, its first 64 `usb_cine`'s digest for digest.
4. Tests first: the plan's fails on the parent, 8 mutants killed; the check's: 2 mutants killed, the route clause
   survives (the check's page loads no dav1d). Both in the gate.
5. The run (*measured*, once, a 4-core x86-64 container): 884 s, 40 series, 1.4 GB; every id served by
   series-root.sh (longest 19). Views of exact bytes: DBT 0.069-0.22, ultrasound 0.094-0.27 (table.txt).
   `usb_cine_rgb`'s view refused (grey only). `dbts_b_max` (3328x4096, level 6) decoded through WebCodecs in
   headless Chromium; a phone not tried.
6. Gate green but the decoders' rebuild (no Docker daemon; untouched); absence checks run by hand, OK.
   Fixtures: the public sets of docs/FIXTURES.md; the breast clips lossy-sourced, the liver clips the only sound cine.

For the owner: the demo's machine can now make, in one command, every series the demo needs: the five DBT volumes and
the six ultrasound clips (plus the whole 515-frame breast clip), each as the exact series and its AV1 view; the colour
clip gets no view because the view is grey only. Here it took about 15 minutes on 4 cores and 1.4 GB, so the host can
serve all of them from one server and the list. The largest volume needs AV1 level 6, which the docs called unconfirmed
in browsers: desktop Chromium decoded it; a phone is still unknown. No owner decision.
