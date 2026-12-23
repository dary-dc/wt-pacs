state: done
started: 2026-12-23 07:47 UTC
heartbeat: 2026-12-23 08:28 UTC
by: DYK6jYLd
outputs: claude/safari-stepping-stall, 0405a5b9a, PR 726

## Resume

2026-12-23 08:28 UTC: 0405a5b9a: verdict, line doc, draft PR 726 pushed; fix row appended (128cfad2a on ledger). Next: scripts/gate.sh --quick --brief --log /tmp/wt-ledger/docs/queue/SAFARI-STEPPING-STALL/gate.log, commit log, ledger.py done
2026-12-23 08:26 UTC: 11977c9e0: counted rows + §5–§7 verdict (a) pushed. Next: append PAINT-HOLD fix row + review to docs/queue-measure-2026-12-22.md on claude/work-ledger, line doc client.md, gate, draft PR into claude/viewer-across-drops
2026-12-23 08:19 UTC: counted run 51283299912 at ab1b92d5b in its rounds; next as before
2026-12-23 08:09 UTC: ab1b92d5b: setup run 1 rows committed (view worker's probe silent ~16 s after the first step's paint, every Safari arm, both images; ws arm void). Counted run 51283299912 in progress. Next: download artifacts to lab/redial-after-drop/rows/held-counted/<image>/, summarise, write §5 + verdict, append fix row + review to the queue file, line doc, PR
2026-12-23 08:04 UTC: CI run 51280453176 in progress (rig 1f6658049, summary script held_summary.py pushed). Next: download artifacts safari-held-asks-macos-26/-15 into lab/redial-after-drop/rows/held-<image>/, python3 lab/redial-after-drop/held_summary.py <dir>, write §5
2026-12-23 07:53 UTC: 1f6658049: rig pushed; CI run 51280453176 (safari-held-asks, macos-26 + macos-15) in progress. Next: gh api run's artifacts → lab/redial-after-drop/rows/held-<image>/, summarise, write §5 of docs/client/evidence/where-safari-holds-the-asks.md
2026-12-23 07:51 UTC: 0efc53bbc: pre-registration docs/client/evidence/where-safari-holds-the-asks.md pushed. Next: lab/redial-after-drop/held_asks.py + run.sh --websocket/third page + .github/workflows/safari-held-asks.yml, push, read the CI run's artifact
2026-12-23 07:47 UTC: claimed. Next: the brief.

## Result

Done: verdict (a), measured. Safari's viewer stops because its own view worker is held, not the transport or the server. Counted run 51283299912 at `ab1b92d5b` (pre-registered at `0efc53bbc`; setup run 51280453176 not counted). It ran on `macos-26` (macOS 26.7.3) and `macos-15` (15.8.3), Safari 27.2 and Chrome 159, 12 rounds a runner, no void.
Every Safari round (20 of 20) went the same way. The view worker's telemetry probe got no answer for 16.04–16.11 s, starting at the page's second paint. Safari gave up the WebGL2 context at 15.04–15.65 s. The held asks were written within 0.1 s of the worker's first answer after the hold. Asking every 500 ms or every 2 s, a single step with nothing asked, and the WebSocket client all gave the same 16 s hold. In Chrome the probe's longest gap was 1.15 s, its 1 s poll, and every step painted.
Derived from the same rows: the painter never paints again after a lost context. It has no `webglcontextrestored` handler.
Scope: two virtual-machine runners with virtual GPUs, loopback, the 80-frame grey series, behaviour only. A real Apple GPU was not tried.
Outputs: docs/client/evidence/where-safari-holds-the-asks.md, lab/redial-after-drop/held_asks.py and the rows, .github/workflows/safari-held-asks.yml, a design.md §Open entry, redial-after-a-drop.md's theory line corrected in place, docs/lines/client.md. Draft PR 726 into claude/viewer-across-drops.
Gate: stopped at its prerequisites. This container has no WASM client build, and building one downloads tools. The branch changes no server or client code. The comment budget, line-doc sizes and Python compile pass.
Appended: SAFARI-PAINT-HOLD-FIX (find the call that holds the thread, fix it, repaint after a restored context) and its review.
For the owner: in Safari the viewer showed the first step, then froze for about 16 seconds, and after that its picture never came back. The wait is inside the viewer's own background thread, which both asks for frames and draws them. Right after it draws a page's second picture, it stops answering until Safari gives up its graphics context. The frames asked for meanwhile wait behind it. Chrome never does this.
Owner decision: on a real Mac or iPhone, open the demo with ?preset=on-demand and press the right arrow a few times. If every press shows a new frame, real hardware is not affected.
