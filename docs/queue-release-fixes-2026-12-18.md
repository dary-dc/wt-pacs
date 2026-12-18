# 2026-12-18: fixes on the V0 release

Opened 2026-12-18 13:45 UTC by the coordinating session of the release, at the owner's word, from the owner's own use of the
demo. The standing rules of [`queue-2026-11-30.md`](queue-2026-11-30.md), its amendments and the worker's procedure it cites
([`queue-2026-11-24.md`](queue-2026-11-24.md)) hold here unchanged, the review fix loop included.

Closes 2026-12-23 23:59 UTC. Nothing here holds the lab host.

**How these rows land.** Each build is on its own branch from `claude/release-v0`'s tip at its start, with a draft PR into
`claude/release-v0`. Each review is blind, by a session that wrote none of what it reads; with no blocker it merges into
`claude/release-v0`, `--no-ff`, never forced, one at a time in the order the needs give, and is done only once the push's CI
run is read green. A conflict in a `docs/lines/` file keeps both sides; a conflict in code is a blocker. Nothing here touches
`main` or a deploy: the owner says the word for `main`.

## Rows

| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| ON-DEMAND-LIMITS | 12-18 13:30 | — | `claude/on-demand-limits`: on demand's fast scroll documented as a known limit and an open question; the old session limits corrected in the docs; its status file; draft PR | 12-19 12:00 |
| ON-DEMAND-LIMITS-REVIEW | 12-18 13:30 | ON-DEMAND-LIMITS done | a merging review, as above; findings in its status file | 12-19 20:00 |
| USAGE-ON-LIST | 12-18 13:30 | — | `claude/usage-on-list`: the *Data usage* setting on the series list beside the other options, gone from the viewer; its status file; draft PR | 12-19 12:00 |
| USAGE-ON-LIST-REVIEW | 12-18 13:30 | USAGE-ON-LIST done, ON-DEMAND-LIMITS-REVIEW done | a merging review, as above | 12-19 20:00 |
| NEARBY-REST (**held** 12-18: the owner wants a share of the window kept behind, not a centred one; the brief is to be rewritten) | 12-18 13:30 | USAGE-ON-LIST-REVIEW done | `claude/nearby-rest`: the memory window centred again once the reader stops; timed against the release and against a window always centred; its status file; draft PR | 12-20 20:00 |
| NEARBY-REST-REVIEW | 12-18 13:30 | NEARBY-REST done | a merging review, as above; the timed rows re-read from their raw lines | 12-21 12:00 |
| SCROLL-REPORT | 12-18 13:30 | NEARBY-REST-REVIEW done | `claude/scroll-report`: how the reader moved and waited, as a few numbers in the telemetry report; its status file; draft PR | 12-21 20:00 |
| SCROLL-REPORT-REVIEW | 12-18 13:30 | SCROLL-REPORT done | a merging review, as above | 12-22 12:00 |

## Briefs

Each opens with its plan: what is decided, the options, what rules each out, how it is checked. Every result names its
fixtures and their limits.

### ON-DEMAND-LIMITS

*Decided (the owner, 12-18):* on demand is not fixed now; what it does is documented, its design comes later. Docs only.
*What to write, in `docs/client/design.md`:* under §Known limits, what a fast scroll does when every frame is already on the
device. (1) Each step asks its own frame, and `#arrived` in `client/view/controller.js` paints a frame only while it is still
the current one, so past the decoder's rate the frames between are never shown and the reader sees the last one. (2) Those late
frames are then held until the memory window is full (`FrameStore`'s budget is the window in every preset), scattered along a
path the reader may never take again. *Derived*, the release's own controller run in node 2026-12-18: steps 0 to 40, five late
decodes (3, 9, 17, 26, 33), then 40: painted 40 alone, held all six. Re-run it, and keep the script only if a test fits. Under
§Open, the question, with its options and what theory predicts for each: a late frame painted when it is nearer the hand than
the one shown; frames passed let go at once; the frames around the reader decoded from the device's kept copies, with no
network use (the owner's idea, the first candidate). What decides: a timed scroll over kept frames at several speeds.
*Also:* the session limits are 256 in all and 16 an address since 12-16 (`server/src/transport/admission.rs`); every
present-tense 64 or 1024 is corrected (`deploy/README.md` and `docs/transport/design.md` have some; search `docs/` and
`deploy/`). Dated history keeps its numbers. One more fact for `deploy/README.md`: the 16 is shared by everyone behind one public
address, and a tab closed abruptly keeps its place until the idle timeout. *Rules out:* any code change. *Check:* the gate's
link check; each corrected number read against the code; `docs/lines/client.md` and `release.md` in step.

### USAGE-ON-LIST

*Decided (the owner, 12-18):* the *Data usage* setting leaves the viewer's bar and joins the list's options, beside *what is
loaded*, *telemetry* and *about the slice* (`client/viewer/list.html`'s `#extras`). It is chosen before a series opens, so
nothing reloads. *Options, simplest first:* (a) the list writes the choice as the viewer does now (`choosePreset`, this browser's
storage) and the viewer reads it with `presetOf` unchanged; (b) the choice carried in each link as the other options are.
(a) is preferred: no new mechanism, and the choice stays kept by the browser. *Rules out:* changing the preset of an open
viewer; a second copy of the presets' names or lines (`client/view/presets.js` is the one place); any change to `?preset=` and
its two aliases, which still win over the kept choice. *Removed from the viewer:* the select, its styles, `dataUsageOn`, and
whatever only they used. A host of one series has no list: there the setting is `?preset=` alone; say so in
`client/README.md`. *Check:* the list on a phone-sized page shows the four with their lines and the kept one chosen; a
choice, then a series opened, runs under it, read from the page's report; a return to the list shows it still; `?preset=`
wins; the viewer has no setting left. Unit tests and the viewer check moved with it, mutated. The opening is not slower:
nothing is added to the viewer's path, so show that by the files it fetches, not by a timing. The gate with `--brief`.

### NEARBY-REST

*Decided (the owner, 12-18):* while the reader moves, the window stays ahead first, as released; once the reader stops, it is
centred again. *The defect:* `docs/client/evidence/ask-model.md` §1 and §5 chose "behind first moving, centred dwelling", and
`docs/glossary.md` §want order says that at rest the two sides are taken in turn, but `#toward` in `client/view/controller.js`
changes only in `show()`, so a stop never ends it. *Derived*, the release's controller in node 2026-12-18, a window of 21
frames: after a jump 10 behind and 10 ahead; after a scroll of 30 steps 0 and 20; 3 s after the stop still 0 and 20.
*Options:* (a) one timer in the controller, set at each step, that clears the direction and sends the want again; (b) the same
on the cine's or the input's side. (a) unless the code shows otherwise: one owner of the direction. The pause that counts as a
stop is one constant; no reader data gives it, so say it is assumed and why its value is longer than a slow reader's step (the
timed cell steps every 300 ms). *Rules out:* a new setting; any change while the reader moves; a frame held on the device asked
of the network again; a stop during cine, which steps on its own clock.
*Check:* a unit test for the stop, for a step before the timer ends, and for a rock over a group boundary that still fetches no
group twice (the held-group rule), each mutated; groups of 1 and 8; every preset, since one order serves all four.
*Timed, the rule written in the status file before any run*, on the relay's LTE form with `lab/window-v0/jump.mjs`, interleaved,
arms: the release's tip, the same again (A/A), this branch, and a window always centred (the default's order before
`81d82f74c`, a lab arm only, never merged). Cells: a pass forward then straight back at 300 and 40 ms a step; a pass forward, a
3 s stop, then back; a pass forward, the same stop, then forward on. Metrics: each step's wait on each leg (median, p90), bytes
on the wire, the first picture. It merges if no leg and not the first picture is worse than the release past the A/A noise rule
(`docs/client/evidence/measurement-noise-floor.md`), and the leg back after the stop is named better, tied or worse. The always
centred arm is reported for the owner and decides nothing here. *Evidence goes to* `ask-model.md`, a dated section, with the
limits: one tomosynthesis dataset, one emulated link, software decode, no reader data. `design.md` and the glossary in step.

### SCROLL-REPORT

*Decided (the owner, 12-18):* whether the window should always keep frames behind the reader is decided by data on how readers
move, so the report carries it. The report stays one a series opening, sent at each hide and once at the fill; no notice is added.
*What, as few numbers as answer it:* steps; turns, split by whether a stop came first (NEARBY-REST's constant); how far a reader
goes back after a turn, as counts in a few fixed ranges; steps that waited for their frame, with the median and 90th percentile
of the wait, forward and back apart. Cine's own steps are not the reader's and are left out, or counted apart.
*Options:* counted in the view worker, which sees every step and every paint, and read with `telemetry()`; or in the page.
*Rules out:* a trace of positions or times of single steps (a report holds counts, as the question shown to the user says); a
report over the receiver's 4 KiB. *Easy to miss:* a new field is a new schema number, and the receiver keeps only the schemas its
pattern names (`$visit_kept` in `deploy/nginx/wt-pacs.conf.template`, 1 to 3 today) while the development server has its own
check: a report of the new schema must be kept by both, shown by a test that fails on today's pattern. The fields' table in
`docs/adr/telemetry-in-production.md` §8 gains its rows (its test fails without them). *Check:* a scripted scroll with known
turns and stops gives the known counts; a visit of the largest counts stays under 4 KiB; mutated; nothing added to a step but
counting. The gate with `--brief`.
