state: done
started: 2026-12-24 15:34 UTC
heartbeat: 2026-12-24 15:39 UTC
by: vc7KjpwB
outputs: claude/memory-budget-from-device, 74254bdf1, PR 820

## Resume

2026-12-24 15:38 UTC: design page pushed (4120e6ab3); next: native design.md Open line, client design.md line, line doc, draft PR into claude/release-v0
2026-12-24 15:34 UTC: claimed. Next: the brief.

## Result

Design, nothing built or run: `docs/native/evidence/memory-that-follows-the-device.md` on `claude/memory-budget-from-device` 74254bdf1, draft PR 820 into `claude/release-v0`.
Sourced (verbatim, 2026-12-24): every system gives an app the room now and a warning (iOS os_proc_available_memory and the memory warning; Android availMem/threshold and onTrimMemory, per-app levels from API 38; Windows GlobalMemoryStatusEx and the low-memory notification; macOS the memory-pressure source only, no per-app room; Linux MemAvailable, cgroup memory.max, PSI). Only iOS gives the app's own limit, and not the WebView's.
Derived from the code: on dbts_b_max (26 MiB frames) the native window's store is 64 of about 400 MiB we hold; the decoders' i32 scratch (3 x 52 MiB, never shrunk) and K=4 frames awaiting credits each outweigh it. Base process and decoder heaps not known; cheapest measurement named (peak resident memory, N=1..3, store 0).
Rule (theory): count every part; store = half the room less the rest; re-read on open, foreground, warning and growth (no polling); halve on a warning; grow back one floor a minute after 60 s quiet; floor 8 frames in whole groups with 1 decoder, 1 credit; below it shed decoders, credits, then the store; refuse to open rather than be killed. Removes the fixed --budget default and the scratch held forever.
Browser: only a budget the host may pass over the local link (Android, desktops; not iOS); deviceMemory stays out.
Refuting test (§5): a phone filled with 0/3/6 apps, fixed 64 vs 512 vs the rule, interleaved; pre-registration owed.
No fix row appended: the scratch waste is in the paused native client (the owner, 2026-11-15), and the rule frees it when built.
Fixtures and limits: dbts_b_max by arithmetic only; no device; the half, 60 s and growth step assumed. check_links: 3 unresolved, same as base.
For the owner: an app can follow free memory (every system tells it); a web page cannot. Adopt the rule provisionally? It is a guess until a phone full of other apps tests it.
