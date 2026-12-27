state: done
started: 2026-12-27 02:43 UTC
heartbeat: 2026-12-27 02:45 UTC
by: XaE7kQG2
outputs: docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-FIX-3-REVIEW/findings.md, 0a887d3ba, PR 1023 not merged

## Resume

2026-12-27 02:43 UTC: claimed. Next: the brief.

## Result

Done 12-27. Blind review of `claude/safari-paint-documented-ways` `1c5b98881..620796182` (PR 1023, draft into `claude/safari-bitmap-handoff`). Reading only, nothing run. Source: WebKit `safari-7625.2.8.18-branch` `d953bbedb` (*theory*).
Every new cited line checks at `d953bbedb`, including the placeholder's layer copy and D's page paint. Every changed claim is corrected in place. Nothing else changed. The line-doc size step passed on a scratch merge onto `claude/safari-bitmap-handoff`, with `docs/lines/client.md` at exactly 12 288 bytes.
B1 (blocker): row C's "the page's thread does nothing", §4's "C spares the page's thread" and §5's new "all in the worker" are refuted. `setPlaceholderBuffer` posts every frame to the page's thread (`PlaceholderRenderingContext.cpp:69`). There it is sunk into a buffer and set on the placeholder (`:74, :89, :134–147`), with no paint. m1: one line cite is off by one.
Not ready to merge. SAFARI-PAINT-DOCUMENTED-WAYS-FIX-4 and its review are appended. Findings: `docs/queue/SAFARI-PAINT-DOCUMENTED-WAYS-FIX-3-REVIEW/findings.md`.
For the owner: the fix's copy counts are right. But PR 796's way does not leave the page alone. WebKit hands each frame to the page's thread there too, though it does not paint it. The page's thread is spared the paint, not the message. The recommendation does not change.
