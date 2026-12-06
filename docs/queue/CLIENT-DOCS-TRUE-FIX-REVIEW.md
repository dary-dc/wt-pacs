state: done
started: 2026-12-06 07:16 UTC
heartbeat: 2026-12-06 07:17 UTC
by: s8SEA4fk
outputs: findings here; the render script and its log in CLIENT-DOCS-TRUE-FIX-REVIEW/; nothing pushed to claude/client-docs-true, nothing merged (the branch joins the next release)
## Resume
Done 2026-12-06 07:17 UTC. Nothing left. (The claim's `by:` read 8SkJJQb4 by a slip; this session is s8SEA4fk.)
## Result

**No blocker, no new finding.** The fix is one commit, `65df42c5b` on `ebf428b7a` (`claude/client-docs-true`'s tip), author dary-dc, no trailer; it touches four files, all docs: `docs/ARCHITECTURE.md`, `docs/design/client.md`, `docs/client/design.md`, `docs/lines/client.md`. Nothing else changed.

* **B1 closed** (measured). Every ```mermaid` block of the three files rendered with `mermaid.render` in headless Chromium, Mermaid 10.9.1 and 11.4.1 (a script written here, not the fix's: `render.js`, `render.log`): at `65df42c5b` `docs/ARCHITECTURE.md` 11/11, `docs/design/client.md` 4/4, `docs/client/design.md` has none, in both versions. The same script on `ebf428b7a` fails exactly the two blocks the review named (line 169, §The fill; line 239, §Cine) with "Parse error", so the check sees the fault. The change in each is the one `;` made a comma, wording otherwise kept.
* **m1 to m4 each true to the code at `65df42c5b`**: the browser view emits `failed` with scopes `frame`, `series`, `worker` only (`controller.js`, `view-worker.js`, `view.js`); `viewer.js` asks `view.metrics()` for the visit report; `store.js` `#farthest` lets go a held frame outside `#wanted` first, then the farthest; `perDecoder` (2 by default) is the decoder's limit, and the credits row now sits under *Decided* as *not built*. Left as the fix said: `client/view/view.js` line 31's comment still lists `cache` (code). Context, not a defect: the native client (`client/native/src/view.rs` line 228) prints `failed scope=cache`; the corrected line describes the browser `View`.
* `design.html` not touched by the fix, so not reopened.
* Fixtures and limits: documents only; Mermaid from the CDN in Chromium, GitHub's own renderer not tried; no product code run, no gate (docs only).

**For the owner, in plain words.** The fix did exactly what was asked and nothing more: the two broken diagrams (how a fill flows, how the cine ticks) each had a semicolon in a label, now a comma, and I drew every diagram in the client's three documents with two versions of the drawing tool; all fifteen draw, and the version before the fix fails on just those two, so the check is real. The four small wordings match the code. One stale word stays in a code comment (`view.js`), for whoever next edits that file. The branch is ready to join the next release.
