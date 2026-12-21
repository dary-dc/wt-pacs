state: done
started: 2026-12-21 20:25 UTC
heartbeat: 2026-12-21 20:30 UTC
by: 3yVStK6t
outputs: findings in docs/queue/LOCAL-LINK-COST-REVIEW.md (claude/work-ledger aec68f16d); fix rows appended; PR 593 reviewed, not merged

## Plan

Decided by the brief: a blind review of `docs/native/evidence/local-link-cost.md` (+ `local_link_cost.py`) on PR 593
(`claude/local-link-cost` b49e5281b); findings here, nothing merged; blockers append FIX rows (the review fix loop).
1. Recompute §1 from the 2026-12-10 rows (goodput, fill, the frame and 34 MB on the wire).
2. Redo §3 from the formula with my own code: does the script compute the stated formula and the §2 counts; recompute each band and each "binds above".
3. Re-fetch L1-L9; mark each verbatim / differs / unreachable.
4. Re-read every `C:` and `W:` line at Chromium 153.0.8010.0 and WebKit-7625.2.8.18.3; mark holds / differs.
5. Check each verdict and refuting check follows from 1-4 and is observable.
Blocker: a derivation, quote or line that is wrong and moves a verdict or a check. Checked by: each finding names its line, URL or tag.

## Findings

Read 2026-12-21 against PR 593 at `b49e5281b`, by a session that wrote none of it. Pages re-fetched with `curl` 2026-12-21
(Apple's as documentation JSON); source re-read as raw files at Chromium `153.0.8010.0` (googlesource) and WebKit
`WebKit-7625.2.8.18.3` (GitHub raw). The bands recomputed by hand and by the branch's script; §1 recomputed from
`docs/phone-rows/raw/2026-12-10/sitting-cellular/b-T-D/mobile.jsonl`.

**§1 (measured) holds.** Cell D's six `exact` opens: `goodputMbps` 32.5, 37.9, 39.3, 37.5, 39.4, 32.7; `fillMs` 6 986.6-8 342.0;
`wireBytes` 32 100 338. The frame at 32.5/39.4 Mbit/s: 64.5/53.2 ms; 34 MB: 8.37/6.90 s. The reading pace, 937 ms, is *NC* line 97.
**§3 holds as arithmetic.** The script computes the stated formula with §2's counts; every band and "binds above" reproduces
(e.g. Android WebSocket, slow frame: 6 x 262 144 B / 2 GB/s + 263 x 50 us + 4 x 50 us + 3 x 100 us = 14.44 ms).
**Quotes.** L1-L8 verbatim (Apple's with inline references rendered as names). L9 differs: n1.
**Source.** Every `C:` and `W:` line holds at its tag except as B1 and n2 qualify: `websocket.cc:69-70` (64 KiB on Android),
`:865` (the copy into the pipe), `websocket_channel_impl.cc:1144`, `dom_websocket.cc:632`, `input_stream.cc:42-43` (4096, a
`FeatureParam` default whose feature is off by default, so 4096 holds), the held tail (`InputStreamReader::ReadRawData` makes one
`Read` of the pipe's size, which loops to it or end of stream), `net_adapters.cc:17`, `message_payload.cc:49-52`,
`WebSocketTaskCocoa.mm:91,117`, `NetworkSessionCocoa.mm:1820`, `WKURLSchemeTask.mm:41-49,127`. The iOS message channel's
no-binary claim also holds in source: `Source/WebKit/Shared/JavaScriptEvaluationResult.cpp` has no `ArrayBuffer` or `NSData` case.

**B1 (blocker): Android's WebSocket does not read 1000 B through a frame at reading pace; check W1r would refute a correct
engine.** §2.1 and the Result say reads stay 1000 B "until the last 100 reads ran above 1.2 MB/s", so a frame at reading pace
(0.28 MB/s averaged) is "mostly 1000 B". The source times the window from each read's *start*, not over the pace: `OnRead(now)`
is called before `connection_->Read` (`net/websockets/websocket_basic_stream.cc:304-309`), and `OnReadComplete` compares the last
100 reads' bytes with the time since the oldest of them started (`:150-162`). Only the one read that waited out the gap (0.94 s)
slows the window; once 100 reads have passed it, the rate is the frame's burst rate (the network's 4-5 MB/s, or loopback's from
memory), above 1.2 MB/s, and reads go to 32 KiB. **Derived from source, with a simulation** (`docs/queue/LOCAL-LINK-COST-REVIEW/readsize.py`;
the relay writing 64 KiB blocks at 4.4 MB/s and at 1 GB/s gives the same): about **106 reads a frame, 101 of them 1000 B, 62% of
the bytes in 32 KiB reads**, not 263 reads. Effects: the Android WebSocket frame's slow end falls from 14.4 ms to about 6.6 ms
(157 fewer reads x 50 us; the verdict stands, more firmly); W1r's prediction ("mostly 1000 B reads at reading pace") and its
refutation ("32 KiB reads at reading pace") are wrong against the source and would fire on a correct engine. *Fix:* §2.1's grain
row, §3's row and the script (reads a frame from the window rule: about 100 at 1000 B after each gap, the rest at 32 KiB), the
"27%" in §3, the Result line, and W1r: predict about 100 reads of 1000 B after each gap, then 32 KiB; refuted by 1000 B reads
through a whole frame.

**m1. "Loopback WebSocket, both platforms: never the bottleneck below about 1.1 Gbit/s"** (§3 verdicts): 1.1 Gbit/s is the
Android scheme's figure; the table gives 1 470 (Android) and 1 900 (iOS). Say about 1.5 Gbit/s.
**m2. "a busy main thread adds up to a display frame per hop"** (§2.1, §2.2, §3, the owner's paragraph): a display frame does not
bound a busy thread; the wait is the longest task ahead of the hop (theory either way). M1t's busy-10-ms setup is fine; say "the
longest task in front of it, about a display frame when the UI keeps its budget".
**m3. "Its CPU share at 40 Mbit/s is under 2% of one small core (c·rate/m)"** counts copies only. With §3's own per-read and
per-pipe-write terms at their slow ends (5 MB/s: 153 reads of 32 KiB and 76 pipe writes a second at 50 us) it is about 2.7%.
Say "about 3%, copies and calls".
**m4. W1t's numbers disagree.** Prediction "34 MB in under 185 ms" (1.47 Gbit/s); refutation "slower than 1.1 Gbit/s" (247 ms).
A result between 185 and 247 ms is neither. Use one threshold.

**n1. L9 drops a name without marking it.** The page: "Adopt the WKScriptMessageHandlerWithReply protocol when your app needs
to receive ..."; L9: "Adopt the protocol when ...". Restore the name or mark the elision.
**n2. Line numbers and a path.** `input_stream.cc:121` is `:122` (the `while`), `:151` is `:152` (`GetByteArrayRegion`);
`android_stream_reader_url_loader.cc:431` is in `components/embedder_support/android/util/`: give the path.
**n3. The frame is a decoded size; the link carries coded bytes.** §1 takes 262 144 B as `usb_cine`'s largest *decoded* frame;
what crosses the link is the coded frame, no larger. Both sides of the comparison scale together, so the verdict holds; say so.
"262 per frame" in §2.1 is 263 (the ceiling of 262.144).

One blocker, B1. The verdict per link stands; B1 moves a check (W1r) and one band's slow end.

## Resume

2026-12-21 20:27 UTC: §1 recomputed from the rows (holds); §3 bands recomputed (script = formula); Chromium lines read at 153.0.8010.0: WebSocket read-size switch differs (a 100-read window from read start: a frame at reading pace switches to 32 KiB after ~100 reads, B1 candidate). Next: WebKit lines, quotes L1-L9, then findings here.
2026-12-21 20:25 UTC: claimed. Next: the brief.

## Result

Done 2026-12-21: a blind review of PR 593 (`claude/local-link-cost` b49e5281b), findings in this file's §Findings; not merged. One blocker.
Checked: §1 recomputed from the 2026-12-10 rows (holds); §3's bands reproduce from the formula; L1-L8 verbatim, L9 drops a name (n1); every Chromium 153.0.8010.0 and WebKit-7625.2.8.18.3 line holds but B1's and two off-by-one lines (n2).
B1 (blocker, derived from source): Android's WebSocket times its read-size window from each read's start, so after ~100 reads past a pause a frame is read in 32 KiB chunks (about 106 reads a frame, 62% of bytes in 32 KiB reads; `readsize.py`). The slow end of that link's frame band falls from 14.4 to ~6.6 ms; check W1r as written would refute a correct engine.
Minor: m1 (the WebSocket's "1.1 Gbit/s" is the scheme's figure), m2 (a busy thread is not bounded by a display frame), m3 (the CPU share omits call costs: ~2.7%, not under 2%), m4 (W1t's two thresholds disagree); n1-n3.
The study's verdict per link stands: no link binds on the 12-10 network. Fix rows LOCAL-LINK-COST-FIX and its review appended. The line doc is on the study's branch, left to the fix row.
Owner, in plain words: the study's numbers and sources check out and its answer stands — none of the three local links slows the viewer. One prediction is wrong: Android's local socket switches to big reads partway through each picture, so it is cheaper than the study says, and one of its proposed checks would have flagged a correct phone as wrong. A fix row corrects that. No decision asked.
