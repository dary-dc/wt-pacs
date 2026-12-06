state: done
started: 2026-12-06 06:24 UTC
heartbeat: 2026-12-06 06:24 UTC
by: 2cihqkgV
outputs: findings here; nothing merged, nothing pushed to claude/client-docs-true; CLIENT-DOCS-TRUE-FIX and its review appended
## Resume
Done 2026-12-06 06:24 UTC. Nothing left; CLIENT-DOCS-TRUE-FIX is due (B1).
## Result

**One blocker, four minors** in the four commits on `claude/client-docs-true` after `abc59e2c7` (head `ebf428b7a`), each claim read against the code at `abc59e2c7`.

* **B1 (blocker).** Two Mermaid sequence diagrams the commits changed no longer render: `docs/ARCHITECTURE.md` §The fill (block at line 169) and §Cine (line 239) fail with "Parse error ... got 'NEWLINE'" in Mermaid 10.9.1 and 11.4.1. A `;` in a message text ends the statement: line 183 `frame {ArrayBuffer, transferred; exact}`, line 247 `the frame due now; a late tick`. The base `abc59e2c7` renders all twelve blocks of the file; the other ten and the four of `docs/design/client.md` render. Fix: a comma for each `;`.
* m1. `docs/design/client.md` line 24: `failed {scope: frame | series | cache | worker}`: no code emits `cache` (emitted: `frame`, `series`, `worker`; `view.js` line 31's own comment carries the same stale word).
* m2. `docs/ARCHITECTURE.md` line 489: `metrics` is sent for `?metrics=1` and also for the visit report (`viewer.js` lines 390, 413).
* m3. `docs/design/client.md` line 124, step 9: `hold` lets go first a frame outside the want, then the farthest (`store.js` `#farthest`), not only "the farthest".
* m4. `docs/client/design.md` line 50 keeps the credits rule under Rules while marking it not built; an unbuilt rule reads better under Decided.
* Checked and true: §Messages' 12 kinds to the downloader and 12 back match `downloader.js` `command` and every `toConsumer` (none missing, none invented), each product sender (`fill`, `cancel` have none; `check` on `pageshow`, `freeze`, `resume`, visible `visibilitychange`); the view worker's intents, calls and events match `INTENTS`, `CALLS` and every `emit`; the life of one frame's ten steps name functions that exist and run in that order; all 127 identifiers the commits cite exist in `client/` or `lab/`; `?view=page` is refused by name (`viewer.js` line 45); transferred pixels are the default (`decoder.js` `shareFrames`); `design.html` opened in Chromium with no console error, the cache box in the downloader's lane, its arrow "read · write when quiet" from the downloader, the exact frame's arrow into the store. No page-view claim left as current in the three files.
* Fixtures and limits: documents only; nothing run but the rendering (headless Chromium, Mermaid 10.9.1 and 11.4.1 from a CDN; GitHub's own renderer not tried) and the page opened from disk.

**For the owner, in plain words.** The writer made the client's three documents match the code, and they do: every message between the parts, every call and event of the view, and the ten-step walk of one frame from your scroll to the paint check out against the code line by line. One thing breaks: two of the redrawn diagrams use a semicolon inside a label, which the diagram tool reads as the end of a line, so on GitHub those two pictures (the fill and the cine) show an error box instead of a drawing. A one-character fix each; a short fix row is queued. Four small wording points are listed for the same pass.
