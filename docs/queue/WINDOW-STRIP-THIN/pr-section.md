
## A thin line (WINDOW-STRIP-THIN)

`771d383bb`, `c0c6eab18`. The strip is now a canvas **8 px tall between the picture and the bar**: `body.strip` takes its
room from the picture before the view is sized, so it covers none, with no box behind it. Cell heights 2, 4, 6 and 8 px by
state, so the states differ without colour too; the reader's place is a white mark edged in black. The four counts sit
**in the bar**, in short words (*ready*, *kept*, *coming*, *not asked*, *of N*). A pointer over the line or the counts
shows them in full (`title`); a tap on either unfolds the bar and spells them out.

Checks: `strip.test.mjs` (short words, the full sentence, at least 2 px between neighbouring heights; 5 mutants killed);
`check.mjs --strip` (fill, `?window=v0`, on demand) now reads the full words from the title and checks the line is at most
8 px and lies between the picture and the bar; `--tabs`' on-demand reopen reads the title. Three browser mutants killed:
a 12 px line, no room taken from the picture, a wrong word in the title. Not re-timed: each change draws the same cells on a
smaller canvas, and the counts write the same number of elements.

Pictures (515 copies of the contract's grey frame; a first visit kept frames 0–149, a second on demand scrolled to 300;
`claude/work-ledger:docs/queue/WINDOW-STRIP-THIN/`, made by its `shots.mjs`): a Pixel 7 emulated, and a 1280×720 desktop
halved to 640×360 at JPEG quality 20, as a shared screen might show it. Seen in them: at the phone's width the line, its
mark and the counts read, but the counts take the bar's free width, so the status line is pushed out (a tap unfolds the
bar and shows it); halved at quality 20 the ready and not-asked parts and the mark still read, while the thin kept cells
between ready ones blur into green, and the counts are as small as the rest of the bar's text. Limits: emulated phone,
headless Chromium on SwiftShader, tiny frames; no real phone or screen share.
Gate: `scripts/gate.sh --quick` OK in 598 s on `c0c6eab18` (skips: the ingest's builds, numpy, pydicom, Mesa, nginx, the fetched stacks).
