state: done
started: 2026-12-26 17:42 UTC
heartbeat: 2026-12-26 17:45 UTC
by: jEMU3GHg
outputs: claude/app-pieces-of-work, 0daf67277, PR 1005

## Resume

2026-12-26 17:45 UTC: done: a3ecdc8fc, 0daf67277 on claude/app-pieces-of-work (PR 1005); scratch merge into claude/app-docs-gather clean, line docs within size; next: ledger done
2026-12-26 17:44 UTC: done: §0 and A's session row corrected (a3ecdc8fc); next: §B table, channels, memory, verdict, m1, m2, fixtures, line doc; then scratch-merge size check and done
2026-12-26 17:42 UTC: claimed. Next: the brief.

## Result

Done: `docs/app/evidence/pieces-of-work.md` corrected in place on `claude/app-pieces-of-work` (`a3ecdc8fc`, `0daf67277`, PR 1005); docs only, read, nothing run.
B1 (*read* at `2c2fc1849`, the release's tip): §0's drawing gains the page → downloader channel (`link {port}`, `start {config, want}`, `dial`, `close`), the decoders' pixel ports, `waiting`, and the wake path (`watchPage` → `trigger` → `check`); the rarer messages in one line under it; A's link session is new to the release (`app-session.ts` absent at the tip).
B2 (*read* at `d42b8d2a0`): B's cine moves to the page's main thread, one `show` a period across the bridge (2 s at 10 a second: 20 `show`, 440 bytes, *measured* in the trial).
B3: B's store (no budget, a slot a slice), cache (none), plan, `sessions` and decoder threads are new to join, not replaced; §Memory says the trial has no place to obey the memory signal. Size stays large; its reason corrected.
m1 (`telemetry`, `away`) and m2 (both client commits named) closed. Standing-cost table re-read: no line moves.
Checked: every message name grepped at its commit; scratch merge into `claude/app-docs-gather` clean, line docs within 12 288 bytes. Gate not run (docs only); CI did not run.
Fixtures: the client at `2c2fc1849` and `863b412e6`; form B whole at `d42b8d2a0`; the trials' emulator and simulators, behaviour only.
For the owner: the page now draws every path today's viewer uses to talk between its parts, including the one that starts the download and the one that wakes it after sleep. In B, the trial of the native way was simpler than the page said: it keeps every picture with no memory limit, no cache and one decoder, so those parts are still to be built in, and its cine is driven from the web page one message a frame. B stays the large route.
