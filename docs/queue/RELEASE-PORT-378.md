state: started
started: 2026-12-02 00:06 UTC
heartbeat: 2026-12-02 00:08 UTC
by: 3tr9FK15
outputs: claude/release-port-378 (7048b1fa8 tests failing first, 460706a3c fix); draft PR pending

## Resume

Found: PR 452 (RELEASE-FIX-438) already carried the downloader's `lost` mark and the consumer's `{ lost }` rejection
into the release; only `Controller.showExact` still failed a lost exact ask at once. Ported: PR 378's one re-ask
after 1 s in `showExact`, keyed on `err.lost === true` (the release's form, not PR 378's `AskLostError` name).
Five tests (7048b1fa8, two fail on the release), fix 460706a3c, 61/61, seven mutants killed, comment budget ok.
Next: `scripts/gate.sh --quick` on the branch (needs wasm-pack, vendors); then the draft PR into claude/eval-release,
a note on PR 378; the line doc docs/lines/client.md; done.
