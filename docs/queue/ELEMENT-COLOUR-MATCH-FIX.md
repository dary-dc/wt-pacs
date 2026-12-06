state: done
started: 2026-12-06 11:11 UTC
heartbeat: 2026-12-06 11:14 UTC
by: n3igGVV8
outputs: claude/us-element d9b39f25f (from 61162b402); no PR (the branch's rows are not merged)
## Resume
Done 2026-12-06 11:14 UTC. Next: ELEMENT-COLOUR-MATCH-FIX-REVIEW. Text only, no new run; the review's colr rows copied to lab/element/rows/element-colour-2026-12-06/colr/ (from work-ledger cd64f7845). The claim's first by: line held a wrong token; this session is ...n3igGVV8.
## Result
docs/video-containers/evidence/element-colour-match.md corrected in place, dated, the first text kept as *Was* (fixtures unchanged: uscine_crc1, usrgb_crc, usrgb_apollo; headless Chromium 158 and Firefox 155, software; no phone).
- B1: §2 gains the review's separated table (measured by the review): in Chromium either the sequence header's colour description or a full-range colr box is enough; with a description a limited colr is ignored; the 4:0:0 form plays right with a 19-byte colr box, no re-encode; Firefox 155 limited whatever is written, 4:0:0 refused. §4 (1), the plain words, docs/design/us-element.md's colour row and docs/lines/codecs.md's line corrected the same way.
- M1: rows added: Chromium c601-full-unsig crc (p99 11.1, largest 50.0) and apollo (p99 6.29, bias -2.13), Firefox g-full-lossless (max 19, p99 4.26); the c601 unsignalled forms are read with the BT.709 matrix too (the engines' colorSpace).
- M2: the 4:4:4 error is nearly all the forms' own 8-bit YCbCr rounding (derived: max 1, mean 0.149 / 0.011 against 0.15 / 0.01), said in §1's note, §2, §3, the plain words and the codecs line.
- M3: five browser-form pairs, and the inclusion check (p99 4.36 to 4.32). m: "up to 22 codes" everywhere.
- M4: §3 names the threshold a chosen rule and states its two limits.
Not fixed, outside the brief: lab/element/colour.sh line 8 defaults to $HOME paths (scripts/check_personal_paths.sh flags it).
For the owner, in plain words: the page now says what the review found. Chrome shows our full 256 grey levels if the file says so in either of two places, and one of them is a small tag in the file's wrapper that can be added without re-encoding, so today's grey video form can be shown right in Chrome. Firefox ignores both, so TV levels remain the only form both browsers show right. The small leftover colour error in 4:4:4 is our own 8-bit conversion, not the browser's.
Decision for the owner (none forced, for the phone run's forms): (a) limited range, both engines, 36 fewer grey levels; (b) full range with the description, Chromium only; (c) the 4:0:0 form kept with a colr box added at the mux, Chromium only (Firefox refuses 4:0:0).
