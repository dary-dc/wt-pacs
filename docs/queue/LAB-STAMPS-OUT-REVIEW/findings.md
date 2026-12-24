# LAB-STAMPS-OUT-REVIEW: findings (2026-12-24)

Blind review of PR 805, `claude/lab-stamps-out` 609b3ab68 into `claude/release-v0` (base 8d8f81d40), against the
LAB-STAMPS-OUT brief and §Reviews of `docs/queue-measure-2026-12-22.md`. The reviewer wrote none of the work.

## Against the brief

* `downloader.js`'s per-frame `rec.stamps.mediaReads = session?.stats().mediaReads` is gone; the first-frame `boot`
  carriage (`bootCarried`) is gone; the existing `telemetry` reply gains `mediaReads` (read when asked, `null` with no
  session) and `boot` (a copy). The consumer's closed-state reply gains both as `null`.
* Readers moved: `controller.js` `ledger` asks `client.telemetry()`; `view-worker.js` needs no change (it already
  spreads `l.boot` under its own stamps); `lab/viewer/levers.js` takes `mediaReads` from the ledger;
  `lab/downloader-cost/page.js` asks the telemetry in its `stats`. A grep of `client/` and `lab/` finds no other reader
  of `stamps.mediaReads` or `stamps.boot`.
* Nothing outside the brief: the other changes are a contract clause's comment, the evidence page corrected in place
  (`view-worker-start.md`, the model the docs rules name) and the line doc. No flag, no new door.
* Simpler form: none found; the brief's form is the one built.
* Product telemetry (`client/viewer/telemetry.js` `reportOf`) picks its fields by name, so neither new field reaches the
  report sent to the server.

## Claims rerun (this container, Node fakes only; no browser, no timing)

Green on 609b3ab68: `downloader.test.mjs`, `consumer.test.mjs`, `controller.test.mjs` 82/82, `view.test.mjs` 17/17,
`view-worker.test.mjs` 4/4, `levers.test.mjs`, `start-summary.test.mjs`. `comment_budget.sh` ok.
`gate.sh --quick --parts lab` green on the scratch merge onto `claude/release-v0` (fb0785a0e, `gate-lab.log`);
the product part stops at its prerequisite, no WASM client in this container (`gate.log`), as the row's own run did.
No CI ran on the PR's head (no check runs on 609b3ab68).

## Mutants redone (each restored after)

| mutant | test that fails |
|---|---|
| the per-frame `mediaReads` stamp put back | downloader: 2 checks (frames stamped; reads asked 4, not 1) |
| the first-frame `boot` carriage put back (module flag, as before) | downloader: 1 check (1 frame stamped) |
| the reply without `mediaReads` | downloader: 1 check |
| the reply's `boot` emptied | downloader: 1 check (stamps in order) |
| `ledger` not asking the telemetry | controller: 1 test |
| `levers.js` ignoring the ledger's `mediaReads` | levers: 1 check |

## Minors (none blocks; by this file's rule, gathered by one row at the end, no fix row for them alone)

* **m1.** On the scratch merge, `docs/lines/client.md` is 12 451 bytes, over the gate's 12 288 (the base is 12 283):
  the gate's line-doc step fails on the merged tree. The row's added 12-24 paragraph (168 bytes with its blank line)
  is what puts it over; dropping it, or 163 bytes elsewhere, clears it. Trim at merge.
* **m2. Derived, not measured.** The row's Result says the new `mediaReads` equals the old unless a stream is read
  between the last frame and the ask. Two more cases differ: after a re-dial the reply reads the current session's
  count only (the old was the highest any frame saw, across sessions), and in `lab/downloader-cost`'s `warm` scenario
  it includes the warm ask's reads. No reader depends on either today: `reads.mjs` runs `scenario=fill` only;
  `lab/viewer` reports `resumes` beside the reads.
* **m3.** `lab/downloader-cost/page.js`'s change is checked by syntax only here (no browser in this container).

ready to merge: claude/lab-stamps-out, 609b3ab68 (with m1's trim, or the merged gate's line-doc step is red)
