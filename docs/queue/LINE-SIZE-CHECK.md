state: done
started: 2026-12-16T03:27Z
heartbeat: 2026-12-16T03:26Z
by: TD39h1s3
outputs: claude/line-size-check 5bf65482e (from claude/release-v0 458c6c1c3), draft PR 540 into claude/release-v0
## Resume
Done. Nothing left for this row. Its review must not merge before PR 539 is merged and client.md is under 12 288 bytes.
## Result
* `scripts/gate.sh`: one step after the comment budget; each `docs/lines/*.md` over 12 288 bytes prints
  "docs/lines/<file>.md is <n> bytes, over 12 288" and fails the gate. `docs/lines/README.md` states the limit.
* Measured (the gate's setup and steps up to this one, from a copy, since the full gate stops at its prerequisites
  here: no built WASM client): all files at exactly 12 288 pass; one at 12 289 fails naming it; mutated (limit raised to
  20 000; the step removed) the 12 289-byte file passes, so the check catches both.
* **Blocker for the review's merge:** on claude/release-v0 458c6c1c3 the step fails on client.md 14 905, codecs.md
  23 922, plan.md 29 225, release.md 65 265, transport.md 28 296 bytes; with PR 539's line docs, on client.md alone.
  The brief's "the gate on the tip passes" does not hold until both are fixed.
* Line doc not updated: release.md is being rewritten by PR 539; an edit here would conflict with it.
* Fixtures: the line files of claude/release-v0 458c6c1c3 and claude/line-docs-release-review; full gate not run.

For the owner, in plain words: the gate now refuses a line doc bigger than 12 KB and names it. It is right, but
merging it today would turn the release branch's gate red, because four line docs wait on PR 539 and client.md
(rewritten earlier tonight) is still 2.6 KB too big. So the review should merge it only after PR 539, and someone
has to trim client.md first; that trim is not queued yet.
