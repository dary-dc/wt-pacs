state: started
started: 2026-12-02 02:06 UTC
heartbeat: 2026-12-02 02:13 UTC
by: THBMPNWc
outputs: claude/fit-switch e80b4248a (the decoder build); a draft PR into claude/eval-release
## Resume

Done (pushed, claude/fit-switch): e80b4248a, the product's OpenJPH build gains decodeLevel(level)
(restrict_input_resolution, clamped as a whole frame), built here with UPDATE=1 build.sh (dockerd started by hand:
`nohup dockerd &`); only openjph.wasm and the manifest changed.

The shape (theory; the simplest that meets the brief, the lab arm's layout):
* A level series `<exact>-level` beside the exact one: entry i < F is frame i's smallest exact prefix at level L
  (default 1), entry F + i its rest (lab/delivery/fit.mjs's layout, on claude/delivery). Page metadata: F frames,
  `resolutionPreview: { level }`; the pack's, 2F. Made by a script from the exact series' frames, each prefix checked
  against the decode of the whole at L, one byte short refused.
* `?delivery=view|exact|level` on the page (view the default). exact: the pair's exact series as the series. level: the
  level series; the page's level is the largest r with 2^r <= the frame's shrink onto the canvas; r = 0, or r below the
  series' L: the exact series, said on the status line.
* Downloader: a rest joined to its prefix before its decode (prefixes kept for the session); decoder: entries < F at
  L (htj2k.js), digests by entry (none for a level picture); controller and store keyed by entry, a frame's whole
  shown over its level picture, the want prefixes first then rests; the mark says resolution preview.

Next: the client code and its tests (each mutated), dev-server.py's third series, the series maker, the gate; then
timing (CLEAN, LTE; three DBT volumes) and PSNR/SSIM of the level against the frame scaled, or hand them on.
