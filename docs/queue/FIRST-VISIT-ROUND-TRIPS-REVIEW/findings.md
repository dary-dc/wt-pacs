# FIRST-VISIT-ROUND-TRIPS-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-23, of `claude/first-visit-round-trips` at `faf356631`
(draft PR 698 into `claude/release-v0`), by §Reviews of `docs/queue-measure-2026-12-22.md`. Not merged.

## What was checked, and how

* **Pre-registered before the first counted visit: consistent, not provable from the rows.** The page and the rig were
  committed at `c787b01ad` (01:48:55 UTC); `lab/` did not change after it except the rows and the README, and the page's
  text above `## Results` is identical at `c787b01ad` and `faf356631` (diff: the heading line only). The rows carry no
  wall-clock time. The ledger's clock-stamped beats say "Counted run started 01:5x" at 01:49:02 and the rows were committed
  at 01:57:54. **Derived:** the run's lower bound is ≈ 4.5 min (the 113 kept visits' `frame` sum to 211 s, plus 13 VOID
  visits and ≈ 0.25 s per Chromium launch, timed here), which fits inside 01:49–01:58.
* **The rows are what the page says:** 113 rows = 126 − 13 VOID (the `.err.txt` lists 13); six arms; 40/80/160 ms; rounds
  0–6; documents h2 on the three HTTP/2 arms and h3 on the three record arms, as the table says.
* **Every number recomputed** by `recompute.py` (mine; output `recompute.txt`): every slope in the results table matches to
  the hundredth with the rig's upper median; with the true median only `today+wt-443`'s `frame` moves (15.59 → 15.44).
  Every "won" count matches but one (m1).
* **Sources:** all five quotes found verbatim at their URLs (socket(7), ngx_http_v3_module, nginx QUIC, RFC 9460 §9.1 and
  §7.2), fetched 2026-12-23.
* **The rig change** (`run.mjs`, `stub_dns.py`, `link_impair.py`) read: the arms share one relay type and delay; the
  transport on 443 drops only nginx's UDP 443 relay, as its deploy would; no arm-specific timing. Not rerun: the
  counted cell needs the image's rootfs unpacked by digest and the series-server built; nothing here contradicts the rows.
* **Merged in a scratch tree onto `claude/release-v0`** (its tip `d38be878b`), no conflict; `comment_budget.sh` ok;
  `check_personal_paths.sh` ok; the line-doc size step and `check_links.py` below (m6). The full gate was not run here.

## Blockers

None.

## Minors

* **m1.** Prediction 2's "won 6/6, 5/5, 6/7 by delay": at 160 ms `today`'s round 6 is VOID, so the paired count is 6/6.
* **m2.** Prediction 5 at 160 ms: the pre-registered refutation is "beating `today` in fewer than 6 of 7 rounds at any
  delay"; with VOIDs not rerun it beat `today` in 3 rounds of 7. The page says so ("cannot be met there") but the verdict
  and the Result state the saving without the delay's scope; "at 40 and 80 ms, 3 of 3 paired at 160" belongs there.
  The arm took 4 of the 13 VOIDs (4/21 against 9/105; hypergeometric P(≥4) = 0.15, **derived**: not evidence of a bias).
* **m3.** The round trip the transport on 443 saves is one stub-resolver query (the `_4433._https.<host>` HTTPS lookup)
  priced at the link's round trip; a real resolver's distance differs, and the saving needs a Chromium that issues HTTPS
  queries. The owner's paragraph's "one network round trip" is the rig's. S40's `dns-prefetch` hint (one line in the page,
  −1.0 on the dial, `docs/ARCHITECTURE.md` §The static plane) saves the same lookup with no publish-port change; the
  page names it, but the Result calls `deploy-udp-443.diff` "recommended" on round trips. For FIRST-VISIT-443-BUILD:
  on round trips alone the hint is the simpler form; the port's case is reach.
* **m4.** "Its directives … offer no control of either": ngx_http_v3_module lists `http3_stream_buffer_size` ("Sets the
  size of the buffer used for reading and writing of the QUIC streams", default 64k), untried; it may bear on how much of
  the WASM stream is queued ahead of `clock.js`, so the h3 arms may not be at their best (**theory**). The exploratory
  quic-go rows show both causes: the WASM lands in 3 round trips there against 4 on nginx (160 ms: 508 → 993 against
  511 → 1156) and `clock.js` interleaves. The diff is held and FIRST-VISIT-H3-FAIR re-ran the arm; the lever is unread there.
* **m5.** The rows file carries no start time; pre-registration rests on the ledger's beats. A start stamp in the rows
  would make it checkable from the rows alone.
* **m6.** On the scratch merge, `docs/lines/transport.md` is 12 702 bytes, over the gate's 12 288 (`claude/release-v0`'s
  is 12 279); and `check_links.py` gains one unresolved path, `docs/queue/UDP-PORT-REACH-FIX.md` (a ledger file, line 136
  of the page). `claude/release-v0` already fails `check_links.py` on three links of its own.
* **m7.** `deploy-udp-443.diff` adds `WT_PORT` without `deploy/README.md` (its variables, and §Check's `$DOMAIN:4433`);
  FIRST-VISIT-443-BUILD's brief already asks for the README.

## Verdict

No blocker. The measurement's direction and size hold on its rows, inside its fixtures (one container, loopback, no loss,
a fixed-delay stub resolver, a TCP plane without slow start, the downloader page). Ready to merge:
`claude/first-visit-round-trips`, `faf356631` (not merged here, as the row says).
