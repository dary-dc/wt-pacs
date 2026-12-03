state: done
started: 2026-12-03 15:06 UTC
heartbeat: 2026-12-03 15:15 UTC
by: ccdmnJLQ
outputs: findings below (blind review of claude/memory-churn 0299a59c7 against claude/eval-release c5b811b9b); two blockers;
MEMORY-CHURN-CLOUD-FIX and -FIX-REVIEW appended; nothing merged, nothing pushed to claude/memory-churn
## Resume
Done. Next: MEMORY-CHURN-CLOUD-FIX (B1, B2, m1 to m6), then its review. Re-run any check here with the commands under Checks.
## Result
**Two blockers, both cheap; the cause and the fix's memory effect hold.** Every §7.1 cell and §7.2 median re-derived from
lab/viewer/rows/memory-churn*.jsonl matches (*derived* from the row's *measured* rows). No holder of a frame's buffer after
its transfer was found.

**B1. The first picture is not measured, and the rows do not say so.** `firstMs` is null in all 36 rows of
memory-churn-timing.jsonl and memory-churn-fix.jsonl: lab/viewer/memory-churn.mjs reads "first picture N ms" from the status
line at the fill, which the view worker's page does not show then (client/viewer/viewer.js prints it only once
`shown.firstShownMs` is set), so NaN goes into the row as null. The queue's standing rule times a product change "on the cells
its change could move"; the first frame's buffer is what the change touches first and the first picture is README's first goal.
§7.2's "No slowdown resolved" covers the fill and the cine's decode rate only. Fix: the first picture read where it is known (the
view's `firstShownMs`, or the status line once it shows it), the 8 interleaved rounds re-run, both series.

**B2. The branch's docs and one message still say the frame is a SharedArrayBuffer.** docs/ARCHITECTURE.md line 89 (the flow:
"frame {SharedArrayBuffer, exact}"), line 112 (§What crosses each hop: "written once into a SharedArrayBuffer") and line 970
(§The decoders: "Pixels written once, into a SharedArrayBuffer. That needs cross-origin isolation..."); client/transport/
consumer.js line 240's refusal ("the downloader writes pixels into a SharedArrayBuffer: serve the page cross-origin isolated").
Merged, these state the opposite of the code. Cross-origin isolation is still needed (client/view/clock.js's `wait` clock
blocks on a SharedArrayBuffer with Atomics.wait), so the requirement stays and its reason changes.

**Minor.**
* m1. §7.1 "16.8 MiB a decode (cine 10 s, all three rounds)": (peak − filled) / decodes on the cine-10 s loads gives 17.0–19.6
  MiB; 16.5–16.8 holds on the 30 s and 90 s loads up to their first collection. Correct the clause or name the method.
* m2. "a collection fired on its own ... at 2.4 to 9.1 GB": in every 90 s shared load the first drop comes 32–36 s after the load
  began (cine 30 s round 2 too), from 4.4–5.5 GB at G 1 and 5.3 GB at G 8; 9.1 GB (round 1) was never collected during the cine,
  only after the pause; collected peaks span 2.4–8.7 GB. The common ~33 s points to a timer rather than a size (*theory*, not
  established); for a phone that is about 33 s × 8–10 decodes/s × 17 MB = 4.5–5.6 GB before the first collection (*derived*).
* m3. The timing order is not balanced within a series: the parent's arm ran first in 6 of 8 rounds on each (dbts_b1: rounds 0,
  1, 2, 4, 5, 6; dbts_a1: 0, 2, 3, 4, 6, 7). dbts_b1's gain holds in both transfer-first rounds (×0.79, ×0.80). dbts_a1's tie:
  ratios 0.96–1.13, mean 1.03, about 0.98–1.08 at 95 % (*derived*, t on 8): a fill slowdown up to ~8 % on a series the window
  holds whole is not excluded at n = 8; say so, and balance the order in B1's re-run.
* m4. On the branch `pixels: "transfer"` silently names the default: §6's command `t=dbts_b1-q8-g1:10:transfer` times nothing
  different. Refuse it as lab/viewer/levers.js refuses removed settings, or drop the arm; levers.js line 19's `set` is unused
  (already at c5b811b9b).
* m5. transferred-buffer-per-frame.md's "The module's own default (`false`) is an equivalent mutant" reads of the old
  variable; the mutant (`shared = true`) is still equivalent under decoder.js (run here). Say it of `shared`.
* m6. The codec modules return the frame's buffer as `sab` (htj2k.js 71–80, av1-frame.js 66–85, decoder.js `hash(sab)`,
  `r.sab`): by default no longer a SharedArrayBuffer. CLAUDE.md §Names: rename (`buffer`).

**Checks that passed.**
* No other holder or re-send: decoder.js hashes before the post (the second-route decode too) and keeps nothing; the view worker
  paints with the paint module in its own thread (view-worker.js imports paint-worker.js; painter.js's postMessage is only
  check.html's); controller.js's ledger copies (`.slice()`); the exact series takes the same path; the cache keeps coded bytes
  only (client/transport/cache.js has no pixels); downloader.js's undecoded frame was already transferred.
* Tests and mutants: decoder.test.mjs passes; 7 mutants of frame-buffer.js and decoder.js, 6 killed (always shared, always
  transferred, no transfer list, the old setting's name, the setting not reset at a start, the post without its list), 1
  equivalent (the module default). consumer, controller, levers, av1 tests pass.
* The wasm client's viewer check, which the row could not run: wasm-pack 0.15.1 built client/transport/wasm/pkg here;
  client/viewer/check.mjs on the gate's grey-16 series (3 frames, HTJ2K): wasm and ts, each --cine, --fill 0 and --cine with
  pixels "shared": all six "every frame complete, exact and drawn". Limit: 3 HTJ2K frames, no AV1 view, no window slide.
* §7.2's medians: fill 2 019 → 1 640.5 ms (×0.84, 0.79–0.91, 8 of 8) on dbts_b1; 1 547.5 → 1 580.5 ms (×1.03, 3 of 8 faster)
  on dbts_a1; cine decode rate ×1.015 (1.00–1.05). As written.

**Checks.** `git worktree add D origin/claude/memory-churn`; in D: `node client/decode/decoder.test.mjs`; the rows re-derived
with a short Python reader over lab/viewer/rows/memory-churn*.jsonl (phase "filled", "cine", "after", "gc"); `cargo install
wasm-pack --locked; rustup target add wasm32-unknown-unknown; bash client/transport/wasm/build.sh; bash
client/decode/wasm/fetch_openjph.sh; bash client/decode/wasm/fetch_xxh3.sh`, then client/viewer/run_check.sh's lines with
`--client wasm`. Fixtures and limits: the review re-ran no memory or timing cell; its own runs are the unit tests and the
3-frame grey-16 check, headless Chromium (SwiftShader), one 4-core container; no phone, Firefox or WebKit.

**In plain words.** The earlier row found why playing a large DBT volume as a cine makes the browser's memory climb to many
gigabytes: each slice decoded again goes into a "shared" memory block that Chrome's cleanup does not count, so old slices pile
up until a cleanup happens anyway, which here came about half a minute into the load. Its fix hands each slice over as an
ordinary block instead, and memory stays under 1 GB. I checked that nothing else in the viewer still holds or re-sends a slice
after it is handed over (nothing does), that the tests catch a broken version of the change (they do), that the numbers in the
write-up match the raw measurements (they do), and that the second transport client works with the change (it does, on a small
test series). Two things must be fixed before the change can be proposed for the release: the time to the first picture was
meant to be recorded but every measurement saved it as empty, so we do not know the change leaves it unharmed; and the
architecture document still describes the old shared blocks. Owner decisions: none; the merge stays the owner's word after the
fix and its review.
