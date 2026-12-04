Cell M5 at a volume's frame size, built for the next phone round (row PHONE-BUILD-M5, `docs/queue-2026-11-30.md`;
`docs/reviews-2026-11-27.md` §5 item 4; `phone-decode-route` §2 item 7). Lab only: `lab/devices/`, its README,
`docs/phone-rows/next-round.md`, `docs/lines/client.md`. **Merge after PR 450** (Amendment 8); retarget to `main` if
the release is there by then.

## What it was missing

`round-2.md` §5 (on `claude/phone-run-2`), quoted: "`hw-units.json` holds 16² and 256² units only;
`make_hw_units.py` at 2048² stops in `ingest.decode` (`av1 decode failed (-2)`, *measured* here) | a unit at the
frame's size from a real `dbts_b1` frame, or the decode's size limit raised". The cause: `ingest.decode` hands dav1d
a buffer of `1 << 20` samples; 2048² is 4 Mi samples, and -2 is `decode.cpp`'s "`out` holds fewer than its samples".

## What it builds

* `make_hw_units.py BUILD SET_DIR OUT` writes `OUT/SET-forms.sbnd`: the set's middle frame (`dbts_b1` frame 25 of
  50, 2560 × 3328) as the probe's forms `g10f` (10-bit 4:2:0, mid-grey chroma, full range), `g8f` (its top 8 bits,
  the same form) and `g10` (10-bit 4:0:0, the product's grey), each one lossless unit coded as the probe's others
  and refused unless native dav1d gives the frame back; the buffer is now the frame's samples. The luma at 10 and 8
  bits follows as the bundle's last two frames. `make_hw_units.py BUILD` still writes `hw-units.json`.
* `hwdecode.js` reads such a bundle (`hardwareDecode(say, bundle)`); the worker takes the bundle's luma as the
  source the copies and paints are judged against. The runner's button *M5 hardware forms* (run `hw-forms`) runs
  the probe on `dbts_b1-forms` alone and posts one row with the device line.
* WebGL2's read-back now reads 64 rows at a time: one read of a volume-size frame as RGBA floats is 136 MB.
* `hwdecode.test.mjs` runs its claims on the bundle with `FORMS_DIR=OUT`; `dry_run.mjs --run hw-forms` accepts the run.

Not built: M5's HEVC, VP9 and H.264 units and `dbts_c1`'s (the ingest builds no encoder for them).

## Checked here (cloud container, 4 cores; headless Chrome for Testing 158.0.8127.36; SwiftShader; software paths only)

* The bundle: 31 MB (units 2.12, 1.30 and 2.12 MB), built in 140 s (**measured**). `make_hw_units.py BUILD`
  regenerates `hw-units.json`'s 9 units with the same bytes and digests; the committed file also carries a `codec`
  field the generator has not written since before this PR (pre-existing, unused by the page).
* `hwdecode.test.mjs` on `hw-units.json`: every claim PASS, `paint` SKIP (205 s). With `FORMS_DIR`: every claim
  PASS, `paint` SKIP (409 s): `prefer-software` and `no-preference` decode each form (`I420P10`, `I420`,
  `I420P10`), the frame's own copy exact in every judged plane; `prefer-hardware` unsupported (no device).
* Mutants: the source ignoring the bundle's luma turns two claims (the source check, the exact luma). The strip
  read-back: 64-row strips equal one whole read in 24 of 24 cells (18 synthetic, 6 volume); a strip written at row
  0 differs from the whole read in 10 of 18 cells, **but no standing claim kills it** (only that comparison).
* What this host read, deciding nothing about a phone: WebGL2 at most 191 levels from the 10-bit units (SwiftShader
  reads back 8 bits), WebGPU's `importExternalTexture` refused as for the 256² units; a software decode 241–265 ms
  a frame here (4 key decodes, not a timed cell).
* `scripts/gate.sh` (full, `PYTHON=.venv/bin/python`): every step green up to the decoders' rebuild, which this
  container cannot run: Docker Hub answered the pinned `debian:bookworm-slim` with `429 Too Many Requests`. The three
  absence checks after it, run alone: OK. This PR touches no decoder. The rebuild is the reviewer's to run.

## Fixtures and limits

One frame of one DBT volume (`dbts_b1`, EA1141, CC BY 4.0, 10 of 16 bits): its middle slice, whose content is a
breast's, not a test pattern; another slice or `dbts_c1` (976 × 2513, 12-bit) is untested. Lossless units only, as
the probe's others: the view's own lossy stream at this size is not a unit here. No phone has run it; a phone's
hardware decoder is the cell's point and is unmeasured.

## For the owner

The phone round asks one question here: can the phone's hardware AV1 decoder take a frame the size of a real DBT
slice, in the 4:2:0 form hardware wants, and how many bits reach the painter? Until now the probe could only ask
that at 256 × 256, because the build stopped at 2048 × 2048: a buffer sized for a million samples, not because the
encoder failed. This PR builds those units from a real `dbts_b1` slice (2560 × 3328) and adds one button to the
phone kit that runs the same probe on them. Nothing in the product changes. The container can only show the
software path works and the checks catch a wrong answer; the hardware answer needs the phone.

## Review (PHONE-BUILD-M5-REVIEW, 2026-12-04, at 52853819c)

No blocker. Rebuilt from scratch in a cloud container (4 cores, Chrome for Testing 158.0.8127.88, SwiftShader): the
bundle is 31 097 114 B in 118 s with this body's unit sizes; `hwdecode.test.mjs` all PASS with and without `FORMS_DIR`
(204 s, 375 s); the luma mutant is killed by two claims; the strip mutant (every strip read from row 0) survives every
claim, reading 1 level; the decoders' rebuild, through Docker Hub's public mirror at the pinned digest, gives the
committed bytes. Should-fix S1: a standing claim on the strip read-back (strips equal one whole read on the 256 × 256
units). Nits: the build time is host-bound; `deploy.sh` does not build the bundle. Full findings and logs:
`docs/queue/PHONE-BUILD-M5-REVIEW.md` on `claude/work-ledger`. For the next release; not merged.
