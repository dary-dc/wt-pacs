state: done
started: 2026-12-03 13:35 UTC
heartbeat: 2026-12-03 14:42 UTC
by: QoY2cwfH
outputs: claude/memory-churn (navigation-memory.md §7 and §6, transferred-buffer-per-frame.md note, lab/viewer/memory-churn.mjs, rows memory-churn{,-timing,-fix}.jsonl, the fix a3a24708d, docs/lines/client.md; tip 0299a59c7); no PR (none asked), not merged; MEMORY-CHURN-CLOUD-REVIEW appended
## Resume
Done. `scripts/gate.sh --quick` on claude/memory-churn 0299a59c7: GATE OK in 643 s (skips: the ingest and numpy steps, the native
checks, Firefox and the cross-codec arm, nginx, and --quick's absence checks). Next: MEMORY-CHURN-CLOUD-REVIEW.
## Result
**Yes, and yes, on this host** (`navigation-memory.md` §7 on `claude/memory-churn`; *measured*, 3 rounds x 7 arms interleaved,
a fresh headless Chromium a load, release `c5b811b9b`). On `dbts_b1-q8-g1` (window 15 of 50 frames) a cine piles up every
frame decoded past the window: 16.8 MiB of renderer PSS a decode (a frame is 16.25), peaks 2.1-2.3 GB after 10 s, 4.7-5.5 GB
after 30 s, 5.0-9.1 GB after 90 s (G 8: 7.8-9.7); a collection fires on its own only late (2.4-9.1 GB, 1-3 times in 90 s).
With transferred frames (`pixels: "transfer"`) as many decodes (884-901) stay at 0.85-1.0 GB. A forced collection brings
every arm back to the fill's level (441-454 MiB): garbage, not held. Control `dbts_a1` (held whole): no decode, flat.
**The fix**, four lines, transferred frames by default (`pixels: "shared"` the lab's old arm), on the branch, not merged:
timed against the parent, 8 interleaved rounds: fill x0.84 (0.79-0.91, 8 of 8 faster) on dbts_b1, x1.03 on dbts_a1 (a tie,
0.96-1.13), cine decode rate x1.02 (a tie); on its own tree 0.87-0.97 GB against shared 4.3-4.9 GB at 30 s. Tests mutated
(3 mutants, each failing); the viewer check passes (ts client). Reusing dropped buffers: not built (tens of lines, a new invariant).
Host: decodes 7.8-9.9/s under the cine's 10/s, 77 % busy: claims are per decode, cine smoothness not claimed.
Fixtures and limits: dbts_b1 (50 x 2560x3328, 10-bit) and dbts_a1 (56 x 1142x1785), Q 8 views; one 4-core 15 GiB container,
software decode, PSS not RSS + swap; no phone, no Firefox or WebKit; a phone's collection point and its kill are not said here.
**In plain words.** When a series is bigger than the 256 MiB the viewer keeps decoded, playing it as a cine makes the viewer
decode the same slices again and again. Each decoded slice is put in a "shared" memory block, and Chrome's JavaScript engine
does not count shared blocks when it decides to clean up, so the old slices are kept until something else triggers a cleanup:
on the largest DBT volume that is about 17 MB more for every slice decoded, up to 9 GB within a minute and a half here, which on
a phone means swap and a killed tab. Using ordinary blocks handed over from the decoder to the view (a "transfer") makes the
engine count them, so it cleans up as it goes: under 1 GB for the same cine, and the volume opened no slower (here a bit faster).
That change is four lines and is on its own branch for review; whether it becomes the release's default is Experiment 3's rule,
which still wants the Firefox timing and the phone's memory cell. Owner decisions: none now; merging it waits for its review
and for the owner's word.
