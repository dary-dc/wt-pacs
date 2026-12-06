state: done
started: 2026-12-06 02:09 UTC
heartbeat: 2026-12-06 02:52 UTC
by: VsJ2mUZP
outputs: claude/telemetry-one-step at 9e3e25166 (from 133924314; commits dca69f146, c0c5813a6, 63016ca24, 28723dab9, 9e3e25166); no PR (the row names none); not merged
## Resume
Done 2026-12-06 02:52 UTC. Nothing to resume; TELEMETRY-ONE-STEP-FIX-REVIEW is due (blind, its brief).
## Result

**B1 closed: the send at the fill goes once a visit, at whichever of the fill and the turning on comes last.** `client/viewer/viewer.js`: `visit.filled` now means the fill ended, `visit.fillSent` makes it once; `sendFilled()` is called from `progress` and from `sending()`, so a kept *Send* (applied after the host's offer) or a *Send* pressed after the fill sends then. The address's path is unchanged (it is on before the fill). Five lines.
**Check** (`lab/visit-report/check.mjs`, three new lines): a *Send* pressed after the fill sends at the press with the page visible, and once more at the hide; a kept *Send* sends one line while visible; turned off and on after the fill, nothing more. *Measured*: 48 of 48 on the fix (`lab/visit-report/rows/check-1206-fix.txt`); the parent's `viewer.js` fails the first two in 2 runs of 2. The page's mutants 6 of 6 killed (`mut-page-1206-fix.txt`): two new ones (no send when turned on after the fill; the send more than once), the old *no send at the fill* re-aimed; the once-only mutant first survived and is killed by the off-and-on line. One check repair: the largest-report POST now comes from its own loopback address, since the page's three sends spend most of 127.0.0.1's nginx burst of five.
**Minors**: m1 `lab/demo-metrics/fill.sh`'s *M* arm passes `--telemetry` (header words too); m2 `controller.js`: `kindOf` above the overlay's doc comment, which sits on `about` again; m3 `docs/lines/client.md` names `?telemetry=1`. The ADR §8 corrected in place (it read "as the fill ends, if on by then") with the re-check's paragraph; the line doc's entry extended.
**Gate** --quick green on c0c5813a6 (661 s) and on the tip 9e3e25166 (381 s); the comment budget holds. Container setup it needed: nginx 1.24, the WASM client built, the decoder vendor and the XXH3 reference fetched, Python numpy/pydicom/zstandard/xxhash.
*Fixtures*: one 4-core cloud container, headless Chromium, nginx 1.24, loopback, 24 grey 16-bit HTJ2K frames. No phone, no real link, no Firefox or WebKit; not timed (five lines on a path that runs once a visit).
**M2 untouched**: the address still sends over a kept *Don't send*; no owner word on the ledger. Recommended, as the review said: a kept *Don't send* wins.

**For the owner, in plain words.** The page sends one telemetry report when the series finishes loading, so the loading times survive even if the tab is killed while on screen. That send only happened if telemetry was already on at that moment, and for someone who had chosen *Send* on an earlier visit the page switches telemetry on only after asking the server, which on a short series comes after loading has finished, so the report was skipped. Now the page sends it at whichever of the two happens last, and only once a visit. The test that checks it fails on the old page and passes on the new one. Still your call: should a browser whose person once pressed *Don't send* ignore a `?telemetry=1` link? I recommend yes.
