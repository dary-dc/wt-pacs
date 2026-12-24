state: done
started: 2026-12-24 10:28 UTC
heartbeat: 2026-12-24 11:03 UTC
by: CX2L3piC
outputs: claude/nearby-strip-design, d55cf7c38, PR 799 (draft); CI mirror claude/release-nearby-window-on-gather-6

## Resume

2026-12-24 10:53 UTC: PR 799 body updated; waiting on CI run 51567984442 (mirror claude/release-nearby-window-on-gather-6); then ledger done
2026-12-24 10:43 UTC: Gate local stops at missing WASM pkg (container); CI mirror claude/release-nearby-window-on-gather-6 run 51567984442 on d55cf7c38; next: wait for it, update PR 799 body, ledger done
2026-12-24 10:41 UTC: Mutants done (all killed but M7b, one timer turn); line doc d55cf7c38; next: gate.sh --brief --log /tmp/wt-ledger/docs/queue/NEARBY-WINDOW-ON-GATHER-6/gate.log, then the release-* CI mirror
2026-12-24 10:37 UTC: Fix (1) f04c01ae3 and census drain pushed; all view/transport tests green; next: mutants (802's, 799's reviews), line doc, gate, CI mirror
2026-12-24 10:28 UTC: Merged gather-6 into claude/nearby-strip-design d44a54212 (pushed); next: fix connect()'s per-caller issueFill, then the census
2026-12-24 10:28 UTC: claimed. Next: the brief.

## Result

Done. `claude/release-gather-6` (`f177083f8`) is merged into `claude/nearby-strip-design` (merge `d44a54212`), with the import union and both sides of design.md's *nearby* row kept. Tip `d55cf7c38`, PR 799 updated.
(1) Fixed in `f04c01ae3`: a dial now issues its fill once. Before, `connect()` issued a fill for every command that had waited on the dial. 802's re-dial test failed before the fix, as found (frame 24 went on the wire 12 times), and passes after it. What it removes: the per-caller issue.
(2) This was the test harness's timing, not behaviour (`c8ce0b9fe`). The census read the store before the downloader's messages had landed, since each message now runs as its own task. Its new places changed between runs (g 1 split from 2 335 to 2 670). Once the census waits until no message is in flight, it finds exactly 1 153 g 8 split places, all reading down, as on 799 alone. 799's window in frames holds on the release's downloader. No behaviour fix was needed and nothing is left for the owner.
Checked: the window, controller, presets, view, view-worker, clock, depth-cut, downloader, cache and consumer tests all pass. The mutants are in `mutants.txt`: all of 802's and 799's reviews' mutants are killed, with M4 and M5 giving 2 857 and 0 places, the reviews' own figures. Undoing (1) is killed, and so is the census's earlier drain. One mutant survives (M7b): a drain of one timer turn without the in-flight loop. It is named for the review. CI's whole gate is green on the mirror `claude/release-nearby-window-on-gather-6` (run 51567984442). The local gate stops at a missing prerequisite, the WASM client build (`gate.log`). The line doc is 12 276 bytes, and `claude/release-v0` is already in the branch.
Fixtures and limits: Node tests with a stand-in transport and decoders on a 50-frame series at g 1 and g 8. Nothing here is measured.
In plain words: the two branches now work together. A reconnect used to ask for the same frame once for every request that had queued behind it; it now asks once. The second failure was a test checking too early, not a fault in the viewer.
