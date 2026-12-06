state: done
started: 2026-12-06 16:52 UTC
heartbeat: 2026-12-06 17:04 UTC
by: qjdCA9uU
outputs: findings here; DBT-HW-VIEW-FIX and -FIX-REVIEW appended to docs/queue-2026-11-30.md (B1); docs/lines/codecs.md on claude/hardware-table 5c805cabf; nothing merged
## Resume
Done 2026-12-06 17:04 UTC. Nothing to resume. DBT-HW-VIEW-FIX is next (a session that wrote neither DBT-HW-VIEW nor this review).
## Findings
Read: claude/hardware-table 879b5d0ee against 09a0deed1 (hardware.md §20, On one screen's line, Contents; lab/av1/bytes/view-420/;
docs/lines/codecs.md). Sources re-fetched: AV1 spec annex.a.levels.md at 5e04f3f75e73 (sha256 80a54c0423ac) and Android
MediaCodecInfo.java at 1cdfff555f4a (sha256 8cf43cec28a0), the same files; every quote and line range in §20.1, §20.2, §20.6 matches
verbatim. Arithmetic checked: 8 519 680 samples, 33 280 blocks, Tensor's 32 400, 7 776 000 blocks/s -> 233.6 fps -> 4.28 ms, level
5.0 MaxDecodeRate -> 32.1 fps -> 31.1 ms, RGBA 34.1 MB against 17.0 MB, 19 480-49 002 of 65 536 = 29.7-74.8 %.
**Re-run (measured)**: aomenc 3.15.1 and dav1d 1.5.4 built by ingest/tools.sh, dbts_b1 fetched against its pinned SHA-256,
`view420.py ingest/.build lab/av1/data/dbts_b1 OUT 8 8 1` and `--mutate ... 8 8` in a 4-core cloud container: rows.jsonl and
summary.json **byte-identical** to the committed ones, the mutant's counts the same (50 of 50 flagged). Per-frame ranges re-derived
from the rows: ratio 0.9905-1.0023 (G 1), 0.9965-1.0022 (G 8); PSNR -0.040 to +0.018 dB; SSIM under 0.00005: as written.
Comment budget and check_links green; the full gate not run (docs and a lab script).

**B1 (blocker for §20.3's gain and §20.5's prediction, not for the bytes cell) - latency set against throughput.** "122-178 ms a
frame ... on each of 3 decoders" is one software decoder's time a frame (view-feel.md §5: the queue "grows by 1/T - 3/D", so three
decoders give 3/D frames a second, about 17-25, *derived*). The hardware side, 7680 x 4320 at 60 or level 5.0's MaxDecodeRate, is a
rate for the codec, shared by its instances. "x4 to x40 faster" divides one by the other; on one quantity (frames a second, the
phone's 3 software decoders against the declared rate) it reads about x1.3 to x14 (*derived* here, to be checked by the fix), and
at level 5.0's floor (32 fps) barely above software. §20.5 then predicts "a frame in 4-31 ms" for a cell that records decode() to
output, a latency the declarations say nothing about, and is "refuted if hardware is not faster": a pipelined decoder can fail that
and still win on rate. `CLAUDE.md` §Measurement: "Quote latency or throughput, not both". Fix: one quantity in every ratio; the cell
records both, with its prediction and refutation on each named.
**M1 - the README's build command fails as written**: `BUILD=ingest/.build ingest/tools.sh` stops at dav1d's `meson setup`
(a relative --prefix; rc 1 here); `BUILD=$PWD/ingest/.build` built. Say so, or drop BUILD (the script's default is absolute).
**N1 - names**: §20.1 and §20.4 call the form "GREY420", a queue row's name (§14 has "row GREY420"); `CLAUDE.md` §Names wants
the form's own words (4:2:0 with neutral chroma). The constant in view420.py mirrors ingest.py's and may stay.
**N2**: the one-paragraph's "PSNR within 0.004 dB" is the medians'; per frame it moves up to 0.04 dB (§20.4 says so). Say "median".
No other finding: the form, the level, the 8-bit read-back and its loss of the check, and the bytes tie stand as written.
## Result
DBT-HW-VIEW-REVIEW: §20's sources verbatim, its arithmetic right, the bytes cell reproduced byte for byte (rows, summary, mutant).
One blocker: the decode-time gain (x4-x40) compares one software decoder's time a frame with the hardware chip's whole rate; on one
quantity it is about x1.3-x14 (derived), and the phone cell's prediction must name latency and throughput apart. Fix loop appended.
Fixtures and limits: dbts_b1 only (one volume, one dataset), Q 8, G 1 and G 8, one encoder preset, one 4-core cloud container; no
phone, no hardware decoder; the phone numbers quoted are one Galaxy S23 at 256 x 256 and one Android phone's software decodes.

For the owner, in plain words: the page's facts hold. The size, the standards' words and the byte cost were all checked again, and
re-coding the preview in the layout a phone chip takes was redone from scratch here and gave exactly the same numbers: it costs
nothing in size or quality. The one thing wrong is how much faster the chip might be. The page compared how long one of our three
software decoders takes for one frame with how many frames the chip promises per second overall; put on the same footing, the chip's
promise is roughly 1.3 to 14 times our phone's software, not 4 to 40, and at the weakest chip that still takes this size it is
barely faster. A short fix to the page is queued; no product decision changes, and the phone test stays what would settle it.
