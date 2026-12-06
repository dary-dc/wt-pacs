state: done
started: 2026-12-06 10:46 UTC
heartbeat: 2026-12-06 11:07 UTC
by: QZmiUQgU
outputs: findings in this file; probes and rows in docs/queue/ELEMENT-COLOUR-MATCH-REVIEW/ (claude/work-ledger); nothing merged; ELEMENT-COLOUR-MATCH-FIX and -FIX-REVIEW appended
## Resume

Done 2026-12-06 11:07 UTC. Next: ELEMENT-COLOUR-MATCH-FIX (blocker B1), then its review. To rerun this review's probes from a fresh checkout of
`claude/us-element` at `95d3f2973`, with D a scratch folder and the status folder's scripts copied into it:
`OUT=$D/av1 lab/av1/fetch_data.sh uscine_crc1 usrgb_crc usrgb_apollo`; `lab/av1/.venv/bin/python lab/element/colour.py $D/av1 $D/colour uscine_crc1 usrgb_crc usrgb_apollo`;
`NODE_PATH=/opt/node-tools/node_modules node lab/element/colour.mjs $D/colour $D/run 2 chromium`; `colour_score.py $D/colour $D/run`;
from $D: `python3 colr_forms.py colour/uscine_crc1 colr/uscine_crc1`; `SETS=uscine_crc1 node lab/element/colour.mjs $D/colr $D/runcolr 1 chromium`
(and `runcolrff ... firefox` with PLAYWRIGHT_BROWSERS_PATH, lab/element/README.md); `python median.py runcolr colr chromium`.
The scripts take paths relative to $D (the layout above).

## Findings

Read blind against `claude/us-element` `95d3f2973`: `docs/video-containers/evidence/element-colour-match.md`, `lab/element/colour*`.
Fixtures and limits: the three sound sets (`uscine_crc1` grey cine 21 frames, `usrgb_crc` and `usrgb_apollo` 8 colour stills each),
fetched and checked by `fetch_data.sh`; one 4-core cloud container, headless Chromium 158.0.8127.88 (SwiftShader) and Firefox 155.0,
software decode and compositing; no phone, no Safari, no `usb_cine_rgb`; nothing timed.

What was checked, and holds:

* **Protocol against what ran.** §1's text is unchanged from `a137105cf` to `95d3f2973` (the diff only adds the deviations); the forms,
  captures, orders and measures in `colour.py`, `colour.mjs`, `colour_score.py` are §1's. The three deviations are sound: (1) pixel
  identification is stricter than §1; it drops frames 0-2 of five browser-form pairs, and including them in Chromium (whose
  `mediaTime` names them right) moves p99 ΔE00 4.36 to 4.32, mean 1.05 to 1.04, max unchanged (`rows/checks.txt`, *measured*): harmless.
  (2) `usb_cine_rgb` was optional in §1 ("if its archive can be fetched"); owed. (3) `crf 0`: the fresh Chromium capture of
  `g-full-lossless` equals the stored samples, 0 of 4 880 232 pixels off (*measured*).
* **§2 re-derived.** A fresh `colour.sh dry` (fetch, `colour.py`, Chromium's two rounds) and `colour_score.py`: **all 79 Chromium score
  rows equal the committed `scores.jsonl` row for row**, and every capture's metadata row equals the committed `chromium.jsonl`. Firefox
  was not rerun whole (its score rows were re-read from the committed file). The table's numbers match the rows but for M1.
* **CIEDE2000 against Sharma, Wu and Dalal's 34 published pairs** (`ciede2000testdata.txt` from the authors' page, sha256
  `44aebb39...a4b8`): largest error 4.95e-5 (the data's 4 decimals), symmetric to 0. The sRGB to Lab step gives white (100, 0, 0) and
  red (53.24, 80.09, 67.20), the standard values.
* **Mutants**, on Chromium's round-0 apollo rows (`rows/mutant-*.jsonl`): R and B swapped in `measures` moves every number
  (`c709-full-444` max 2 to 255, p99 ΔE00 0.26 to 46.2): killed. The colour mask inverted moves only the in-colour numbers (n 317 486 to
  5 212 114, p99 13.19 to 0.86) and leaves the whole-picture ones: killed, and shows the mask reaches only its own columns.
* **Grey +1** is the painter's LINEAR window at 127 / 256 (x + 0.5, rounded up), as §2 says; the plain words say so.

**B1 (blocker): the range finding's cause is stated wrong, and it moves the owner's decision.** §2 says "Chromium honoured it only
when the MP4 also carried a `colr` box", §4 (1) "full range needs the colour description (and the `colr` box) in Chromium", the plain
words "Chromium listens only when the file carries a full colour description". The run moved both causes together, as §2 admits. This
review separated them, editing only the MP4's `colr` box of `colour.py`'s grey forms, the AV1 bytes untouched (`colr_forms.py`,
Chromium 158 and Firefox 155, the same page, frame 5's median output per stored value 96 / 160 / 192 / 224 / 235 / 255, *measured*,
`rows/colr-medians.txt`):

| form | sequence header | `colr` | Chromium | Firefox |
| --- | --- | --- | --- | --- |
| `g-full` (control) | description, full | full | 96 160 193 224 235 255, right | 93 168 206 242 255 255, limited |
| `g-full-nocolr` | description, full | none | **right** | limited |
| `g-unsig-colr` | no description, full | full | **right** | limited |
| `g-400-colr` | 4:0:0, no description | full | **right** | refused, "sequence header was corrupted" |
| `g-full-colrtv` | description, full | limited | right (the header wins) | limited |
| `g-full-unsig`, `g-400` (controls) | no description | none | limited | limited / refused |

So in Chromium **either** the sequence header's colour description **or** a full-range `colr` box is enough; without both, it
ignores the sequence header's own `color_range` bit (which AV1 always carries, §1's quote). The product's 4:0:0 view form plays right
in Chromium by adding a 19-byte `colr` box at the mux, no re-encode. Firefox reads every full-range form as limited whatever is written.
The fix corrects §2, §4 (1), the plain words and the decision line in place, dated, and adds this third option (Chromium only).

**M1.** The table drops three measured rows that fall outside the ranges it gives: Chromium `c601-full-unsig` (crc p99 11.11, largest
49.98; apollo p99 **6.29**, mean signed G −2.13, the largest p99 of any Chromium apollo form) and Firefox `g-full-lossless` (max 19,
p99 4.26, largest 4.45). Add them or widen the rows that stand for them.

**M2.** §2 "with 4:4:4 the engine's own conversion is at most 2 codes" and §1's "`-444` the engine's conversion alone": the forms'
own 8-bit YCbCr rounding already accounts for nearly all of it. Stored RGB to 8-bit YCbCr (`colour.py`'s `ycbcr` and `half_up`) and
back exactly in float gives max 1, mean |Δ| 0.149 on crc and 0.011 on apollo (*derived*, `floor444.py`); the element measured 0.15 and
0.01, max 2. So the crc 4:4:4 "visible by the rule" (p99 1.55, dark pixels) is the cost of any 8-bit YCbCr coding of RGB, not the
engine's; say so in §2 and §3.

**M3.** Deviation (1) says "four grey forms"; it is five browser-form pairs (Chromium `g-full-unsig`, `g-400`; Firefox `g-full`,
`g-full-unsig`, `g-full-lossless`). Add the inclusion check above (the exclusion moves p99 by 0.04).

**M4. §3's rule and the ΔE00 ≈ 1 threshold.** Labelled as theory and unsourced, which is honest. It decides nothing that matters:
the range error (p99 4.4) and 4:2:0 colour (p99 in the colour 13-20, largest 47-56) are visible under any threshold from 0.5 to 4;
only the grey +1 (p99 0.40-0.79) and crc 4:4:4 (1.55) sit near it, and the page already calls those unresolved and near. Two limits
to state: a per-pixel percentile ignores spatial pooling over speckle, and the swap is a change in time at one place, not two patches
side by side, which is the condition ΔE00's thresholds come from (the reviewer's reading, not a quoted source). Either quote a source
for the threshold or name it a chosen rule.

m. The status file's "up to 22 codes" and the page's "up to 21" (the max over channels is 21 and 22 by form): one number.

## Result

Blind review of ELEMENT-COLOUR-MATCH at `95d3f2973`: **one blocker (B1), four minors**; ELEMENT-COLOUR-MATCH-FIX and -FIX-REVIEW
appended. The measurements hold: a fresh Chromium dry run reproduced all 79 score rows exactly; the scorer's CIEDE2000 matches
Sharma's 34 pairs to 5e-5; both scorer mutants are killed; the protocol was not changed after the run and its three deviations are
sound. B1: the page says Chromium needs both the colour description and the `colr` box for full range; separated here, either one is
enough, and the product's 4:0:0 form plays right in Chromium with a `colr` box alone (Firefox 155 never honours full range). Fixtures:
three sound sets, headless desktop engines in software on one container; no phone, Safari or breast clip.

In plain words, for the owner: the measurements were right and rerun exactly; one explanation was wrong, and it matters for the choice.
The page said Chrome shows our full 256 grey levels only when the file carries two labels together. Testing them one at a time, Chrome
needs only one of them, and one of them is a small tag in the file's wrapper that can be added without re-encoding the video. So the
product's grey video form, which Chrome today stretches to TV levels, can be shown right in Chrome by adding that tag; Firefox ignores
it either way, so coding at TV levels stays the only form both browsers show right. Also, the small 4:4:4 colour error came mostly from
our own 8-bit conversion, not the browser.
Decision for the owner (none forced, for the phone run's forms): limited range for both engines; or full range with a `colr` box (or
the description) for Chromium only, Firefox showing it stretched.
