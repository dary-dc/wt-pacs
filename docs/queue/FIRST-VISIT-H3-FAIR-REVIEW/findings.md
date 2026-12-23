# FIRST-VISIT-H3-FAIR-REVIEW: findings (2026-12-23)

Blind review (§Reviews, `queue-measure-2026-12-22.md`) of `claude/first-visit-h3-fair` at `c061fe6f8`, draft PR 700 into
`claude/first-visit-round-trips`, against FIRST-VISIT-H3-FAIR's brief and plan. The reviewer wrote none of the work.

## Checks

| check | how | outcome |
| --- | --- | --- |
| page pushed before the first counted visit | GitHub's activity API for the branch: rig `ea9e2faf7` pushed 02:10:25, protocol `2ea890107` 02:11:08, `9eb0a2e65` 02:11:15, rows `2bbbd8b48` 02:18:35 UTC | **holds** on push order; the rows carry no wall clock (m3) |
| rows what the page says | `lab/page-open/rows/first-visit-tun-2026-12-23.json`: 83 rows + 1 VOID = 84; 4 arms × 3 delays × 7 rounds; `h3-record` 40 ms round 1 the VOID; document protocol h2 42, h3 41, each arm its own | **holds** |
| seeded order | `lab/order.mjs` `order()` for the four arms, rounds 0–6, against each round's row sequence and `prev` | **holds**, the Williams order |
| misses | `run-tun-2026-12-23.err.txt`: 84 tallies, every one `lost 0 overflowed 0 … unread 0 0`, one VOID line | **holds** |
| every headline recomputed | own script (median per delay, least squares over 40/80/160 ms; paired same-round differences) | **all match**: slopes (tls, page, config, session, frame) per arm to 0.01–0.02; −1.01/−1.06/−1.08, −1.03/−0.51/−0.54; preload cost 2.04 (HTTP/2) and 1.50 (HTTP/3); paired medians and wins 6/6, 7/7, 7/7 and 5/7, 7/7, 7/7 |
| the pre-registered decision | "wins": slope past −0.75 and ≥ 6 paired wins at every delay; `h3-record` − `today` −1.06/−1.08, 6/6 (one VOID), 7/7, 7/7 | row (1) met: **take**, as the page says |
| each arm at its best | `run.mjs` diff read: both arms on one relay, one queue, the release image's nginx 1.29.8 with one site per name, CUBIC on nginx's TCP (Linux's default), nginx's QUIC its own; the page per arm identical but for the one WASM preload line; the transport on its own port in every arm | no arm held below its best found; the browser's TCP on BBR sends only requests (disclosed) |
| claim inside the fixtures | verdict scoped to the TUN plane at 20 Mbit, no loss, the downloader page, one container; reader's gain not claimed | **holds**, but m1 |
| nothing outside the brief | diff stat: `lab/page-open/run.mjs`, its README, the rows, the evidence page and its two files, `docs/transport/design.md` (its line), `docs/ARCHITECTURE.md`, `docs/lines/transport.md` | **holds**; the held diff is not applied |
| code | `node --check lab/page-open/run.mjs` ok; `scripts/comment_budget.sh` ok; no test added, so no mutant | — |
| gate | `scripts/gate.sh --quick --no-browser` stops at its prerequisite: `client/transport/wasm/pkg/transport_wasm_bg.wasm` missing (needs wasm-pack, not installed by rule), as the row's own run did; `gate.log` beside this file | not run past it here |
| line-doc size, merged tree | the merge onto `claude/first-visit-round-trips` is a fast-forward; `docs/lines/transport.md` 12 288 B (at the limit) | ok; `release.md` m4 |

Not done: a rerun of the 84 visits (§Reviews asks for recomputation; a container's times would only be compared between its own arms).

## Findings

No blocker.

* **m1 (wording).** "About half a round trip … on the page without that preload, which is the product viewer's shape": the
  slope −0.54 rests on 160 ms; the paired medians are 8, 14, 67 ms, i.e. 0.20, 0.17, 0.42 round trips at 40, 80, 160 ms
  (**derived** from the rows), and the pair misses the pre-registered "wins" (5/7 at 40 ms). Nor is the downloader without
  its WASM preload the viewer's shape: `client/viewer/index.html` preloads the WASM manifest and ten modules. The owner's
  paragraph's "closer to half a round trip" overstates the gain at 40–80 ms. The decision (take) is unaffected, since no arm
  lost at any delay; FIRST-VISIT-H3-VIEWER measures the viewer. Say "under a fifth of a round trip at 40–80 ms, two fifths at
  160 ms" and drop "the viewer's shape".
* **m2 (wording).** Single-round figures given unlabelled, as if typical: `clock.js` "asked at 847 ms, lands at 1 333" and
  "679 → 1 165", and the config's "666 → 827, then 1 336 → 1 499" are round 0's (the medians: 847 → 1 330, 685 → 1 171;
  666 → 827, 1 334 → 1 497). Label them round 0 or give the medians; nothing moves.
* **m3 (protocol record).** The rows and the report carry no wall clock, so "pushed before the first counted visit" rests on
  push times alone (above, consistent with ~5 s a visit). The status file's Resume says "counted run started ~02:55 UTC" in a
  line written at 02:13: a slip, not evidence. A start time in the run's report would close it for later runs.
* **m4 (inherited).** `docs/lines/release.md` is 12 676 B, over 12 288, on `claude/first-visit-round-trips` and so on any
  merged tree; this row does not touch it, and `claude/release-v0`'s is 11 702 B: it clears when the base takes release-v0.

Minors are wording or inherited: no fix row for them alone (§Rules of this file, 2026-12-23).

## Verdict

**Ready to merge: `claude/first-visit-h3-fair`, `c061fe6f8`** (into `claude/first-visit-round-trips`; not merged).

## For the owner, in plain words

The re-run is sound: its plan was published before it counted anything, every number on its page comes back the same
from its raw rows, and the test bench treated ordinary HTTPS and HTTP/3 alike this time. Its advice to turn on HTTP/3 for
the page, with the DNS record, follows from the rule it set itself beforehand: on its test page HTTP/3 got the picture
connection going about one round trip sooner, every time. The one thing to read with care is the size of the gain on the
real viewer: on the version of the test page closest to it, the gain was small at ordinary delays (8 to 14 ms) and larger
only at the longest (67 ms). The queued viewer test will say what a reader gets; HTTP/3 never came out slower.
