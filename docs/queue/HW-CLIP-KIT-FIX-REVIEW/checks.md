# HW-CLIP-KIT-FIX-REVIEW: what was run, 2026-12-06

Fixtures and limits: headless Chromium 158 in a cloud container (4 cores), software decode only (`no-preference` stands in for
the hardware arm), `uscine_crc1`-3 (552 x 421, 21/25/28 frames, 8-bit grey). No phone, no hardware decoder, no Firefox.
Code: `claude/us-element` at `88fc66931`, a fresh worktree with no build (`ingest/.build` built by `hwclip.sh` itself).

| check | command | result |
| --- | --- | --- |
| dry run, fresh worktree, three clips | `BUILD=ingest/.build DATA=target/data lab/devices/hwclip.sh dry uscine_crc1 uscine_crc2 uscine_crc3` | green, 7 min 36 s with the build (`dry-crc1-3.txt`) |
| rgba control with the fix | `hwclip.py forms` then `hwclip.py run dry OUT FORMS target/data <3 clips> --rounds 1 --query "readback=rgba&hardware=no-preference"`; `read --expect rgba` | PASS: 148/148 L frames exact on each arm, read as RGBA, colour bt709 full range (`rgba-crc1-3-fix.*`) |
| rgba control, `GREY420 = []` | the same, forms rewritten | FAIL: 0/148 exact on each arm, all 148 counted off by the range expansion, colour description null (`rgba-crc1-3-reverted.*`) |
| sequence header cost | bytes of every form, fix minus reverted | L +63/+75/+84 over 21/25/28 frames, V +9/+12/+12 (3 bytes a header: **measured**, matches the fix's derived +3) |
| `lossy_test.py` | `python3 ingest/coded-frames/lossy_test.py $PWD/ingest/.build` | every claim holds; with `GREY420 = []` both BT.709 claims FAIL (lossy, lossless) |
| `hwclip_test.py` | `python3 lab/devices/hwclip_test.py` | every claim holds |
| reading mutants (hwclip.py vs hwclip_test.py) | lost ignored; software arm's lost ignored; unread not counted; expansion folded; expansion on any frame; keys never compared; OMX.google not software; 1 % edge at 2 %; 1 % edge strict; non-hardware rounds counted | 10 of 10 killed |
| page mutants (dry, crc1, 1 round) | worker ignores `rgba` | rgba claim FAIL: killed |
| | a software run returns 3 of 21 frames (a stopped run) | "every frame judged" and "no frame missing" FAIL: caught |
| | the same, `judgeRound`'s fill of missing frames removed | "no frame missing" PASS: the fill is what counts a stopped run's frames, and no standing check exercises it (N1) |
| `scripts/gate.sh --quick --no-browser` | | not run: `wasm-pack` missing in this container (its prerequisite step exits 2); the fix ran `--quick` green |

What reads the colour description, checked at `88fc66931`: `client/decode/av1-payload.js` parses cp/tc/mc and puts them in the
codec string (the 4:2:0 grey form's string now ends `.01.01.01.1`); `av1-webcodecs.js` checks the matrix only for 4:4:4;
`av1-dav1d.js` the matrix only outside grey; no Rust, server or ingest-check code reads it; `lab/av1/exact/engine-readback`
makes its own streams. The product's default form (4:0:0) is untouched.
