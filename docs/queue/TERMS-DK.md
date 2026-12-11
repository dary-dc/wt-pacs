state: done
started: 2026-12-11 14:20 UTC
heartbeat: 2026-12-11 14:22 UTC
by: vXBmeTpw
outputs: claude/terms-dk a34933db7 (docs/design/terms-dk.md; docs/lines/client.md, one entry in In flight and one in Waits for the owner); no PR (the brief asks none); nothing merged; nothing renamed

## Result

* Fixture: claude/release-v0 at 54d92c0b6 (VIEW-DK-BUILD merged). Counts measured with git grep -I -o; limits: regex counts, not a
  reading of every line; the fill family's regex also catches Array(n).fill (not separated); bare `window` not counted (mostly the browser global).
* Eight concepts: C1 the client's preset, C2 the keep part, C3 the server's push (fill, run, stream_frames), C4 a measure (fillMs: the
  decode part held, controller.js:159,305-312), C5 the memory window, C6 DICOM's VOI window, C7 the downloader, C8 a frame's time on the
  wire (wireMs shown as "mean download", saved as downloadMs); plus words not ours (browser window, OS window, QUIC windows, disk read-ahead).
* Derived: client `fill` names both C3 (client/transport) and C4 (client/view); the preset id `window` collides with C5, C6 and the
  browser global; `read-ahead` with the server's disk read-ahead (Linux readahead).
* Proposed, nothing renamed: `window` -> `nearby`, `read-ahead` -> `kept-ahead` (stored choices aliased); keep-ahead -> keep part;
  fillMs -> heldMs and the visit report's window -> decodePart, downloadMs -> wireMs, one schema raise, readers taking both names
  (73 saved files, 43 lab readers hold fillMs; 14 358 occurrences under lab/); fill, memory window, downloader, VOI window kept.
* Order, smallest first: C2; touch.js levelMode (optional); C1's ids; C4 with C8; lab scripts to ?preset= then the aliases.
* Not checked: that every older release's fillMs measured the same thing. Gate not run: the change is one Markdown page and a line doc.

Regexes (product code = client server common carrier ingest scripts, without *.md and client/decode/wasm/built):
fill family `\b[Ff]ill(s|ed|ing|Frames|To|_frames|_range|_resumes|_priority|Reader|Handlers|_step)?\b|issueFill|addToFill|armFill|arm_fill|OpeningFill|resuming_fill|queue\.fill`;
C4 `\b(fillMs|fillSize|fill_ms)\b`; C2 `keepAhead|keptAhead|keep-ahead`; C5 `memoryWindow|memory window`; C1 `"on-demand"|on demand|onDemand|ON_DEMAND|on_demand` and
`"window"|window: ?\{|\?window=|"window", ?"v0"|"read-ahead"`; C6 `[Ww]indow(Width|Center|_grey16|_rgb8|Table|_table|Mode|Pass|Step)`;
QUIC `send_window|initial_window|stream_window|connection_window|send-window|initial-window`; C7 `[Dd]ownloader`; C8 `downloadMs|mean download`.

For the owner, in plain words: the client today uses "fill" for two different things, the server pushing frames in order and the
time until the frames a preset wants are ready, and "window" for four (a preset, the frames held in memory, DICOM's brightness
window, the browser). The page proposes keeping "fill" for the server's push only, calling the measure "held", and renaming two
presets so their names stop borrowing other words: "window" to "nearby" and "read-ahead" to "kept ahead". You pick the names;
the only costly one is fillMs: 73 saved files use it, so readers would accept both names rather
than rewrite old rows.

## Resume

Done. KEEP-ARRIVALS-SHELVE (first due in table order) was passed over: its brief asks a non-review merge into claude/release-v0
and a branch deletion, which a queue worker's standing prompt forbids; left for the coordinator.
