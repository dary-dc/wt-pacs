# COLOUR-PIXELS: how many of the archive's colour-labelled ultrasound clips are grey in truth

Pre-registered 2026-12-05 23:15 UTC by the session `s6HKqSrC`, before any pixel was read. The sample
(`rows/sample-2026-12-05.jsonl`) was drawn from headers alone and pushed in the same commit as this page.

## Question

`COLOUR-VIEW-OPTIONS.md` item 7 (i): of the ultrasound clips IDC labels colour (979 of 1 000 multi-frame instances by
their headers), how many are grey in truth? The share of frames whose colour is within the lossy coding's spread; the
share of coloured pixels on the rest; what that means for a clip that is grey stored as colour.

## Fixtures (labels, read 2026-12-05 from `idc-index-data` 25.0.5, IDC v25; `rows/headers-2026-12-05.jsonl`)

Every US instance of the three collections that hold colour-labelled clips: 2 406 headers, read by range up to
`PixelData` (`headers.py`). Multi-frame and not `MONOCHROME2`: **979**, as `FIXTURES.md` counted. All are stored
uncompressed (Explicit or Implicit VR Little Endian), 8-bit, three samples, `PlanarConfiguration` 0, and flagged
`LossyImageCompression` `01`: decoded from a lossy coding before export, so their pixels carry its error.

| stratum (collection / scanner) | stored form | clips | series |
| --- | --- | --: | --: |
| `b_mode_and_ceus_liver` / GE LOGIQ E9 | RGB, implicit LE | 26 | 7 |
| | RGB, explicit LE | 373 | 41 |
| | `YBR_FULL`, explicit LE | 518 | 72 |
| `cmb_crc` / Philips EPIQ 7C (echo) | RGB | 56 | 2 (one patient) |
| `cptac_ucec` / Siemens S2000 | `YBR_FULL` | 6 | 1 |

## Sample (`sample.py`, seed 20261205)

182 clips: 160 of the GE stratum, split across its three stored forms in proportion (5, 65, 90), drawn at random with
one series at most twice; 16 of the 56 Philips clips; all 6 Siemens clips. Of each clip, 16 frames evenly spaced from
the first to the last (every frame if 16 or fewer), read by byte range from `idc-open-data` (`pixels.py`).

## Measure

Each pixel's chroma, on 8 bits, from the definition DICOM gives for `YBR_FULL` (PS3.3 C.7.6.3.1.2, quoted verbatim):
"Y = + .2990R + .5870G + .1140B CB= - .1687R - .3313G + .5000B + 128 CR= + .5000R - .4187G - .0813B + 128".
`YBR_FULL` pixels are read as stored; RGB pixels go through those equations in floating point. A pixel's chroma
distance is `max(|Cb − 128|, |Cr − 128|)`; R = G = B gives exactly 0.

* **The tolerance, fixed now: a pixel is coloured when its chroma distance exceeds 2.** Why: a grey picture through a
  lossy YCbCr coding keeps neutral chroma (its chroma coefficients are all zero) and returns within rounding of 128;
  our one grey clip in a colour container, `usb_cine`, measured "every chroma sample within ±1 of 128 on 40 frames"
  (`COLOUR-VIEW-OPTIONS.md` item 3). 2 leaves one level of margin. Reported beside it, as sensitivity, never as the
  verdict: 0, 1, 4, 8 and 16.
* **A frame** is *grey* when no pixel is coloured; *marks* when coloured pixels are at most 0.5 % of the frame
  (annotations, a logo, a colour bar); *colour* above that.
* **A clip** is *grey in truth* when every frame read is grey; *grey but for marks* when every frame is grey or marks;
  *colour* otherwise.
* On the frames that are not grey: the share of coloured pixels, whole frame and inside the union of the header's
  ultrasound regions (`SequenceOfUltrasoundRegions`, Region Location Min/Max), so colour on screen furniture is told
  from colour in the picture.
* **Shares** per stratum with a 95 % Wilson interval over clips; the 979 estimated by weighting each stored form by its
  size (*derived*). Clips of one series are not independent: the interval is over clips and so too narrow by an
  unknown design effect; the count of series is given beside it.

## A prediction from the labels, checked by the pixels

DICOM PS3.3 C.8.5.6.1.1, `ImageType` Value 4, verbatim: "Value 4 is constructed as a modality bit map to allow for a
description of multi-modality displays. ... 0001 2D Imaging 0002 M-Mode 0004 CW Doppler 0008 PW Doppler 0010 Color
Doppler 0020 Color M-Mode 0040 3D Rendering 0100 Color Power Mode 0200 Tissue Characterization 0400 Spatially-related
Frames". And C.8.5.5.1.2, Region Data Type: "0001H Tissue 0002H Color Flow".

**H1 (theory):** a clip whose Value 4 sets none of 0010, 0020, 0100 and whose regions include no 0002 is grey in truth
or grey but for marks; one that sets them is colour. Reported as a 2×2 table against the pixel class. If H1 holds, an
ingest could pick grey from the header; if not, the check must read pixels.

## What would change the plan

Nothing in the verdict is a product decision. A read that fails is retried, then the clip is reported as unread and not
replaced. A deviation from this page is recorded in the result with its reason.
