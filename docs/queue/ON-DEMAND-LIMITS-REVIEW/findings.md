# ON-DEMAND-LIMITS-REVIEW: findings on PR 567 (`claude/on-demand-limits` 71d4e0234)

Blind review, 2026-12-18, against ON-DEMAND-LIMITS's brief. Docs only (5 files, no code). **No blocker.**

Checked:
* Numbers: `server/src/transport/admission.rs:8–9` `MAX_SESSIONS = 256`, `MAX_SESSIONS_PER_ADDRESS = 16`; every new or
  corrected number in `deploy/README.md` (lines 208, 288, 388) and `docs/transport/design.md:126` matches. The log line
  `session refused: the admission bound is reached` is `server/src/transport/server.rs:134`. A search of `docs/` and
  `deploy/` for 64 and 1024 beside sessions finds only dated history (`WIRE.md:354`, `transport-conclusions.md:2857`,
  `evidence/admission.md:29–31,140`, each with its 2026-12-16 correction) and unrelated 64s (/64 prefixes, sizes).
* The known limit read against the code: `client/view/presets.js:8` on demand is `decode: 1`; `controller.js:131`
  gives `FrameStore` `budget = memoryWindow(meta)` in every preset; `#arrived` (`controller.js:162–170`) repaints only
  when `i === this.current`. The derived run re-run on 71d4e0234 (client identical to `claude/release-v0` 18c8bbb6f):
  `{"wants":40,"lastWant":"40","painted":[40],"held":[0,3,9,17,26,33,40]}`, the same as its `.out`. The cited test
  `controller.test.mjs:263` exists; controller tests 75/75.
* §Open: the three options of the brief, each labelled theory, what decides it, *Evidence: none yet*. `design.html`
  has no known-limits box, so none changes. Glossary words (memory window, admission bound) used as defined.
* Link check: 3 unresolved on the merged tree, the same 3 on the parent (pre-existing, `docs/av1/queue.md`,
  `docs/cloud-queue.md`).

Minor, none blocks:
* m1. `deploy/README.md:208–213`: "the 16 is shared by everyone behind one public address" holds over WebTransport;
  over the WebSocket through nginx every reader is one address (§One address behind nginx, line 287), so the 16 is
  shared by all of them. A pointer to that entry would say it.
* m2. `docs/client/design.md` §Known limits: "the reader sees the last frame that lands" reads as if late frames are
  shown; the code shows the last painted frame until the current one lands. "the frame on screen stays until the
  current one lands" is closer.
* m3. `docs/transport/design.md:126` now runs past the file's wrap width (cosmetic).

* m4. PR 567's `docs/lines/client.md` went to 12 417 bytes, past the gate's 12 288 for a line doc; missed here because
  the local gate stopped at its prerequisites before that step, and CI's gate on `905c06a12` failed on it after the
  merge. Fixed on `claude/release-v0` at `b6b19c4e4`: the client entry dropped (the file is its parent's again), PR 567
  recorded in `docs/lines/release.md` alone. Not a blocker of the change; a lapse of this review's merge order.

Gate: `scripts/gate.sh --quick --brief` on the merged tree stops at its prerequisites
(`client/transport/wasm/pkg/transport_wasm_bg.wasm` missing; building it fetches binaryen, which a worker does not
install). Run by hand instead: `check_links.py`, `check_links_test.py`, `comment_budget.sh`, controller tests. CI on the
push is the gate of record.
