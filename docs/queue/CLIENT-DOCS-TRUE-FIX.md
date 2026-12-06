state: done
started: 2026-12-06 06:46 UTC
heartbeat: 2026-12-06 06:48 UTC
by: HA2AQRGv
outputs: claude/client-docs-true at 65df42c5b (one commit on ebf428b7a, docs only); no PR (the row names none); not merged (the branch joins the next release after CLIENT-DOCS-TRUE-FIX-REVIEW); the render script and the gate log in CLIENT-DOCS-TRUE-FIX/
## Resume
Done 2026-12-06 06:48 UTC. Nothing left; CLIENT-DOCS-TRUE-FIX-REVIEW is due.
## Result

* **B1 closed.** `docs/ARCHITECTURE.md` §The fill: `frame {ArrayBuffer, transferred, exact} (pixel port)`; §Cine: `the frame due now, a late tick skips to it` (each `;` a comma).
* **Rendered** (measured, headless Chromium, `mermaid.render` per block, `CLIENT-DOCS-TRUE-FIX/render.js`): Mermaid 10.9.1 and 11.4.1 render 11/11 blocks of `docs/ARCHITECTURE.md` and 4/4 of `docs/design/client.md`; `docs/client/design.md` has none. The same script on `ebf428b7a` fails 2 of 11 in `ARCHITECTURE.md` (the two named lines), so it sees the fault. The file holds 11 ```mermaid` fences, not the twelve the review counted. GitHub's own renderer not tried.
* **m1**: `docs/design/client.md` §1 `failed {scope: frame | series | worker}` (the scopes `controller.js` and `view-worker.js` emit). `client/view/view.js` line 31's comment keeps the stale `cache`: code, outside a docs-only row; one word for whoever next touches it.
* **m2**: `ARCHITECTURE.md` §Messages, `metrics` sent "for `?metrics=1` and the visit report" (`viewer.js` 390, 413).
* **m3**: `docs/design/client.md` step 9, `hold`: "a frame outside the want goes first, then the farthest" (`store.js` `#farthest`).
* **m4**: `docs/client/design.md`: the credits bullet left *Rules*; the 2026-10-29 *Decided* row that already lists credits now says "*not built*" with the same code facts.
* **Gate**: `scripts/gate.sh --quick` stops at its prerequisites in this container (no built WASM client, `gate-quick.log`); not run further for a docs-only commit, and so said. `docs/lines/client.md` updated on the branch.
* Fixtures and limits: documents only; nothing of the product run.

**For the owner, in plain words.** Two of the client's redrawn diagrams (how a fill flows, how the cine ticks) showed an error box instead of a picture because a semicolon inside a label ends a line for the diagram tool; each is now a comma, and every diagram in the three documents was rendered with two versions of the tool to show they all draw. Four small wordings now match the code: the kinds of failure the view reports, that the live numbers also go into the visit report, which frame memory lets go first, and that the "credits" limit is a decision not yet built rather than a rule in force.
