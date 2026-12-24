state: done
started: 2026-12-24 02:19 UTC
heartbeat: 2026-12-24 04:18 UTC
by: h45S5hXB
outputs: claude/safari-bitmap-handoff, 6468c938e, PR 796

## Resume

2026-12-24 03:50 UTC: 723bd80ca: where.txt path cut (personal-path check); gate log pushed (stops at WASM). B's run 51503392105 in progress (51503834405 cancelled). Next: rows to lab/safari-draws/rows/handoff-b/, §7 result, §8 verdict, design.md, done.
2026-12-24 03:47 UTC: 15d33bb84: form B (WebKit alone) built, §6 re-check broke the bound again (+2 ms step, +3 ms cine), §7 pre-registered; run 51503392105 queued. Next: rows to lab/safari-draws/rows/handoff-b/, §7 result, §8 verdict + restore answer + owner text, design.md Open entry, gate, PR 796 body, done.
2026-12-24 03:37 UTC: 82eddc317: README and line docs (within size). Re-check run 51501814180 in progress. Next: its rows to lab/safari-draws/rows/handoff-cost/, §6 result, §7 verdict, design.md Open entry, gate, done.
2026-12-24 03:36 UTC: 6661f596d: §5 counted run 51497424167 (Safari freed: checks 12/12, 0 of 72 waits; Chrome cine +3.7-4.1 ms, two modes in both trees); §6 re-check pre-registered, run 51501814180 in progress. Next: §6 results, §7 verdict, design.md, line doc, PR 796 body, done.
2026-12-24 03:28 UTC: Counted run 51497424167 at 9ff9ffed7 still in progress (03:40). Next: rows to lab/safari-draws/rows/handoff/, handoff_summary.py, §5-§6, form B commit.
2026-12-24 03:08 UTC: Counted run 51497424167 at 9ff9ffed7 in progress; 51497631495 (a summary script's push) cancelled. Setup: Safari after 0 of 72 points over 10 s (before 31), Chrome cine paint median +7 to +15 ms after (bound broken: form B per §1). Next: rows, §5-§6, form B commit.
2026-12-24 03:07 UTC: Setup run 51492605436 rows committed (check arms void: KeyError fill, fixed 9ff9ffed7). Counted run 51497424167 at 9ff9ffed7 in progress. Setup shows Safari after: no loss, stand-in 6/6; Chrome cine paint ~+12 ms after. Next: rows to lab/safari-draws/rows/handoff/, §5-§6.
2026-12-24 02:56 UTC: 718c03b3f pushed: two redundant clears removed (spec quoted in §2), mutants run locally (both new caught). Run 51492605436 (bd50164bd) counted; a second run at 718c03b3f queued as confirmation. Next: rows, §5-§6, design.md, line doc.
2026-12-24 02:41 UTC: Draft PR 796 into claude/release-v0. Run 51492605436 at bd50164bd in progress; check.mjs mutate running locally to /tmp/claude-0/mutate.log. Next: rows, §5-§6.
2026-12-24 02:38 UTC: Run 51492605436 at bd50164bd in progress (The rounds). Next: download artifacts (gh api runs/51492605436/artifacts), rows to lab/safari-draws/rows/handoff/, summary, §5-§6, design.md, line doc, draft PR into claude/release-v0.
2026-12-24 02:34 UTC: Pushed 7f041450b (hand-off in client/paint/paint-worker.js, bitmap-hand-off.md §1-§4 pre-registered, rig) and bd50164bd (workflow safari-bitmap-handoff.yml). Next: wait the run, commit rows to lab/safari-draws/rows/handoff/, write §5-§6, design.md, line doc, draft PR into claude/release-v0.
2026-12-24 02:20 UTC: Branch claude/safari-bitmap-handoff at 33c04eab5: release-v0 + safari-hold-source + safari-draws-release merged. Next: design note, then the hand-off in client/view/view-worker.js, then a pre-registered page and the two rigs.
2026-12-24 02:19 UTC: claimed. Next: the brief.

## Result

Done: `claude/safari-bitmap-handoff` `6468c938e`, draft PR 796 into `claude/release-v0`, not merged. Page `docs/client/evidence/bitmap-hand-off.md`, pre-registered at `7f041450b` (§1–§4); §6 and §7 each pushed before their runs (`6661f596d`, `15d33bb84`).
Built: in WebKit the paint module draws on its own WebGL2 canvas and hands each paint to the transferred canvas as an `ImageBitmap` (form B, the tip). Elsewhere it draws as before. Form A (one path for every browser) is the `82eddc317` paint module. `view.js` is unchanged. The paint check's probes run on both paths, with an engine probe; five new mutants, all caught.
Measured (macos-15 and macos-26 runners, virtual GPUs, Safari 27.2, Chrome 159; the release `8d8f81d40` and the same pages with this module, 18 arms interleaved): in Safari, A (run 51497424167) and B (run 51503392105) each passed every check exact, 12 of 12. No reader point waited over 10 s, where before 28 and 30 of 72 waited 13–17 s. No context was lost, and the stand-in never held. Setup run 51492605436 is not counted: its check arms hit a harness KeyError, fixed.
Chrome under A: about +2 ms a step and +3 ms a cine paint at a 1024-wide canvas (run 51501814180, 10 rounds a tree). That breaks the pre-registered bound, so B was built. It sits at the edge of the runners' spread: B's run broke the cine bound with code identical to before's in Chrome.
Restore: no after round reached it. It can go if it was kept for the hold alone (theory: other kinds of context loss were not measured).
Gate: stops at the missing WASM build here (log in the ledger). The touched steps were run by hand and pass: paint check and mutants, paint settle, comment budget, links (the base's 3), personal paths, line docs within 12 288. No fix row is needed: the harness fault is fixed here, and the cine spread is a limit of the measurement.
For the owner: on GitHub's test Macs, Safari froze our viewer for about 15 s at a step or a jump. With this change it never froze, and every picture was exact. In Chrome the same change cost about 2–3 thousandths of a second a picture, which these machines can only just see, so it applies to Safari and iPhone browsers only. A real Mac or iPhone is still owed.
Owner decision: merge PR 796 as form B (the tip) or form A (`82eddc317`), and decide whether the restore stays.
