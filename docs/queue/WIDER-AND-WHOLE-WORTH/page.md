# Are *wider* and *whole series* worth their code?

Written 2026-12-30 by WIDER-AND-WHOLE-WORTH, theory and reading only: no run. Code read at `claude/release-v0`
`8f4e57e66`; the ordered list's spec at `docs/queue/LIST-DESIGN/page.md` (draft 3) on the ledger.
Labels: **read** (in code), **measured** (cited rows, another row's), **derived** (arithmetic on read or measured
figures), **theory**, **not known**. *Decides:* keep both, keep one, or remove; the owner's.
*Corrected 2026-12-30 by WIDER-AND-WHOLE-WORTH-FIX, from WIDER-AND-WHOLE-WORTH-REVIEW's findings: B1 (§5 (b), its
table's fourth row, §6: the one-way K's pass is `cubic-restart`'s only), m1 (J3 and J2 in §2, §3), m2 (§1, §6: the
cache outlives a visit on disk only). Options and recommendation unchanged.*

## 0 · The answer, short

Every preset, *nearby* included, already writes each frame it decodes to the device's cache (OPFS, else 256 MiB of
memory) and reads it back instead of asking the link again (**read**, §1). So a playback loop, a return to a place left
and a second visit are served from the device under *nearby*; the two settings add only frames **not yet seen**,
fetched ahead. That is worth something in one place: a series larger than its memory window (among the fixtures only
`dbts_b1`, a 15-frame window of 50), where it removed 0.35 to 1.3 s of waiting on a scroll and a link silence, at
+80 to +98 ms on a far jump (**measured**, one series, one link, §2). *Whole series* adds nothing *wider* does not,
except riding out a long loss of the link, at the price of the whole series' bytes on a phone (§3).

## 1 · What they do today (read)

A preset is two numbers (`client/view/presets.js`): `decode`, the frames decoded and held (at most the memory window,
`memoryWindow`: whole decoded frames in 256 MiB), and `keepMs`, the link's goodput × ms fetched past them and kept
coded. *Wider* is `keepMs: 10_000`, *whole series* `Infinity`; *nearby* and *on demand* are 0.

* **Inert where the series fits.** `Controller` sets `#keepAhead = keepMs > 0 && budget < n`: where the memory window
  holds the series, both are *nearby* exactly. W = n for every fixture but `dbts_b1` (`docs/client/design.html`).
* **The cache is not theirs.** `downloader.js` `keep()` writes every frame whose decode did not fail
  (`exact === true || "unchecked"`) whatever the preset; `serveKept()` reads a wanted frame from the cache before the
  wire; `controller.js` `want()`: "a frame let go is asked again, and the downloader reads it from its cache". The cache
  (`cache.js`) is keyed by the series' URL and identity, survives the visit on disk (OPFS) only, and evicts nothing;
  where OPFS refuses it is memory, gone with the page, and keeps nothing past `MEMORY_BYTES`, 256 MiB (`remember`).
* **Code only they use** (read; lines counted at the commit above):

| where | what | lines |
| --- | --- | --- |
| `client/transport/downloader.js` | `keepOrder`, `unkept`, `keepStopped`, `refetched`; `serveKeep`, `keptAhead`, `keepAhead`, `unkeep`, `uncached`; the `"keep"` cases in `fail`, `landed`, `setWant`, `serveWant`, `isQuiet`, the decoder's error | ≈ 64 of 1 145 |
| `client/view/controller.js` | `#keepAhead`; `openingWant`'s early return; `#parts`' whole order | 5 |
| `client/transport/cache.js` | `room()` (read only by `serveKeep`) | 2 |
| `client/transport/consumer.js`, `client/viewer/telemetry.js` | the `uncached` message; `cached.ahead`, `cachedAhead` | 4 |
| `client/viewer/viewer.js` | `keepMs` passed down; the refusal of a keep part under a level series | 3 |
| `client/view/presets.js` | the two rows | 2 |
| tests | `downloader.test.mjs` §Keep-ahead (10 tests, lines 1854–2062); one `controller.test.mjs` test; `presets.test.mjs`' two names | ≈ 230 |
| page checks | `series-check.mjs` (`?preset=wider`), `level-check.mjs` (its refusal), `run_check.sh`'s strip arm | ≈ 6 |

  Special cases that exist only for them: a keep frame the wire refuses is dropped, not failed; a kept keyframe whose
  decode fails is asked once more; a frame the cache could not keep stops the keep part; the opening want is withheld;
  a level series refuses them by name; the keep part waits for a timed run and moves one group a run.
* **What the ordered list would need to carry them** (theory, from LIST-DESIGN §1–§4). Today the list is "at most D".
  Carrying a keep part makes it D then ranges past the window: `[[c, …window…], [keep ranges]]`, a whole series one or
  two ranges, so the message stays small (§3.4 there). The server is unchanged (it writes the list in order, once). The
  page would have to (a) mark where decoding stops, one count in the message or its own bookkeeping on arrival, (b) send
  the keep ranges only once the window is in hand, else they compete with it under "first written, first sent", and
  (c) bound them by goodput × `keepMs` itself. Promise 2 (a full link) then holds until the keep part ends, which is
  what makes it cost a jump (§3).

## 2 · For

Fixture figures from `dbts_b1-q8-g8` (2560 × 3328, n 50, W 15, groups of 8, 0.463 MB a coded frame, 23.2 MB):
`docs/client/evidence/keep-ahead-depth.md` §2, §6 and `ask-model.md` §12.14, on `claude/release-v0`.

| case | what *wider* / *whole series* add over *nearby* | wait or bytes | how common |
| --- | --- | --- | --- |
| fast, steady link (100 Mbit/s) | frames past W on the device before the reader asks | **derived**: a frame is 37 ms of link, a group 0.30 s; scroll (3 a s) and cine (15 a s) do not outrun it, so the wait saved is ≈ 0, and software decode, not the link, bounds the cine (keep-ahead-depth §2). For the server: the same frames read and sent, earlier, where the reader goes on to see them; more where not (§3) | not known |
| 20 Mbit/s, scroll past W | the next group already here | **measured** −960 ms (*wider*) on a 49-step scroll, N 4 556 ms; a floor, the host decode-bound | volumes with n > W: DBT, long thin-slice CT; share not known |
| a link that drops, 1.7 s / 3 s | frames ahead held coded | **measured** −364 / −1 244 ms (*wider*); D alone hides less than theory at groups of 8 (§6 there) | not known |
| a jump inside the keep part's reach (J3, 20 at 2 s) | the frame jumped to already held | **measured** ×0.73 on LTE (1 060 → 772 ms, −0.29 s), ×0.57 on LOSS (3 558 → 2 043 ms, −1.5 s); CLEAN ×1.09, decode-bound (ask-model §12.14) | not known |
| a long loss (minutes) | *whole series*: every frame, once the fill ends | **derived**: the reader keeps reading the whole series; *wider* holds 10 s of link (16 MB at 20 Mbit/s, the whole of `dbts_b1`; 25 MB, 12 frames of a several-GB series) | not known |
| playback loop over n > W | nothing: the loop's frames past the window are read from the cache under *nearby* too (**read**, §1); the kept copy serves it, the link is not asked again | 0 bytes saved; wait bounded by decode | cine clips: W ≥ n on every fixture, so not even reached |
| a second visit | only frames ahead never seen on the first; seen ones are on disk under every preset | **derived**: 0.19 s of link a such frame at 20 Mbit/s | not known |
| a return to a place left | **measured** −342 ms (*wider*, return to frame 3); its cause is decode contention, not the link: `return-seen-wait.md` §7, §12 (a fix proposed for *nearby*) | ≈ 0 once that fix lands (theory) | every reading |

## 3 · Against

* **Bytes for frames never seen.** *Wider*: +1.4 MB on a far jump and +4.5 MB on a return, of 11.0 and 18.7 MB
  (×1.13, ×1.24 sent for each byte needed; **measured**, keep-ahead-depth §6), and nothing where the reader then sees the
  whole series. *Whole series*: every frame, ×n/seen; on a several-GB series 3.9 GB, 26 min at 20 Mbit/s
  (**theory**, keep-ahead-depth §2's table). Against the standing rule "a frame should be sent once" it is sent once,
  but needed perhaps never.
* **The reader's jump.** +98 ms (*wider*) on a far jump while it keeps, past the 50 ms rule; ×3.5 on LTE and ×4.6 on
  LOSS for the jump just after the window filled (J1), and ×1.41 on LOSS (847 → 1 196 ms) for the same jump at 15 s
  (J2) (**measured**, §6 there; ask-model §12.14). The cause is the standing
  network queue the keep part fills; the list's shallow send buffer does not shorten the network queue (LIST-DESIGN §1).
* **The server's load.** Packets a visit ×1.30 to ×1.94 (**measured**, §12.14, relay packets, a proxy). Reads from its
  store for frames never shown: as the bytes above.
* **The device.** Storage: the cache evicts nothing (**read**); *whole series* writes the series whole, the quota's
  questions in `cache-in-opfs.md` §5. The fill on a decode-bound host ×1.08–1.16 slower, the keep part's writes on the
  same cores (**measured**, §12.14). Battery and mobile data: the radio's time is the bytes above; **not measured**.
* **Code.** ≈ 80 product lines and ≈ 230 test lines (§1), ten special cases, a refusal, and in the list a second kind
  of list entry.

## 4 · What other viewers do (their documentation, quoted 2026-12-30)

* **Cornerstone3D** (the library OHIF builds on), `utilities.stackPrefetch`: "maxImagesToPrefetch: number = Infinity",
  "preserveExistingPool: boolean = true"
  ([API](https://cornerstonejs.org/docs/api/tools/namespaces/utilities/variables/stackPrefetch)). Its cache: "Individual
  2D images are volatile and will be replaced by new images hitting the cache", sized by the host "e.g. 1GB"
  ([cache](https://cornerstonejs.org/docs/concepts/cornerstone-core/cache)). So: when enabled, the whole stack, in
  memory, evicted under pressure.
* **OHIF**, `studyPrefetcher`: "Enable/disable study prefetching service (default: false)"; "Number of displaysets to
  be prefetched (default: 2)"; "Display sets loading order (closest (deafult), downward or upward)"
  ([configuration](https://docs.ohif.org/configuration/configurationFiles/)). Off by default for other series.
* **Weasis** (desktop): `weasis.download.immediately`, default `true`, "Start to download series immediately";
  `download.concurrent.series` 3; `download.concurrent.series.images` 4
  ([preferences](https://weasis.org/en/basics/customize/preferences/)). The whole series, to the local disk.

None of these is phone-first; none documents a bound in seconds of link. Whether they keep coded or decoded frames
ahead is not in the pages quoted.

## 5 · The simplest form that keeps each benefit (theory)

* Loop, second visit, return: kept by the cache under *nearby* already; nothing to keep.
* Scroll past W and a short silence (the one measured benefit): any of (a) a **bigger window**: decoded frames cost
  ≈ 37× their coded bytes on `dbts_b1` (17.0 MB against 0.463 MB, derived), so the 35 frames past W that 10 s of link fetches at 20 Mbit/s would be ≈ 600 MB of decoded
  memory a phone does not have (`memory-window-by-device.md`): it buys the scroll only on a computer; (b) a **short keep
  part in the default**, the one-way K of keep-ahead-depth §9.2.1 (2 s of link once two steps agree), as one number of
  the list, not a preset. It passes only under `cubic-restart`: −800 ms on the scroll, −75 ms on the 1.7 s silence
  (a 53 ms floor), no cost on either jump (§9.2.1), proposed to the owner there scoped to that controller. Under
  today's `bbr` (`tuning.rs`'s default; the transport's open question T1) the same arm removed 723 ms on the scroll and
  966 ms on the silence and cost the still jump +97 ms, as *wider* does (§9.1): it failed;
  (c) nothing, accepting the wait on volumes larger than their window.
* A long loss: only *whole series* keeps it, a reader taking a study offline; nobody has asked (the owner, 12-30).

| option | code | the list | scroll / silence past W | long loss | bytes never seen | far jump |
| --- | --- | --- | --- | --- | --- | --- |
| keep both | as today | D then keep ranges, a stop rule, a page-side bound | −0.4 to −1.3 s (measured) | kept (whole series) | up to the series | +98 ms, ×3.5 just after the fill (measured) |
| keep *wider* only | −1 preset row, −1 test | as above | as above | 10 s of link | ≤ 10 s of link | as above |
| remove both | −≈ 80 / −≈ 230 lines | at most D, as specified | the wait stays (n > W only) | none | none | today's |
| remove both, one-way K in the default | most of the keep part stays, under one number | D then one bounded range | `cubic-restart`: −800 / −75 ms; today's `bbr`: −723 / −966 ms (measured) | 2 s of link | ≤ 3.7 MB on `dbts_b1` (measured) | `cubic-restart`: no cost; today's `bbr`: +97 ms on the still jump (measured, one link) |

**Scope.** One series larger than its window (`dbts_b1-q8-g8`), one link at 20 Mbit/s and the 12-02 relay links, a
4-vCPU cloud container with software decode, headless Chromium; no phone, no radio, no reader data. Every "how common"
is not known; READERS-DEVICES is the row that would know. Nothing here was run.

## 6 · In plain words, for the owner

The two settings download frames you have not reached yet and keep them on the phone. Everything you have already
seen is kept on the phone under every setting, so looping a clip, going back, or opening the same series again never
downloads twice, with or without them, where the browser lets the page keep files; where it does not, the copy lives in
memory, at most 256 MiB, and is gone when the page closes. What they add is only "ahead of you": it matters only for series too big for
the phone's memory, which among our test series is one tomosynthesis volume. There, *wider* made scrolling and a short
network drop about a second smoother, and made a jump to a far slice about a tenth of a second slower; *whole series*
adds the ability to keep reading through a long outage, at the price of downloading the whole series even if you look
at three slices. *Whole series* has no benefit we can point to that a reader asked for; *wider*'s one benefit could be
kept as a small, fixed amount of fetching ahead inside the default, which the earlier depth study already proposed,
but only together with a change to how the server paces its sending, itself an open question; with today's pacing that
small look-ahead also made a far jump about a tenth of a second slower, as *wider* does.
Removing both saves about 80 lines of the downloader, about 230 lines of tests and lets the new ordered list stay as
simple as its spec. The choice is yours: keep both, keep *wider*, remove both, or fold a small look-ahead into the default.
