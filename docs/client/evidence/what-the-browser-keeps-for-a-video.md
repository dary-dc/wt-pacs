# What the browser keeps for a `<video>`, and what the page controls of it

The owner's question (2026-12-22): can we control what the browser keeps for a `<video>`? Two uses apart: a plain `src`
fetched by the browser itself over HTTP/3 (the shelved clip by URL, [`../../design/us-element-play.md`](../../design/us-element-play.md) §8),
and Media Source, where the page appends what it fetched (the same page, §2.2). It does not repeat that page, nor the
transport race in [`../../transport/evidence/h3-fetch.md`](../../transport/evidence/h3-fetch.md). Every claim is labelled
**source** (quoted, with where and when it was read), **read** (from engine code, named file), **derived**, **theory** or
**measured**.

## 1. The decision, its outcomes, the predictions (pre-registered 2026-12-22, before the first counted run)

**Decision.** Whether what the browser keeps for a `<video>` alone discards the element for a scrolled stack, for a cine,
or for neither. It does not decide the element's other costs (the exact frame, window and level, the first picture: the
design page's §2.4 and §3).

**Outcomes and what each leads to.**

* **A. The page can hold what it needs.** Under Media Source, `buffered` is what we appended until we `remove()` it or the
  engine's quota is reached, and the quota is far above a clip; under a plain `src`, a clip is fetched once and kept while
  the element lives. Buffer control discards nothing; the element is judged on its other costs.
* **B. The engine drops what a cine needs while it plays.** Eviction under a clip's size, by the engine's own choice,
  forcing a refetch inside a loop. Discards the element for a cine.
* **C. Nothing the page can hold serves a scrolled stack.** The element keeps coded bytes; a stack scrolled frame by frame
  is a seek a frame, each decoded from its group's key frame, and the decoded frames are the engine's. If so, buffer
  control is not what decides a stack: the seek's decode is (the design page's §7, option D).

**Predictions (theory, from §2's sources), and what refutes each.** The cell is headless Chromium on a cloud container:
behaviour and byte counts only, no time quoted as a phone's.

| | prediction | refuted if |
| --- | --- | --- |
| P1 | plain `src`, `preload=auto`: a clip under 25 MiB is fetched whole and stays buffered whole; a seek ahead and a seek back after the fill send no request | a request or more than 2 % of the file's bytes on the wire after `buffered` covered the clip |
| P2 | plain `src`, `preload=metadata`: under 64 KiB of the body before a play or seek (Chromium's 2 MiB preload shifted down by 6) | more than 64 KiB on the wire before the first seek |
| P3 | plain `src`, a reload of the page in the same browser: the response is revalidated from the HTTP cache, under 5 % of the file on the wire | a full refetch |
| P4 | Media Source: `buffered` is exactly what was appended; `remove()` takes it out by `updateend`; a seek back into a removed range shows nothing until the page appends it again | `buffered` differs from what was appended, or a removed range plays |
| P5 | Media Source under a forced quota (`--mse-video-buffer-size-limit-mb=1`, a clip larger than 1 MiB): the engine evicts by itself, ranges before `currentTime` first; `appendBuffer` throws `QuotaExceededError` only when nothing can be evicted | the buffer passes the quota, nothing is evicted, or an append is refused while ranges behind `currentTime` remain |
| P6 | Media Source, a reload: nothing kept; the page's own fetches decide what crosses the wire (with the HTTP cache, a revalidation) | — (a check, not a claim) |

**Protocol.** Fixture `usb_cine` (64 frames 512², 25 a second, lossy-sourced: `docs/FIXTURES.md`), and for the forced quota
`usb_cine_long` (515 frames, the clip it is cut from), each coded here by FFmpeg's SVT-AV1 at 8-bit 4:2:0 with a key frame
every 8 frames (a stand-in for the product's writer, which is shelved at `ee46397bf`: the bytes are not the product's, the
buffering rules are the engine's). A progressive MP4 (`moov` first) for the plain `src`, a fragmented one (a fragment a
group) for Media Source. Served by a small HTTP/3 server on loopback (aioquic, single byte ranges, `ETag`,
`Cache-Control: no-cache`, as the product's `element.conf` sets), which logs every request, its range and the bytes it
queued, and counts every UDP byte it sends. Headless Chromium (Playwright's) with `--origin-to-force-quic-on`. The arms
(src-auto, src-metadata, mse, mse-quota) run in a seeded shuffled order, three rounds, a fresh browser each run. Steps a run:
load, wait for the fill to settle, seek ahead (2.2 s), seek back (0.2 s), reload; `buffered` and the server's bytes read
after each. Raw rows: `lab/video-buffer/rows/`.

## 2. What the sources say (read 2026-12-22)

Engine code is each project's `main` as served by GitHub on 2026-12-22: Chromium (`chromium/chromium`), Firefox
(`mozilla-firefox/firefox`), WebKit (`WebKit/WebKit`). A later version may differ.

### 2.1 A plain `src`: the engine decides, the page hints

**The standard leaves every byte to the engine** (**source**, WHATWG HTML, *Media elements*):

* `preload`: "The preload attribute is intended to provide a hint to the user agent about what the author thinks will lead
  to the best user experience. The attribute may be ignored altogether, for example based on explicit user preferences or
  based on the available connectivity." `auto` "can put the user's needs first without risk to the server, up to and
  including optimistically downloading the entire resource".
* Fetching: "User agents may decide to not download more content at any time, e.g. after buffering five minutes of a one
  hour media resource, while waiting for the user to decide whether to play the resource or not".
* Keeping: `buffered` "Typically this will be a single range anchored at the zero point, but if, e.g. the user agent uses
  HTTP range requests in response to seeking, then there could be multiple ranges. User agents may discard previously
  buffered data."

**Chromium** (**read**, `third_party/blink/renderer/platform/media/multi_buffer_data_source.cc`): it reads ahead "10 seconds of
data, clamped to some min/max value", between `kMinBufferPreload = 2 << 20` and `kMaxBufferPreload = 50 << 20`, at the
file's bitrate (200 kbit/s if unknown), and pins at least `kDefaultPinSize = 25 << 20` ahead of the read position. A file
shorter than that pin is kept whole: "We just make pin_forwards/backwards big enough to encompass the whole file regardless
of where we are". Under `preload=metadata` the read-ahead is "shifted down" by `kMetadataShift = 6` ("This shift turns one Mb
into one 32k block"). What is not pinned leaves slowly: "Prune 80 blocks per 30 seconds. This means a full cache will go away
in ~5 minutes" (`multi_buffer.cc`, blocks of `1<<15 == 32kb`, `url_index.cc`), and a URL's cached data is reused by another
element of the same renderer for `kUrlMappingTimeoutSeconds = 300` after its last use, if ranges are supported ("When ranges
are not supported, we cannot re-use cached data.").

**Firefox** (**read**, `modules/libpref/init/StaticPrefList.yaml`): "Stop reading ahead when our buffered data is this many
seconds ahead of the current playback position", `media.cache_readahead_limit` 60 (30 on cellular); resume below
`media.cache_resume_threshold` 30 s (10); a "File-backed MediaCache" of `media.cache_size` 512000 KiB (32768 on cellular),
a memory-backed one up to `media.memory_cache_max_size` 8192 KiB. All user preferences: no page sets them.

**Safari** plays a plain `src` through the system's player; its read-ahead and keep rules are not in WebKit's open source and
were **not read**: the missing piece for Apple devices.

**What the page has** (**derived** from the above): it reads `buffered` (times, never bytes), hints with `preload`, asks with a
seek or a play, and drops the element's hold by removing `src` and calling `load()` (the renderer's copy may outlive it, as
above). It cannot pin, size or clear the engine's cache, nor learn its bytes. The HTTP cache under it follows the response's
headers, which the server controls (§3: a reload revalidates). One way round, **theory, not run here**: a Service Worker
answering the element's range requests from the page's own store, so the page owns the bytes under the engine, though not
the engine's buffer above them.

### 2.2 Media Source: the page appends and removes; the engine evicts at its quota

**The standard** (**source**, W3C Media Source Extensions, Editor's Draft 09 November 2026):

* Prepare append: "Run the coded frame eviction algorithm. If the [[buffer full flag]] equals true, then throw a
  QuotaExceededError exception and abort these steps." Its note: "This is the signal that the implementation was unable to
  evict enough data to accommodate the append or the append is too big. The web application SHOULD use remove() to
  explicitly free up space and/or reduce the size of the append."
* Coded frame eviction: "Let removal ranges equal a list of presentation time ranges that can be evicted from the
  presentation to make room for the new data." Its note: "Implementations MAY use different methods for selecting removal
  ranges so web applications SHOULD NOT depend on a specific behavior. The web application can use the buffered attribute to
  observe whether portions of the buffered data have been evicted."
* `ManagedMediaSource`, the managed variant, may also clean up with no append: "Let removal ranges equal a list of
  presentation time ranges that can be evicted from the presentation to ensure uninterrupted playback from currentTime until
  such presentation could be retrieved again." and "The web application would listen to the bufferedchange event to observe
  whether portions of the buffered data have been evicted." Which engines offer only the managed variant on which device was
  **not read** here.

**Each engine's quota** (**read**), a `SourceBuffer`'s video track:

| engine | video | audio | source |
| --- | --- | --- | --- |
| Chromium, desktop | 150 MiB; 30 MiB on a low-end device | 12 MiB; 2 MiB | `media/base/demuxer_memory_limit.h`, `_default.cc` |
| Chromium, Android | 150 MiB; 80 MiB partial low-end; 30 MiB low-end; 15 MiB on a 512 MiB Android Go device | 12; 5; 2; 1 MiB | `demuxer_memory_limit_android.cc` |
| Firefox | 150 MiB | 20 MiB | `dom/media/mediasource/TrackBuffersManager.cpp`, prefs `media.mediasource.eviction_threshold.video` and `.audio` |
| WebKit, macOS | 304 MiB a `SourceBuffer`, 90 % of it for video | 10 % | `Source/WebCore/page/cocoa/SettingsBaseCocoa.mm`, `Modules/mediasource/SourceBuffer.cpp` |
| WebKit, iOS family | 165 MiB a `SourceBuffer`, the same split | | the same: "iOS Devices have lower memory limits, enforced by jetsam rates, and a very limited ability to swap. Allow SourceBuffers to store up to 165MB each, roughly half the limit on macOS" |

**Chromium's eviction order** (**read**, `media/filters/source_buffer_stream.cc` `GarbageCollectIfNeeded`): nothing while the
buffer plus the append fits; past it, first what lies after the last append and before `currentTime`, then "Try removing data
from the front of the SourceBuffer up to |media_time| position", then "Try removing data from the back of the SourceBuffer,
until we reach the most recent append position"; when that frees too little, the append is refused. The switch
`--mse-video-buffer-size-limit-mb` overrides the quota (`media/filters/source_buffer_state.cc`): the cell's forced quota.

### 2.3 Decoded frames: the engine's, under either use

No API holds a decoded frame of the element. Chromium keeps a handful in its pipeline: "Total number of video frames which
are populating in the pipeline." `kMaxVideoFrames = 4` (**read**, `media/base/limits.h`). A page can copy the frame on screen
out in a frame callback (`VideoFrame` from the video, as the design page's §2.3 did), never keep the engine's.

## 3. Results (measured 2026-12-22)

**Fixtures and limits.** `usb_cine` (64 frames) and `usb_cine_long` (515), fetched by `lab/av1/fetch_data.sh` and checked against
their pins, coded by FFmpeg's SVT-AV1 1.7.0, CRF 20, a key frame every 8 frames, 8-bit 4:2:0: `cine.mp4` 294 080 B
(progressive), `cine-frag.mp4` 294 996 B (a fragment a group), `long-frag.mp4` 2 279 346 B (20.6 s). The product's writer made
472 941 B of `usb_cine`'s view (the design page's §8): these are stand-ins of the same shape, not the product's bytes. Server:
`lab/video-buffer/h3_server.py` (aioquic 1.10.0, HTTP/3, loopback, `ETag`, `Cache-Control: no-cache`, single ranges; it
answers an open range with the rest of the file, as a static server does). Browser: Playwright's headless Chromium
159.0.8154.112, `--origin-to-force-quic-on`, a fresh browser a run, on a 4-core cloud container. Three rounds, the four arms
shuffled by seed 1 (`cell.mjs`); a step is read when the server has sent nothing for 1.5 s. Loopback moved at most 2.3 MB a
run: the host never neared saturation, and no time is quoted. Not covered: a phone, a lossy path, Firefox, Safari, a clip
larger than 25 MiB, an element removed and another made for the same URL, the product's nginx. Raw rows:
[`lab/video-buffer/rows/2026-12-22.jsonl`](../../../lab/video-buffer/rows/2026-12-22.jsonl) at `e5a1a52b4`.

**Every round gave the same ranges, the same requests and the same bytes within 63 B**; UDP bytes the server sent, median of 3:

| arm | load | seek ahead (2.2 s) | seek back (0.2 s) | reload |
| --- | --- | --- | --- | --- |
| `src`, `preload=auto` | 307 770 B, one `bytes=0-` answered whole; `buffered` [0, 2.56] | 0 B, no request | 0 B | 234 B: `cell.html` and the clip's `bytes=0-294079` both 304 |
| `src`, `preload=metadata` | 307 796 B, the same one request; [0, 2.56], `readyState` 4 | 0 B | 0 B | 234 B, both 304 |
| Media Source, the page's `fetch` | 308 709 B; every fragment appended, [0, 2.56] | 0 B | 0 B | 235 B, both 304 |

Media Source, then: `remove(0, 1)` left [1.28, 2.56], the next key frame (the removal runs to the next random access point);
a seek to 0.2 s then stayed at `readyState` 1 (metadata only) with no request: nothing shows until the page appends again.

**Media Source under a 1 MiB quota** (`long-frag.mp4`, 9 s of it fit): with `currentTime` at 0 the 29th fragment was refused
with `QuotaExceededError` at [0, 8.96], nothing evicted (all of it ahead of `currentTime`). With `currentTime` moved to 8.76 the
appends went on and the engine evicted from the front by itself: [1.28, 10.56], [3.52, 13.12], [6.08, 15.68], down to [8.64,
17.92], the group holding `currentTime`, where the next was refused again. Moved to 17.72, the rest went in: [11.52, 20.6]. A
seek back to 0.2 s: `readyState` 1, no request. All three rounds alike, fragment for fragment.

**Against the predictions.** P1 holds at 0.29 MB (a seek inside a clip fetched whole asks nothing; the 25 MiB pin itself is
read, not run). **P2 is refuted**: `preload=metadata` cost the whole clip, one open range answered whole, and the clip was
buffered whole; **theory**: the engine shrinks how far it reads, not what its open range lets the server send, and a
QUIC stream's credit (Chromium's 6 MiB, [`h3-fetch.md`](../../transport/evidence/h3-fetch.md)) is far above a clip, so only a
range the browser closes would save bytes. P3 holds (234 B, both 304). P4 holds, rounded to key frames. P5 holds as read:
front first, refusal only when nothing lies behind `currentTime`'s group. P6: the page's `fetch` revalidated (235 B).

## 4. What the page controls

| | plain `src` | Media Source |
| --- | --- | --- |
| **controls** | the URL and its headers (the HTTP cache: a reload revalidates); when the element exists | what is fetched, when, from where; what is appended (each group whole); what is removed (`remove()`, to the next key frame); what is read again after a refusal or an eviction; holding the coded bytes itself, outside the engine |
| **influences** | how far ahead the engine reads (`preload`, play, seeks): a hint, which on a small clip saved nothing (P2) | which ranges the engine evicts, by where `currentTime` stands (front first, read in Chromium; the standard leaves the order open) |
| **cannot** | the read-ahead's size, the keep, the pin, the cache's clearing, the bytes held; Safari's rules (not even read) | the quota (15 MiB to 304 MiB by engine and device); eviction past it; a managed source's cleanup with no append; decoded frames (both uses) |

## 5. Verdict, with its scope

**Neither use is discarded by buffer control alone, for a cine or for a scrolled stack** (scope: headless Chromium on loopback,
two clips of one series coded here, the engines' code as read today; Safari not run, its plain `src` not read).

* **A cine** is held whole either way. `usb_cine`'s view is 0.3–0.5 MB and its 515-frame source 2.3 MB here, against 15 MiB at
  the least (a 512 MiB Android Go phone, Chromium) and 165 MiB on an iPhone (WebKit): **derived**, 6 times at the worst and over
  300 times at the best. Under Media Source a quota hit shows as a refused append, never a silent loss, while the page holds the
  bytes to append again; under a plain `src` Chromium pins a file under 25 MiB whole (**read**; seen at 0.29 MB). The risk left
  is the managed variant's cleanup, which may drop ranges with no append: the page then appends them again from its own copy.
* **A scrolled stack** gets nothing from the element's buffer that our path lacks: the coded bytes fit, but a frame shown is
  decoded from its group's key frame at each seek, and the decoded frames are the engine's (about 4 in Chromium's pipeline).
  What decides the element for a stack is that seek's decode, the design page's §7 option D, not the buffer.

Nothing is to be fixed: the element is shelved and no product code uses it; P2's waste (a whole clip under `preload=metadata`)
would matter only for a list of clips the reader never opens, which the product does not build.

**In plain words.** When the page hands the video player a plain link, the browser decides everything: how much it downloads
ahead, what it keeps, when it throws it away. Our clips are small enough that Chrome simply downloads the whole clip and keeps
it while the player exists; asking for "metadata only" still downloaded the whole 0.3 MB clip in our test, because the server
sends the rest of the file faster than the browser stops reading. When the page feeds the player itself (Media Source), the page
decides what goes in and can take it out; the browser only throws things away when a fixed budget is full, 15 MB on the
smallest Android phones to 165 MB on iPhones and 150 MB on most others, which is tens to hundreds of times one of our clips.
We forced a 1 MB budget to watch it: Chrome threw away what was behind the playing point, and refused new data, loudly, once
nothing behind was left. The picture the player has decoded is never ours to keep. So the buffer is not what rules the video
element in or out: for a cine it can hold the whole clip; for scrolling through a stack, the cost is decoding each frame from
its group's start, a separate question.
