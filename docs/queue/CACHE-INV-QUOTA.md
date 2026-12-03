state: done
started: 2026-12-02 22:27 UTC
heartbeat: 2026-12-02 22:30 UTC
by: unLwdScw
outputs: findings in this file (`claude/work-ledger`); rows and harness in `docs/queue/CACHE-INV-QUOTA/`; `docs/lines/client.md` §Open 4 on this branch; no code, no PR
## Resume
Done. Read at `claude/eval-release` `8233112a7` (`client/transport/cache.js`, `downloader.js`, `viewer/viewer.js`),
with the repository's own quota research first (`docs/client/evidence/cache-in-opfs.md` §4 and its 2026-10-27/28 tables,
`docs/native/README.md` §3). One cell run, headless Chromium 158. Rerun:
`node docs/queue/CACHE-INV-QUOTA/run.cjs <checkout of claude/eval-release> rows.jsonl` (and `incog.cjs` the same way).

## Result

1. **Today's cache has no eviction and never asks for persistence** (`navigator.storage.persist()` is called nowhere):
   it lives in a best-effort bucket, which every engine may clear **whole, least recently used origin first**, under
   storage pressure; Safari also deletes script-written data after seven days of browser use without a tap or click.
2. **At the quota** (measured, Chromium, quota forced to 40 MB): the write that crosses it throws `QuotaExceededError`,
   the series switches to memory (256 MiB **per series**) for the rest of that tab, every frame still read back
   exact. A revisit reads what reached disk and asks the wire for the rest (36 of 50 kept, 14 asked again). A series
   first opened while the store is full keeps nothing on disk, ever, until something frees room.
3. **What frees room today**: only a different series served from the **same server address** (the cache's key is the
   address, `viewer.js` `cacheOf`): its identity differs, so the directory is emptied and refilled (measured). The
   store is thus bounded by the number of addresses a device has opened, each holding its last series.
4. **Bytes** (derived, `dbts_b1`, the largest fixture): a view kept view and exact ~130 MB; a four-view study ~0.52 GB,
   ~1.6 GB with two priors. Against a 128 GB phone: Firefox's best-effort 10 GiB is full after ~20 such studies;
   Chromium's and Safari's ~77 GB after ~148, before free disk, which binds first on a full phone.
5. **Recommendation**: This release as built: one series per address, a handful of addresses, far under any quota; nothing
   to change. Before a server serves many series from one address: key by series, then the 2026-10-27 rule
   (`cache-in-opfs.md`, least recently opened series evicted only when a write is refused, never one open), and the
   owner's call on `persist()` (below). `estimate()` must decide nothing (measured: it reports usage + 10 GiB even
   while writes are refused at 40 MB).
6. **Fixtures and limits**: synthetic frames, 50 × 460 000 B a series (`dbts_b1`'s view frame size); one 4-vCPU cloud
   container, 252 GB disk, 15 GiB RAM; headless Chromium 158 through Playwright; the quota forced by DevTools'
   `Storage.overrideQuotaForOrigin`, not a full disk; no Firefox, no Safari, no phone, no real series, no product page
   (the module driven directly); one run each.

Owner decision (later, not this release): ask `persist()` at the first series opened, which spares the store from
pressure clearing on Chromium and Safari (Safari grants it by heuristics such as a Home Screen web app) and lifts
Firefox from 10 GiB to half the disk, at the cost of Firefox's permission prompt. Recommended: yes, once keys name
series; today's address-keyed store does not need it.

**For the owner, in plain words.** The cache never deletes anything itself. That is safe for this release because the cache
files frames under the server's address, and a new series on the same address replaces the old one, so a device can
only ever hold one series per address. When the browser's storage is full, the cache does not break: the frame that
does not fit and the rest of that series are kept in memory for the tab, and the next visit fetches those frames
again. The browser itself may wipe the whole site's storage when the device runs low (or, in Safari, after a week
unused); the cache then simply starts empty. Once one server address serves many series, the cache will need to name
series in its key, delete the least recently opened series when full, and probably ask the browser to keep its
storage (`persist()`).

## Findings

### 1 · The browsers' rules, quoted

| engine | per origin | sources, verbatim |
| --- | --- | --- |
| Chromium | 60 % of disk, best-effort or persisted | MDN: "In browsers based on the Chromium open-source project, including Chrome and Edge, an origin can store up to 60% of the total disk size in both persistent and best-effort modes." web.dev: "Chrome allows the browser to use up to 80% of total disk space." "In incognito mode, Chrome reduces the amount of storage an origin can use to approximately 5% of the total disk space." |
| Firefox | best-effort the smaller of 10 % of disk and 10 GiB; persisted 50 % | MDN: "the maximum storage space an origin can use in best-effort mode is whichever is the smaller of: 10% of the total disk size where the profile of the user is stored. Or 10 GiB, which is the _group limit_ that Firefox applies to all origins that are part of the same site." "Origins for which persistent storage has been granted can store up to 50% of the total disk size, capped at 8 TiB, and are not subject to the group limit." |
| Safari (macOS 14, iOS 17 on) | ~60 % in a browser app, ~15 % in an app's web view; 80 % / 20 % overall | MDN: "For WebKit-based browser apps, each origin can store up to around 60% of total disk." "WebKit also enforces an overall quota that stored data across all origins cannot grow beyond 80% of disk size for browser apps, and 20% of disk size for non-browser apps that display web content." WebKit blog, "Updates to Storage Policy", 2023-08-10: "Origin might be excluded from eviction if it has active page at the time of eviction, or its storage is in persistent mode."; on `persist()`: "WebKit currently grants a request based on heuristics like whether the website is opened as a Home Screen Web App." |

**Eviction**, MDN: "Browsers use a Least Recently Used (LRU) policy to deal with this scenario. The data from the least
recently used origin is deleted." "This eviction mechanism only applies to origins that are not persistent and skips
over origins that have been granted data persistence by using `navigator.storage.persist()`." Safari, MDN: "If an
origin has no user interaction, such as click or tap, in the last seven days of browser use, its data created from
script will be deleted." (The repository's source trace, `cache-in-opfs.md` §4, finds 30 operating days as WebKit's
default and 7 for a flagged domain; not re-traced here.) **At the quota**, MDN: "Attempting to store more than an
origin's quota using IndexedDB, Cache, or OPFS, for example, fails with a `QuotaExceededError` exception." Gecko
refuses with `NS_ERROR_FILE_NO_DEVICE_SPACE` (`cache-in-opfs.md`, M3), which `cache.js` `full` also takes.

Sources fetched 2026-12-02: MDN *Storage quotas and eviction criteria* (last modified 2026-01-05); web.dev *Storage for
the web* (its Firefox "2GB" and Safari "about 1GB" lines are older than MDN's and WebKit's, and are not used); WebKit
blog 14403. Private windows (`cache-in-opfs.md` §5's table, by source): Chromium's OPFS in memory; Firefox's OPFS off,
so `getDirectory()` fails and `cache.js` opens in memory (by code: `seriesDir` rejected, `dir` null).

### 2 · What the code at the tip does (`8233112a7`)

* **Key**: `cacheOf(transport.wt_url, meta)`: the server's address (`https://host:port/`, `banner.rs`), one process a
  series, so one OPFS directory `coded/<address>/` a series server; the exact series has its own address and directory.
* **Identity**: frame count, digests (or the lossy parameters) and the source fingerprint; a different identity at open
  empties the directory (`seriesDir`). This is the only deletion of kept frames besides a frame failing its digest.
* **A refused write** (`store`): `QuotaExceededError` or Gecko's name sets `onDisk` false for that series' cache; that
  frame and every later one go to memory up to `MEMORY_BYTES` (256 MiB) **per open series**, then are not kept;
  `room()` turns finite so the keep-ahead stops (`downloader.js` 318). Any other error drops that frame only.
* **A file created before its write failed** stays as a 0-byte entry (`getFileHandle(..., {create: true})` precedes the
  write); the next open lists it, its read fails the digest check, it is removed and asked from the wire
  (`downloader.js` `read`). Harmless, measured below.
* **`persist()`**, **`estimate()`**: neither is called anywhere in `client/`.

### 3 · The cell (measured)

Headless Chromium 158.0.8127.36 (Playwright, a persistent profile closed and reopened between visits), the release's
`client/transport/cache.js` imported unchanged from a page on `http://127.0.0.1:8799`; quota forced to 40 000 000 B by
`Storage.overrideQuotaForOrigin` at each visit; series of 50 synthetic frames of 460 000 B (xorshift bytes, checked
byte for byte on read). Rows: `docs/queue/CACHE-INV-QUOTA/rows.jsonl`.

| visit | step | on disk after | memory | read back | note |
| --- | --- | --- | --- | --- | --- |
| 0 | none, no override | — | — | — | `estimate()` quota 10 737 418 240 (10 GiB), usage 0 |
| 1 | series A, address :4433 | 50 | 0 | 50 of 50 exact | usage 23.0 MB |
| 1 | series B, :4434 | 36 | 14 (from frame 36) | 50 of 50 exact | 38 files: 36 frames, the manifest, **one 0-byte frame**; usage 39.6 MB; `estimate().quota` still 10.78 GB |
| 2 | revisit A | 50 | — | 50 exact, 0 miss | |
| 2 | revisit B | 36 | — | 36 exact, 14 miss (wire) | the 0-byte file removed on read |
| 2 | series C, :4435, store full | 0 | 50 (from frame 0) | 50 of 50 exact | only its manifest (19 B) reached disk, plus one 0-byte frame |
| 3 | series D on A's address :4433 | 50 | 0 | 50 of 50 exact | identity differs: A's directory emptied and refilled |
| 3 | series C again | 0 | 49 | 49 exact, 1 miss | its 0-byte frame listed, refused on read, removed |

A non-persistent Playwright context (`incog.cjs`, no override) stored series A on disk the same (50 of 50) with the
same `estimate()`: it is not Chrome's incognito profile, so no incognito claim is made from it.

### 4 · What a reader's day costs (derived)

Per view at `dbts_b1`'s size (the largest fixture, `cache-plan.md` §11.2): the AV1 view 23.2 MB plus the exact series
~107 MB once the exact frames are all asked, ~130 MB; under `?delivery=level` the exact part is ~1.27 × (FIT-SWITCH-FIX).
A four-view study ~0.52 GB; with two priors ~1.56 GB. Studies a day is **not sourced here**: 20 and 50 are a band, not
a figure. Smaller systems (`dbts_a*`, `dbts_c*`) cost less; the ultrasound clips are a few MB each.

| store (128 GB phone) | limit | studies at 0.52 GB | days at 50 studies, no priors |
| --- | ---: | ---: | ---: |
| Firefox, best-effort | 10 GiB (10.7 GB) | ~20 | under one |
| Firefox, persisted | 64 GB | ~123 | ~2.5 |
| Chromium, Safari browser | ~77 GB | ~148 | ~3 |
| Safari, an app's web view | ~19 GB | ~37 | under one |

So with no eviction and series keys, any engine fills within days, after which new series keep nothing (§3, visit 2,
series C), while long-closed series hold the space: the opposite of what a reader wants. Free disk on a full phone
binds earlier, and no API reports it (`cache-in-opfs.md`: the quota "must not be a function of the available storage
space"). **Today** none of this happens: one directory per address, each its last series.

### 5 · Recommendation, and what would change it

* **This release**: as built. Its addresses are few; the store holds at most their last series (~130 MB each at
  `dbts_b1`), under every quota above, and a full store degrades to memory with exact frames (measured).
* **Later, once one address serves many series**: key by the series (with the address); evict the least recently
  opened series, only when a write is refused, never a series open in any tab (`cache-in-opfs.md`'s rule, reasoned
  there in full); retry the write once. Decide nothing by `estimate()` (§3: it reported 10.78 GB while 40 MB refused).
* **`persist()`**: the owner's call above.
* **A phone cell** (later): Chrome on Android and Safari on iOS filling to a forced or real limit, the same
  harness; what would change the rule is the origin cleared whole often (then `persist()` first) or the disk full
  before the quota (then a budget of our own).
