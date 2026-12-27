state: done
started: 2026-12-27 06:03 UTC
heartbeat: 2026-12-27 06:06 UTC
by: cUPwo8ti
outputs: claude/cubic-queue-cap, 956a2aacc, PR 1045

## Resume

2026-12-27 06:05 UTC: §7 edited and line doc at 956a2aaccc; next: merge onto claude/release-v0 in a scratch tree, comment budget and line-doc checks, then done
2026-12-27 06:03 UTC: claimed. Next: the brief.

## Result

Done. `claude/cubic-queue-cap` 8edf9da0c (§7) and 956a2aacc (line doc), PR 1045 (draft), from 77ced7c30 via e4b7f9c62; verdict none kept; `design.md` unchanged ("partly fit" still true).
B1: §7 now says the account fits K1's 22 misses under 10 packets (0.27–0.30 × the least) and, of R1D's 26, only the 6 at 6.8–8.0 ms (0.25–0.30 ×); 10 at 8.4–15.6 ms (0.32–0.59 ×) are over K1's band, 10 at 19–130 ms (0.71–4.85 ×) are the rate fall. The quarter sentence is limited to K1's misses and each cell's smallest (0.25–0.27 ×); R2I and WIFI-HELD reach about half, R1D 4.85 ×.
The review's "16 at 0.25–0.71 ×" corrected: those 16 run 0.25–0.59 ×; 19.0 ms (0.71 ×) is the first of the rate-fall 10.
m1: "Not explained" marked "among them", with R1I's 18 of 28 and R2D's 2 at 16–32 added.
Checked: every number recomputed from `lab/cubic-queue-cap/rows-{viewer,long}-2026-12-27.jsonl` by this session's own script (derived; packets = logged rate × least / 1452). Fixtures: relay ≤ 30 Mbit/s, one Chromium build, no phone. Merged onto `claude/release-v0` (clean): comment budget ok, line docs within 12 288 bytes (transport 12 281), doc links: 3 unresolved, all already on `claude/release-v0`, none in these files. The rest of the gate not run (doc only).
Not in scope, seen: R1I's misses under 10 packets also run to 1.95 × the least; §7 claims no fit for them.
For the owner: the page had said a delay built into the phone's network stack explains one kind of failed check. That was true for the clean test line, but not for most of the falling-rate line's failures, which are too large. The page now says which failures the explanation covers and which it does not. Nothing about the decision changes: no rework, the question stays closed to you.
