state: started
started: 2026-12-06 18:41 UTC
heartbeat: 2026-12-06 18:46 UTC
by: 68asiksD
outputs: claude/us-clip-cells f0c984a26 (B1 fixed in place: clip-delivery-by-rate.md §3 item 3, Scope, §5; docs/lines/codecs.md); this status folder (blind.mjs, blind.txt, lead.mjs, lead.md); nothing merged
## Resume
2026-12-06 18:46 UTC: findings written below; B1 fixed and pushed (f0c984a26). In flight: the arrivals phase broken once in a real browser load. The rig is building in /home/user/usclip (a worktree of claude/us-clip-cells): lab/av1/.venv, fetch_data uscine_crc1, ingest/tools.sh, scripts/demo-series.sh demo-series uscine_crc1, cargo build --release -p series-server. Then: NODE_PATH=$(npm root -g) taskset -c 0-2 node lab/clip-switch/cell.mjs demo-series OUT.jsonl --sets uscine_crc1 --ks 2 --rounds 1, once as is and once with check-view.js arrivals' "- controller.issuedAt" removed; node lab/clip-switch/summary.mjs on each. If the rig cannot be built, N2 stands as simulated on the rows and is said so.
## Result
Labels: *measured* (the author's rows), *derived* (read from them here). Fixtures as the row's: `uscine_crc1`-`3` (21-28 frames, 552 x 421,
32/s, one scanner), `usb_cine` (check only); one 4-core cloud host, headless software decode, a clean 19 ms relayed link. Nothing re-timed.

1. Blind (`blind.mjs`, written before reading summary.mjs or §3): every median of §3 reproduced: rule 1 E waits 0-37 ms, rule 2
   427/658 E and 42/50 V, rule 3 33/61/83 against 156/188/211; E-V stall-free 34-60 ms above G*; 40 loads left out, all VOID.
2. **B1 (blocker, docs; fixed on the branch, f0c984a26)**: rule 3's reading was backwards. Counted from the first ask, E's stall-free
   start is the in-order model's within 1 % (sound clips) below G* once T0 is fitted from frames 5.. (`lead.md`); frame 0 is ready
   4.1-4.4 frame times after T0, not one, because about four frames are in flight; the shorter wait is that delay (model less it:
   29/56/78 against 33/61/83). Not "plays nearly stall-free at 0.8", not "a fifth conservative": zero wait after frame 0 from
   (N - lag)/(N - 1) x G* = 0.84-0.88 here, 0.96 at 64 frames, G* for long clips. Corrected in place, the old words quoted.
3. The amendment (frame 0 as first picture): needed, the view arm has no firstShownMs. It leaves rules 1 and 2 as they were (from
   firstShownMs E waits 8-15 ms above G*, 403/639 at 0.5; from the ask E-V 34-60 ms above, 532/776 below). For rule 3 it was not
   neutral: written after the dry run had shown frames in flight, it moved T0 by that delay, so rule 3 tested concurrency.
4. The VOID rerun once: fair. VOID is the relay's own timing, outcome-blind; all three voided cells rerun, once, disclosed; the voided
   loads read as the rerun did (crc1 0.5 E 406-447 voided, 420-433 rerun). Not in the protocol, and not interleaved in time with the
   first run. crc2 at 0.5 voided twice stays *not known* (its left-out loads would pass rule 2; not admissible).
5. The in-flight explanation needs no cell of its own: the rows' tail fit shows it. Its direction was the error (B1).
6. Mutants. summary.mjs `stallFree` without its i/r term: summary.test.mjs fails (killed); the amendment undone (`first = r.firstMs`):
   the test passes, `summarize` has no test (N1). The arrivals phase without `- controller.issuedAt`, simulated on the rows: every
   verdict unchanged, waits are offset-free and no check reads the absolute times (N2); also with frames shifted by one index.
7. N3: at 2 x G* E's stall-free start is about 50 ms above the model from T0 (the transport's ramp, left out by §1); harmless.

For the owner, in plain words: the numbers in the clip study are right; one conclusion was not. At 0.8 times the threshold rate the
exact clip looked as if it played almost at once after its first frame, which was read as "the rule is a fifth too cautious". Read
from the moment the page asks, the clip becomes playable exactly when the simple theory says: our downloader fetches about four
frames at once, they share the link, so the first frame simply arrives later and hides part of the wait. The rule and its
threshold stand; the study's text is corrected. Three short grey liver clips, one computer, a clean link: nothing past that.
