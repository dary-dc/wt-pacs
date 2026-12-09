state: done
started: 2026-12-09 16:16 UTC
heartbeat: 2026-12-09 16:18 UTC
by: jAcjciWp
outputs: findings in this file; API-V0-CANDIDATES set blocked for the owner (the fix loop's second round, docs/agents/reviews.md); nothing pushed to claude/api-v0-candidates, nothing merged
## Resume
2026-12-09 16:16 UTC: claimed (docs/queue-client-2026-12-09.md, first due row by the procedure: queue-2026-11-30.md, -12-05.md and -12-09.md have none due; VIEWER-FLOW running; the fix 3cd50677e by 9uFvqKe2, d0b95fcbf by xpjv1P7C, not this session).
2026-12-09 16:18 UTC: done. The fix read against the code at 5ae01d87e (what the page pins) and at the release's tip d5ec80742; one blocker open (B2); second review round, so API-V0-CANDIDATES is blocked for the owner. Next: the owner's word on H (below); API-V0-GATHER leaves claude/api-v0-candidates out until then.

## Result

**B1 closed in part; one blocker, B2, open.** `claude/api-v0-candidates` `d0b95fcbf..3cd50677e` (docs only: `docs/design/api-v0.md` §4 H, `docs/lines/client.md`; no other file), read at `5ae01d87e` and `d5ec80742`. Merges clean into the tip (`git merge-tree`); `scripts/check_links.py` 0 unresolved.

* **B1, H1's line (read, holds).** `glossary.md` 76 (level series: "entry F + *i* its rest"), `downloader.js` 76, 280-286 (`rest` parked and joined), 287 (`const head = prefixes.get(i)`), 446 (`const [head] = wire`): as cited; at the tip 285 and 443. H1 rightly rejected.
* **B2 (blocker): H2's line is false, and `first` is taken by B1's own standard.** The page says "`first` and `after` ... neither names a concept in the glossary or the downloader (read)". Read: `decodeFirst` names the keep-ahead's **decode part** (glossary 98) as "the want's first `decodeFirst` frames": `downloader.js` 90, 348-351, 789, 926; the same field crosses `consumer.js` 178-181, `store.js` 73-76, `controller.js` 93-95, 242-259, 312, 386, 414 (6 hits in the downloader at the tip). A priority `"first"` (the want's first `askDepth` frames) would be a second prefix of the want called "first" in the same file, the collision B1 rejected for `head` (also a local, 139 and 552). `after` holds: comments only in the downloader, no glossary term.
* **m1.** H1's line says `serveWant`'s head is "not the want's first `askDepth` frames", but `serveWant`'s own comment (440; 437 at the tip) reads "The want's head first: one run while it ascends D_min frames": a third use, which strengthens the rejection; the line understates it.
* Fix sketch (not applied, the brief changes nothing): H2's line names the `decodeFirst` overlap and either keeps H2 with that cost stated or recommends a pair checked free; read free at `5ae01d87e` in `client/` code and `docs/glossary.md`: `front`, `soon`, `urgent` (0 hits each; a reader's choice, not judged).

Fixtures and limits: a read of two revisions and a grep; nothing run in a browser, nothing built; the word checks are whole-word `git grep` over `client/` and the glossary, not `lab/` or `server/`.

**For the owner, in plain words.** The review before this one caught that the proposed new names for the downloader's two decode priorities, "head" and "rest", were already in use, and switched the recommendation to "first" and "after", saying both were free. "After" is free; "first" is not quite: the want already carries a "decode the first N frames" setting (`decodeFirst`, the keep-ahead's decoded part) through four files, so calling the priority "first" would give the want two different "first" groups, the same kind of clash the switch was meant to avoid. It is a naming note on a page of candidates, nothing in the product changes, but the page states it as checked, so it is wrong as written. This was the last review round the rules allow, so the candidates page waits for your word: accept it with one line added naming the clash (keeping "first" knowingly, or picking an unused pair such as "urgent" and "soon"), or one more fix round. Until then the gather leaves this page out.
