# `resend`: a last evaluation, for series of several GB

2027-01-02, RESEND-FINAL-EVALUATION. *Reading and arithmetic only:* nothing built or run, no browser, no phone, no lab
host. Client read at `claude/ordered-list-only` `5eef317407` (its client is unchanged since `27eebeff2a`, which
[`RESEND-HOW-OFTEN/page.md`](../RESEND-HOW-OFTEN/page.md) read, corrected and reviewed: the cases C1–C8 are its).
Labels: **read** (code), **sourced** (quoted, opened 2027-01-02), **derived** (arithmetic on what is cited), **theory**,
**not known**. No number here is measured. It does not recommend: the owner decides.

## 1 · The scenarios, in `docs/WIRE.md`

Written into WIRE.md §The list on `claude/ordered-list-only` (`c62644292a`, PR 1110): the "Why `resend`" bullet now
points to an eight-line table (case, what happened, how often), the five cases the page could remove marked *page*, and
one sentence for what the reader sees with no second copy (at least 3 s on that frame and a re-dial, never a missing
frame). Every line comes from RESEND-HOW-OFTEN's table, §1 and §3. The old bullet's "the memory window let it go" is
gone: by that page's §0 a frame the view let go is read from the coded copy and never named.

## 2 · Series of 1, 4 and 10 GB

No fixture of the repository is this size; "GB" here is **coded** bytes, what the wire carries (10⁹ B).

**What the page keeps (read).** The coded copy is a file a frame in OPFS. Where OPFS refuses, or once a write is
refused as full, the rest of the visit is kept in memory up to `MEMORY_BYTES` 268 435 456 B, first come, and nothing
after (`cache.js` l. 5, 31–35, 81). The view's decoded window is 256 MiB too, about **84 MB of coded frames** for a CT
at `ct_lidc`'s 3.2 decoded bytes a coded byte, about **7 MB** at `dbts_b1`'s view frames (derived, sizes as
RESEND-HOW-OFTEN §2(b) cites). **Nothing in the store is ever freed:** no eviction, no `navigator.storage.persist()`;
an earlier series' directory stays until the browser evicts the whole origin (`cache.js` l. 13, 104–115; grep of
`client/`). So every series read on the origin shares one quota, and once it is full, every later visit on it runs
as if it had no store.

**The browsers' limits (sourced, MDN "Storage quotas and eviction criteria", last modified 2026-01-05, opened
2027-01-02):**
* Chromium: "an origin can store up to 60% of the total disk size in both persistent and best-effort modes."
* Firefox: "the maximum storage space an origin can use in best-effort mode is whichever is the smaller of: 10% of the
  total disk size where the profile of the user is stored. Or 10 GiB, which is the *group limit*".
* WebKit: "For WebKit-based browser apps, each origin can store up to around 60% of total disk." "For other
  WebKit-based apps that embed web content, each origin can store up to around 15% of total disk."
* Eviction: "The data from the least recently used origin is deleted"; Safari "If an origin has no user interaction
  … in the last seven days of browser use, its data created from script will be deleted."
* Private windows, from RESEND-HOW-OFTEN §2(a) (sourced there 2027-01-01): Firefox and Safari private, every iOS
  private tab, no OPFS; Chromium Incognito, 5–6.7 % of RAM an origin (205–546 MiB on 4–8 GiB).

What a free disk allows is not in these quotes: the real limit on a phone is also its free space, **not known**.

**Per origin on a phone (derived):**

| disk | Firefox | Chromium, Safari | a WebKit web view |
| --- | --- | --- | --- |
| 64 GB | 6.4 GB | 38.4 GB | 9.6 GB |
| 128 GB | 10.7 GB (the 10 GiB cap) | 76.8 GB | 19.2 GB |
| 256 GB | 10.7 GB | 153.6 GB | 38.4 GB |

**How much of a series is not kept (derived):**

| series | no store: not kept | named in `resend` a pass back, less the view's ~84 MB | with a store |
| --- | --- | --- | --- |
| 1 GB | 731.6 MB (73 %) | ≥ 648 MB | 0 until the origin holds its quota; Firefox on 64 GB: 6 such series |
| 4 GB | 3.73 GB (93 %) | ≥ 3.65 GB | Firefox on 64 GB: 1 series, the 2nd keeps 2.4 GB + 0.27 GB |
| 10 GB | 9.73 GB (97 %) | ≥ 9.65 GB | Firefox on 64 GB: 6.67 GB kept, 3.3 GB (33 %) not; on 128 GB: 1 series |

So **C1 turns from never to routine**: with no store, or after the origin's quota is filled by earlier series, every pass
back over a several-GB series past the view's window names most of the series in `resend`. How many readers are in a
private window, or reach their quota: **not known**. The other cases (C2–C8) do not scale with the series: each is
one frame, or a decoder's two, an event (RESEND-HOW-OFTEN §2(c)).

**An action (the owner's rule: a problem found gets its action the same day):** a store that never frees a series is a
defect the reader pays for in bytes and waits on every series after the quota. Appended as STORE-FREES-OLD-SERIES and
its review in `docs/queue-list-2026-12-30.md`.

## 3 · The alternatives, at those frequencies

Per pass back over a series not kept, a reader with no store (the routine case above); the rare cases pay the same
once an event. Code counts are lines naming `resend` or `hadHere` outside tests (grep; read).

| way | reader's cost a pass back | bytes a byte needed | code, page / server | state in the server |
| --- | --- | --- | --- | --- |
| `resend` (today) | none beyond the frames' own time | 1.00× | 9 in `downloader.js`, 5 in the wasm session / 11 (`newest_list.rs`, `server.rs`) | a bit a frame, which it has anyway; `resend` only clears it |
| a new connection (LIST-NEVER-TWICE §5 **B**) | 0.15–0.87 s a re-dial (derived there: c725q, r40, r150; not timed) | 1.00× + ≤ W + S under way sent again; W 4 MiB: ≤ 1.006× on a 648 MB pass | less the above; a re-dial when a frame had here is wanted | the same bit |
| the server's mark dropped for frames acknowledged long ago | none, once the age passes (theory) | 1.00×; twice only for a frame listed in flight and past the age (theory, rare) | less the above / an age a frame, the ack read per stream; the WebSocket has no per-frame ack (theory) | a time a frame (20–40 KB at 5 000 frames, derived) |
| no second copy | ≥ 3 s stall, then a re-dial, each pass back (read: `stallMs`) | as a new connection | less the above | the same bit |

A re-dial's count is one a *reversal past the view's window*, not one a frame (RESEND-HOW-OFTEN §4, derived): a reader
who rocks back and forth over more than ~84 MB of a CT pays it at each turn.

## 4 · What would make the answer change

The field earns its keep only through C1 on large series; everything else is rare or removable by the page (§3 of
RESEND-HOW-OFTEN). If the store frees old series and the readers with no store are few, C1 falls back to private windows
alone, and a new connection's 0.15–0.87 s, once a reversal and only there, costs little against a field on the wire. If
readers often have no store (the iPhone's private tabs, in-app web views) and read several-GB series back and forth, a
re-dial at every turn is a visible wait and `resend` is the cheaper way. What decides it: the two report fields
RESEND-HOW-OFTEN §5 proposes (`resent`, `store`) and the real coded size of the series our readers open; neither is
known today. A re-dial made near free (0-RTT, a warm path) would also tip it towards no field.

## Fixtures and limits

No run. No repository series is 1 GB coded: 1, 4, 10 GB are sizes, not fixtures. Decoded-to-coded ratios are two
fixtures' (`ct_lidc`, `dbts_b1` view). Browser limits are MDN's, opened 2027-01-02, not the vendors' source; free disk
space is not counted. The new-connection costs are LIST-NEVER-TWICE's arithmetic; the server's-mark-dropped way is
theory, not designed or built.

## For the owner

`resend` is needed when this connection already brought a frame and the page has lost every copy of it. With our test
series that almost never happens. With series of several GB it becomes normal for readers without a disk store, which
means private windows in Firefox and Safari and any iPhone private tab. It also becomes normal for every reader once
earlier series have filled the browser's quota, because the page never deletes an old series. That bug is now a fix row
of its own. In those cases each scroll back over the series needs most of it again. `resend` gets it back with no wait
and no extra bytes. A new connection costs about a fifth of a second to nearly a second at each turn back. Sending nothing
costs at least 3 s. Nobody knows today how many readers are in those cases: the two report fields would tell you.
