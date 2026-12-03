state: done
started: 2026-12-03 04:07 UTC
heartbeat: 2026-12-03 04:11 UTC
by: TGj361Af
outputs: claude/window-v1 8b40b1326 (docs/client/evidence/ask-model.md §13; §12.14's cache sentence corrected in place; docs/lines/client.md), from claude/eval-release 759e4a11a; no PR (the row's output is the branch)

## Resume

Done. Nothing left. WINDOW-V1-DESIGN-REVIEW (blind, appended by the coordinator) reads §13 on claude/window-v1.

## Result

* **The proposal** (theory, ask-model.md §13): one drawing, seven rules with where each stands: (1) one ladder, exact >
  the reader's frame and a jump's > the decode part > the keep part, as stream ranks (a third tier: a wire change);
  (2) an ask never ends a run (WIRE.md's proposed one queue); (3) DBT views at G 1, clips in groups; (4) decoding
  follows the reader (reader's frame alone first; nothing queued past the decoders' reach); (5) keep part by bytes,
  G on wire bytes, T ~30 s; (6) a missing frame never shown under another's number; (7) rest: the exact frame on request.
* **Found in code** (read, not seen in a browser): while a frame is missing the canvas keeps the last one painted but
  the status line names the frame asked (`viewer.js` `status()`): rule 6 is not met today; step 1 fixes it.
* States x rules table; quantities (W, tail ceil(0.3 W) assumed, T, G, the commit bound Q + RTT, decode reach); nine
  steps smallest first, each shippable alone; ten earlier ideas: seven adopted, 3 and 9 refused with reasons, 10 open.
* **What no window can do** (derived): a first pass of dbts_b1's view at 9.4 slices/s needs ~24-35 Mbit/s; below it
  only fewer bytes or bytes fetched before the pass help. So READER's cells must include a slow decoder or a phone,
  or its rule judges the link alone (predicted: goals tie on the relay).
* Fixtures and limits: rows on dbts_b1-q8-g8, dbts_c1-q8-g8-cut (one 4-vCPU container, the relay), one phone on
  home Wi-Fi; bytes on 15 DBT volumes and 5 ultrasound series; reading paces from published studies. Nothing run.
* **Owner** (§13.7, each recommended): O1 last painted frame, labelled, current only; O2 DBT at G 1; O3 exact on
  request in this release; O4 the wire change (steps 7, 8) yes, later; O5 keep before first decode yes.

*For the owner:* the window decides what is downloaded and decoded while you scroll. Last night's four studies each
found one fault; this puts their fixes in one order: your request first on the wire and never stopping the download
(a wire change, yours to approve), decoding only what can be ready before you pass it, the tomosynthesis view one slice
a group, and a status line that names the slice actually shown. No window can make a slow link carry a first pass at
reading speed; the gains are on turns, bursts, jumps and phones. Nothing is built; each step is small and stands alone.
