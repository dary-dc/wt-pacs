state: done
started: 2026-12-23 06:31 UTC
heartbeat: 2026-12-23 07:40 UTC
by: Tdd1aRtr
outputs: claude/on-demand-from-kept, 938c4f807, PR 702

## Resume

2026-12-23 07:38 UTC: Line doc at 938c4f807 (sizes checked on a scratch merge onto release-v0); gate --quick running; next: gate log to the ledger, PR 702 body, done.
2026-12-23 07:37 UTC: Results and verdict pushed at 08cd662b9 (c8 proposed); next: line doc, the line-doc size check on a scratch merge onto release-v0, gate, PR body, done.
2026-12-23 07:22 UTC: g1024x192 at 76 of 135 rows, committed at 11c776251; next: the rest, §4's results, line doc, done.
2026-12-23 07:12 UTC: g1024x64 done (9ccda5118); g1024x192 rows landing, committed at 2dd1817f3; next: its last rows, §4's results, line doc, done.
2026-12-23 07:01 UTC: g1024x64 counted, 5 rounds, rows at 9ccda5118 (order recomputed ok); g1024x192 running; next: its rows, then §4's results, line doc, done.
2026-12-23 06:52 UTC: Counted runs going (started 06:47): g1024x64 rows committed to 6e3cf442b as they land, then g1024x192; next: commit rows each round, then §4's results, the line doc, done.
2026-12-23 06:46 UTC: §4 pushed at ead779925 before any counted run. Counted runs started 06:47 (g1024x64 then g1024x192, 5 rounds x 27 cells, seed 20261224), rows to lab/on-demand-scroll/rows/g1024x{64,192}.jsonl, committed as they land; if stalled: resume with run.mjs --first-round <next> on the fixture short of 5 rounds (script in the session's scratch, its command in §4's Schedule).
2026-12-23 06:41 UTC: Step 1 pushed b06c721ac. Harness: arms nearby, c8 (the advocate's patch, byte-identical), heldPeak/heldAtFirstStep/toFrame0Ms, keep verified in a fresh tab (192-frame writes need 20 s); uncounted pilot on g1024x192 running; next: write and push §4 before the first counted run.
2026-12-23 06:33 UTC: Step 1 pushed (b06c721ac: page and design.md corrected in place); next: §4's protocol, harness arms nearby and c8, 192-frame g1024; push §4 before any counted run.
2026-12-23 06:31 UTC: Claimed 06:31; building series-server, pack-series and g1024 at 64 and 192 frames in scratch; next: step 1, the page's corrections in place on claude/on-demand-from-kept (PR 702), push.
2026-12-23 06:31 UTC: claimed. Next: the brief.

## Result

Done. `claude/on-demand-from-kept` at `938c4f807`, draft PR 702 updated (into `claude/release-v0`, not merged).
(1) §3 corrected in place, dated (`b06c721ac`): on a 64-frame series inside the 128-frame window the submitted (c) is *nearby*; m1 (a) scoped to software GL's paint and a bar it cannot clear; m2 (b) a memory option, three tests a build rewrites; m3 the rest cell a decoded *nearby*; n1 0.45. `design.md`'s Open line moved.
(2) §4 pushed at `ead779925` (06:46:33) before the first counted row (06:48:35): today, A/A, nearby, c, c8 (the advocate's patch byte for byte); g1024 at 64 and 192 frames; 5 rounds x 27 cells each, seed 20261224; orders and medians recomputed (`docs/queue/ON-DEMAND-FROM-KEPT-FIX/recompute.py`, the review's logic). No miss, no error.
Measured (one 4-core cloud host, software GL, headless Chromium 159, synthetic unchecked g1024, loopback, full sweeps): at 30/s c8 1.00 of the steps' own frames on both series against today's 0.67/0.70 (A/A 0.06/0.03): clears the bar; ties c (1.00/0.98) and nearby (0.97/0.95). An open that stops: c8 decodes 8, nearby and c 64/128. Refuted: every decode-ahead arm paints frame 0 25-54 ms later than today.
Verdict by §4: c8 proposed for a build; (c) as submitted is nearby under another name.
Gate: not run whole (the WASM client prerequisite needs wasm-pack, not installed); comment budget and link check pass; line-doc size checked on a scratch merge onto release-v0 (client.md 12283: one no-run pointer dropped). No CI gate for this base.
Plain words: the small form of your idea (8 slices decoded around you from the copies on the device) shows every slice of a fast scroll, as the default nearby preset does, but an open that stops costs 8 decodes, not 128; the first picture comes about 30 ms later than today's on demand.
Owner: whether on demand stays a choice beside nearby; if yes, c8 is the form to build.
