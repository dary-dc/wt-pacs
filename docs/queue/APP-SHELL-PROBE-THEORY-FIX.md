state: done
started: 2026-12-21 16:00 UTC
heartbeat: 2026-12-21 16:03 UTC
by: 8LgypzmW
outputs: claude/app-shell-probe-theory, 612754b11, PR 581

## Resume

2026-12-21 16:02 UTC: 2026-12-21 16:25 UTC: §9 fixed (B1 argued and traced, M1, m1-m4, n1-n2) and pushed at 1c8d826e4; check_links clean for the file. Next: docs/lines/native.md entry, PR 581 body, done.
2026-12-21 16:00 UTC: 2026-12-21 16:02 UTC: claimed; branch claude/app-shell-probe-theory at e511e36e9 read. Next: re-read B1's WebKit lines at WebKit-7625.2.8.18.3 (raw.githubusercontent.com), then edit §9 B1, M1, m1-m4, n1-n2.
2026-12-21 16:00 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: every finding of APP-SHELL-PROBE-THEORY-REVIEW closed in place in §9 of `docs/native/evidence/app-shell-options.md` on `claude/app-shell-probe-theory` (`1c8d826e4`, line doc `612754b11`); PR 581 body updated; nothing merged.
B1 holds; it was re-read at `WebKit-7625.2.8.18.3` and not argued. The isolated process is launched only from the network process, and a scheme-handler load never reaches it. Also read and found not to swap: the UI process's `decidePolicyForResponseShared`, which only disowns the opener, and the web process's in-process group switch. The one other Isolated launch is for service and shared workers (`WebProcessPool.cpp:693`).
So an app-scheme page reads `crossOriginIsolated` true and has no `SharedArrayBuffer` (derived). i1 now tests the memory, and i1b (the page over https) was added.
M1: threaded decoders need isolation; the shipped builds are single-threaded. m1: the allowlist is behind a flag on by default. m2: I1 and I3 are derived. m3: I4's reason is now theory. m4: `WEB_MESSAGE_ARRAY_BUFFER` is recorded. n1 and n2 are noted.
Limits: documents and engine source only, nothing run; "derived" holds at Chromium `153.0.8010.0` and the WebKit tag named; which iOS release carries that tag was not found. `check_links.py` shows 3 unresolved, as on the base. Documents only, so the gate was not run.
In plain words: on an iPhone, a page the app serves itself is told it is isolated but does not get the shared memory; only a page loaded from the network gets it. The viewer does not need that memory today, so it still runs, and the iPhone check now tests the memory itself.
Owner's decision: none.
