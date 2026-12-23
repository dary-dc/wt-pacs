state: done
started: 2026-12-23 08:44 UTC
heartbeat: 2026-12-23 08:46 UTC
by: BYhXKfis
outputs: claude/safari-stepping-stall 8914c043f, PR 726 (draft, not merged)

## Resume

2026-12-23 08:45 UTC: Corrections pushed at 8914c043f (page §3/§5/§6/§7, design.md, redial, line doc 12287 B on scratch merge); next: gate --quick --no-browser, PR 726 title/body, done
2026-12-23 08:44 UTC: Claimed; editing the page §5–§7, design.md §Open, redial correction, line doc, PR body on claude/safari-stepping-stall (at 0405a5b9a); no run
2026-12-23 08:44 UTC: claimed. Next: the brief.

## Result

B1 closed in words, no run, on `claude/safari-stepping-stall` at 8914c043f (PR 726, title and body corrected; not merged).
`where-safari-holds-the-asks.md` corrected in place (*Corrected 2026-12-23*): §3's probe crosses the view worker and the
downloader; §6 now says the stall is in the page's workers (not transport, not server), which worker not read; the view
worker posted the loss 0.48–1.00 s before the release, which falls 16.04–16.10 s from the first step (spread 0.06 s vs
the loss's 0.61 s); the page's main thread ran on time (`2s` steps to 12.02 s). Per-round rows added to §5; §7 rewritten.
Echoes fixed: `design.md` §Open, `redial-after-a-drop.md`'s correction, `docs/lines/client.md` (12 287 bytes on a scratch
merge onto `claude/viewer-across-drops`, limit 12 288).
m1: 20 of 20 is the stall and loss; silence 16 of 16; asks within 0.1 s 8 of 8. m2: §3 names Safari sessions outliving
rounds (first round holds the same). m3: §5 names the unread TLS-handshake line.
Every changed number found in the review's `recompute.txt` or the committed rows (step times read from `held.jsonl`).
Fixtures: two macOS arm64 runner VMs (virtual GPU), Safari 27.2, Chrome 159, loopback, the 80-frame grey series, one run.
Not run here: `scripts/gate.sh --quick --no-browser` stops at prerequisites (no WASM build in the container; log in
`docs/queue/SAFARI-STEPPING-STALL-FIX/gate.log`); docs-only change, comment budget passes; CI's run to be read.
For the owner: the earlier wording blamed the drawing worker alone; the rows only show the viewer's own workers hold the
frames for ~16 s, not which one. The fix row now first tells the two apart. SAFARI-STEPPING-STALL-FIX-REVIEW is next.
