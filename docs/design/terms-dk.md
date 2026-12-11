# The old words and the data usage presets: an inventory and a proposal

TERMS-DK, 2026-12-11 (`docs/queue-client-2026-12-09.md`). The owner, 12-11: the old words move to the data usage presets'
at some point. This page says where *fill*, *fill mode*, *download*, *keep-ahead*, *window* and *on demand* are used on
`claude/release-v0` (`54d92c0b6`), which concept each use names, one proposed name per concept, and what a rename would
touch. **Nothing is renamed; the owner picks.**

**Fixture and limits.** One tree, `claude/release-v0` at `54d92c0b6` (VIEW-DK-BUILD merged: `client/view/presets.js` holds
the four presets). Counts are *measured* with `git grep -I -o` (commands in §Method) and are occurrence counts of a regex,
not a reading of every line: the *fill* family's regex also catches `Array(n).fill(…)`, which is no concept of ours
(a few dozen, not separated), and `window` on its own is not counted, since it is mostly the browser global. Product code
is `client/ server/ common/ carrier/ ingest/ scripts/` without Markdown and without the built WASM glue; `lab/` and `docs/`
are counted apart because they hold saved rows.

## The concepts

| # | concept | words used for it today | where (product code, *measured*) | the glossary |
| --- | --- | --- | --- | --- |
| C1 | **the client's preset** (D, K) | preset ids `on-demand`, `window`, `read-ahead`, `whole-series`; aliases `?fill=0`, `?window=v0`; status line *on demand*, *filling* | `presets.js` (the one place that names one), `viewer.js:431`, the page checks; ids and aliases 43 in 22 files, *on demand* 45 in 13 | *data usage preset*, *want order* |
| C2 | **the keep part** (K's frames, fetched and kept coded) | *keep-ahead*; `#keepAhead` (`controller.js:89`), `keepAhead()`/`keptAhead()` (`downloader.js:296,372`), priority `"keep"`, `keepAheadWorld` (tests) | 22 in 5 files | *keep part*, and *keep-ahead* defined again as the same thing |
| C3 | **the server's push in index order** | *fill*, `stream_frames`, *run*; `FillReader`, `fill_resumes`, `fill_priority`, `OpeningFill`; the client's `fillFrames`, `issueFill`, `queue.fill`, priority `"fill"` | about 1 120 in 70 files (server, `client/transport`, `client/contract`, `client/native`) | *fill*, *run*, *the opening ask* |
| C4 | **a measure: the decode part held** | `fillMs`, `#fillSize`, the status line's *fill N ms*; the visit report's `held`/`window` pair | 32 in 6 files; `lab/` 14 358 (saved rows, ~45 readers), `docs/` 45 | none |
| C5 | **the memory window** (frames decoded and held within the byte budget) | `memoryWindow()` (`controller.js:54`), *window*; also the preset C1 `window` named after it | 17 in 6 files | *memory window* |
| C6 | **DICOM's VOI window** | `windowWidth`, `WindowCenter`, `window_grey16`, `windowTable`, `touch.js`'s `windowMode` (the finger's window/level gesture) | 54 in 13 files | the standard's; *display level* |
| C7 | **the downloader** (the worker that owns a series' session) | *downloader*, `DownloaderClient`; native `download()` (`client/native/src/view.rs:129`) | 584 in 40 files | *downloader* |
| C8 | **a frame's time on the wire** (a measure) | `wireMs` inside, shown as *mean download* (`screen.js:70`) and saved as `downloadMs` (`visit-report.js:71`) | 6 in 5 files | none |
| — | **not ours**, kept as they are | the browser's `window` (22 in 10), the native app's OS window (`client/native/src/window.rs`), QUIC flow-control windows (`send_window`, `initial_window`: 71 in 10), the server's disk read-ahead (`FILL_WINDOW`, `read_path.rs`, 14; Linux's *readahead*), a browser file download (`a.download`), `pip download` | | standards' meanings |

*fill mode* survives only in history: `lab/view-dk/trace.mjs:37-41` (the release before the presets, by design) and 17 lines of
`docs/` describing it; it names C1 before the presets (`docs/client/evidence/ask-model.md` §12.2 removed it).

**What *fill* means on each side** (*derived* from the code, no run). On the server and the wire, a fill is C3 alone. In the
client, `fill` names C3 in `client/transport/` (the queue class `fill` is the frames issued as fill runs, `downloader.js:408`)
and C4 in `client/view/controller.js`: `fillMs` is set when `#have()` reaches `#fillSize()`, the preset's decode part
(`controller.js:159,305-312`), whatever the server did to bring it. Under *on demand* it stays `null` (`#oneFrame`), and the
status line then says *on demand*. So one client word covers a wire mechanism and a view measure; that is the clash worth removing.

## The proposal, one name a concept

| # | proposed | why, and the clashes it avoids | what a rename touches (*measured* counts above) | old rows |
| --- | --- | --- | --- | --- |
| C1 | keep the four presets, but rename two ids: `window` → **`nearby`**, `read-ahead` → **`kept-ahead`**; `on-demand` and `whole-series` stay | `window` collides with C5, C6, the browser global and the OS window; `read-ahead` with the server's disk read-ahead and Linux's *readahead*, a standard the server touches (CLAUDE.md §Names). *Nearby* says what the preset holds (the frames around the reader); *kept ahead* says what it adds (K, kept coded) and is C2's word | `presets.js` (ids, `says`), `presets.test.mjs`, `check.mjs`, `crafted.mjs`, `lab/view-dk/trace.mjs`, the glossary's *data usage preset*, `ask-model.md` §14 | the stored choice (`wt-pacs.data-usage`) of a browser that chose `window` or `read-ahead`: `chosen()` reads an unknown name as unchosen, so it would fall back to the default silently; an alias pair kept in `presets.js` keeps it. Aliases `?fill=0` and `?window=v0` stay while 25 and 8 files of scripts use them |
| C2 | **keep part** everywhere; *keep-ahead* dropped from the glossary | the glossary already names it; *keep-ahead* is a second name for one concept, and the alias `?window=v0` still carries the history | `controller.js`, `downloader.js` (+ test helper names), `lab/window-v0/mut.sh` (its mutant's source string), glossary, `ask-model.md` (4), `docs/lines/client.md` (1), `docs/design` (1) | none: no saved field |
| C3 | keep **fill** (and *run*) | the glossary defines it, the wire message is `stream_frames`, and it is ~1 120 occurrences; renaming the biggest concept buys least. It stays only if C4 leaves it | nothing | — |
| C4 | **`heldMs`**, *held in N ms* on the status line, *holding* while it runs | states the measure (the decode part held), not a mechanism; matches the visit report's `held`. The visit report's `window` (the decode part's size, `visit-report.js:69`) becomes **`decodePart`** | `controller.js`, `controller.test.mjs`, `viewer.js`, `visit-report.js` (+ test), `check.mjs` (its regex on the status line), `lab/visit-report/check.mjs`; the visit report's `SCHEMA` raised | ~73 saved files hold `fillMs` and 43 lab readers read it: readers accept both (`r.heldMs ?? r.fillMs`), saved rows never rewritten. *Not checked*: that every older release's `fillMs` measured the same thing; §12.2 of `ask-model.md` names `#fillSize` as "the fill" before the presets, so a reader comparing across 12-11 says which release a row came from |
| C5 | keep **memory window** | defined; it is the one *window* of the client's own that survives once C1 stops borrowing the word | nothing | — |
| C6 | keep (the standard's); optionally `windowMode` → `levelMode` in `touch.js` | glossary line 4: a standard's word keeps its meaning | `touch.js` (5) | — |
| C7 | keep **downloader** | defined, 584 occurrences, one meaning | nothing | — |
| C8 | **`wireMs`** in the visit report, *mean on the wire* on the screen | the code already calls it `wireMs`; *download* elsewhere means C7 or a file saved | `screen.js` (+ test), `check.mjs` (regex), `visit-report.js` (+ test), with C4's schema raise | saved visit reports with `downloadMs` (3 under `lab/visit-report/rows/`): readers accept both |

**Order, smallest first** (each a commit with its tests mutated, the gate whole): (1) C2, code and glossary, no saved
field; (2) C6's `levelMode`, if wanted; (3) C1's two ids with the stored-choice aliases; (4) C4 and C8 together, one schema
raise, readers taught both names before any writer changes; (5) the lab scripts from `?fill=0`/`?window=v0` to `?preset=`,
then the aliases may go. C3, C5, C7 and the not-ours rows stay.

**For the owner.** Three things decide: whether `nearby`/`kept-ahead` read right on the Data usage setting (other names that
avoid the same clashes: *around you*, *ten seconds ahead*); whether the status line should say *held* at all (it could show
the counts instead); and whether `fillMs` is worth renaming given 14 358 saved occurrences (the reader shim is two tokens a
reader; the cost is the confusion of two names in old and new rows).

## Method

```
git grep -I -o -E '<regex>' -- client server common carrier ingest scripts ':!**/*.md' ':!client/decode/wasm/built' | wc -l
git grep -I -o -E 'fillMs' -- lab | wc -l          # and -- docs
git grep -l 'fillMs' -- '*.py' '*.js' '*.mjs' '*.ts' '*.sh'
```

The regexes per concept are in `docs/queue/TERMS-DK.md` on `claude/work-ledger`.
