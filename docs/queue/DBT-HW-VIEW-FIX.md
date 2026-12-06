state: done
started: 2026-12-06 17:25 UTC
heartbeat: 2026-12-06 17:27 UTC
by: bVinA6Ae
outputs: claude/hardware-table 471fd62d2, e1c20db1e (docs/decode/hardware.md §20 corrected in place; lab/av1/bytes/view-420/README.md; docs/lines/codecs.md); docs only, nothing built, no PR, nothing merged
## Resume
Done 2026-12-06 17:27 UTC. Nothing to resume. DBT-HW-VIEW-FIX-REVIEW is next (a session that wrote neither DBT-HW-VIEW nor this fix):
`git diff 5c805cabf e1c20db1e` on claude/hardware-table.
## Result
**B1 closed** (§20.3, §20.5, the one-paragraph; each marked *Corrected 2026-12-06* in place). The gain is set on one quantity,
frames a second: three software decoders give 3/D = 16.9 (warm, D 178 ms) to 24.6 (cool, D 122 ms) frames a second (*derived* from
view-feel.md §5.1's measured D, §5.4's 3/D); the declared hardware rates are 234 (S23's 7680x4320 at 60: 7 776 000 / 33 280 =
233.65) and 32 (level 5.0's MaxDecodeRate: 273 715 200 / 8 519 680 = 32.13), the codec's whole rate, shared by its instances
(*theory*). Gain x1.3 (32.13 / 24.6) to x14 (233.65 / 16.9), *derived*: the review's figure checked and holds; at level 5.0's floor
x1.3-1.9. The old x4-x40 was one software decoder's 5.6-8.2 frames a second against the same rates. Latency (decode() to output,
one frame alone) is named apart: not known in hardware; a declared rate is not a latency (if it were the codec's most, 4.3 or 31 ms
would be a floor, *theory*); software's 122-178 ms was timed with three decoders busy, not alone. §20.5 now records decode() to
output at depth 1 and frames a second with a full queue for one and three instances, with a prediction and a refutation on each
(size, rate, latency, read-back). **M1**: the README drops BUILD (tools.sh's default is already absolute, `$ROOT/ingest/.build`);
not rebuilt here (the review built with the absolute path). **N1**: §20.1 and §20.4 name the form in its own words (the older
sections' "row GREY420" mentions left, as the review scoped). **N2**: "median PSNR within 0.004 dB" (summary.json: 0.0019 G 8,
0.0035 G 1). check_links and the comment budget green; the full gate not run (docs only).
Fixtures and limits: unchanged from DBT-HW-VIEW (dbts_b1 only, Q 8; one Android phone's software decodes, Chrome 158, 12 rounds;
hardware rates are declarations, nothing decoded in hardware at this size).

For the owner, in plain words: the page compared how long one of our three software decoders takes for one picture with how
many pictures the phone's chip promises per second overall, which is comparing a speed with a distance. Put both as pictures per
second, our three software decoders together manage about 17 to 25, and the chip promises 32 to 234, so it would be 1.3 to 14
times faster, and at the weakest chip that still takes this size only a little. How long a single picture would take on the chip
is simply not known from its promises; the phone test written in the page now measures both numbers separately and says in
advance what result would prove each prediction wrong. No product decision changes.
