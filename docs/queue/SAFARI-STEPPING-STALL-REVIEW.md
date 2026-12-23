state: done
started: 2026-12-23 08:30 UTC
heartbeat: 2026-12-23 08:35 UTC
by: uyc6PagE
outputs: docs/queue/SAFARI-STEPPING-STALL-REVIEW/ (findings.md, recompute.py/.txt) at eb1fc732a; fix row SAFARI-STEPPING-STALL-FIX + review appended; PR 726 not merged

## Plan

Decided: whether PR 726 (`claude/safari-stepping-stall`, verdict (a)) stands as written; not merged.
Checks, by §Reviews for a measurement, each from the branch and its rows, not from the page's words:
1. the pre-registration commit (0efc53bbc) precedes the counted run (51283299912) and its rig commit (ab1b92d5b); what changed between them;
2. the committed rows are the counted run's artifacts (run id, commit, images) and say what the page says;
3. the page's numbers (16.04–16.11 s hold, 15.04–15.65 s loss, 20 of 20, Chrome 1.15 s) recomputed from the rows by a script written here;
4. the claim stays inside the fixtures (two macOS VMs, virtual GPU, loopback, one series); the ws arm and any void named;
5. each arm at its best (Chrome's and the ws arm's setup; pace arms); the derived "never repaints" claim checked against the code;
6. nothing outside the brief changed (`git diff claude/viewer-across-drops...`), comment budget, line-doc size on a scratch merge.
Ends "ready to merge" wording per the row (not merged) or blockers as fix rows + reviews in the queue file.

## Resume

2026-12-23 08:33 UTC: rows recomputed (all page numbers match); B1 found: probe crosses view worker+downloader, view worker posted the loss 0.48-1.00 s before the release at paint+16.04-16.10 s, 16 of 16. Next: comment budget + line-doc size on scratch merge, findings.md, fix row + review appended
2026-12-23 08:30 UTC: claimed. Next: the brief.

## Result

Done: not ready to merge; one blocker, three minors (`docs/queue/SAFARI-STEPPING-STALL-REVIEW/findings.md`). Blind read of PR 726 at `0405a5b9a`.
Held: the page was pushed (`0efc53bbc`, 07:51) before both runs, and it was not changed before the counted run 51283299912 (`ab1b92d5b`, 08:09). The rows are what it says: 2 jobs × 12 rounds, no void. Every number recomputes (`recompute.py`, `recompute.txt`). The WebSocket arm rules out the transport and the server. The missing context-restore handler is real. The workflow keeps the CI rules. Comment budget OK. `client.md` is 12 284 bytes on a scratch merge.
B1: the verdict names the view worker's thread, held until Safari loses the WebGL2 context. The rows do not show that. The probe's answer also waits on the downloader's worker. The view worker posted the loss 0.48–1.00 s before the probe answered again (16 of 16 probed rounds). The release came at 16.04–16.10 s from the step whatever the loss's time, which ranged 15.04–15.65 s. Measured, 2 macOS VMs, virtual GPU, loopback, 80-frame series.
m1: "20 of 20" for the silence is really 16 of 16, and the ask timing 8 of 8. m2: Safari's WebTransport sessions outlive their rounds (round 0 is still clean). m3: an unexplained WebSocket TLS failure in macos-26's log.
Appended: SAFARI-STEPPING-STALL-FIX (words only, on PR 726) and its review. SAFARI-PAINT-HOLD-FIX's brief gains a first step: tell the view worker from the downloader by a heartbeat posted from each.
Gate: not run in full (no WASM build here). Branch is docs and lab only. Line doc left to the fix row (it is not this row's branch).
For the owner: Safari's freeze is inside the viewer's own background workers, not the network or the server; that part stands. But the run cannot yet say which of the two workers is stuck. The one it blamed was in fact working again about half a second before the freeze ended, and the freeze always lasts about 16 seconds. The next row checks both workers before it changes any drawing code.
