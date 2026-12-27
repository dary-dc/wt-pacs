state: done
started: 2026-12-27 02:47 UTC
heartbeat: 2026-12-27 02:48 UTC
by: sGJQ8rSE
outputs: claude/safari-paint-documented-ways, dbb733b03, PR 1023

## Resume

2026-12-27 02:47 UTC: dbb733b03 pushed: B1 and m1 corrected in §3–§5, cited lines re-read at d953bbedb. Next: scratch merge onto claude/safari-bitmap-handoff, line-doc size step, update docs/lines/client.md, done.
2026-12-27 02:47 UTC: claimed. Next: the brief.

## Result

Done, a reading: nothing run on a browser. `claude/safari-paint-documented-ways` at `dbb733b03`, PR 1023 (draft into `claude/safari-bitmap-handoff`), one file, `docs/client/evidence/safari-paint-documented-ways.md`.
B1 corrected in place with dated lines: row C of §3 adds step (4), by WebKit's source at `d953bbedb` (*theory*, re-read for this row): each frame's clone is posted to the page's thread, sunk into an image buffer there (a move, no pixel copy read), copied to the layer again only if the worker's copy is older, and set on the placeholder with no paint (`PlaceholderRenderingContext.cpp:69, 74, 80–87, 89, 134–147`, `RemoteImageBufferProxy.cpp:527–532`, `CanvasRenderingContext.cpp:104`).
§4: C spares the page's thread D's paint and the script's message and put, not a post. §5: PR 796's cost now names WebKit's own message to the page each frame.
m1: `setContentsToLayer` cited `:94–103`. Unchanged as decided: copy counts, the waiting call, recommendation D, C measured not held. What the post costs in time is not measured.
Line-doc size step on a scratch `--no-ff` merge onto `claude/safari-bitmap-handoff`: within 12 288 bytes (client.md at 12 288; its Safari line already dated 12-27, not touched).
Gate: `scripts/gate.sh --quick --no-browser` stopped at its prerequisites in this container (the WASM client build missing); docs-only change; CI did not run here.
In plain words: we had written that PR 796's way leaves the page's own thread idle. WebKit's code says otherwise: it still hands every frame to the page's thread to set it on the canvas, though it skips the paint the documented way needs. The recommendation does not change; the comparison is now fair to both sides.
