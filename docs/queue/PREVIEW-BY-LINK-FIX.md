state: done
started: 2026-12-06 17:11 UTC
heartbeat: 2026-12-06 17:16 UTC
by: JNuP78af
outputs: claude/preview-vs-preview 83c7fbe66 (§13 of docs/client/evidence/preview-vs-preview.md corrected in place, §13.6 amended; lab/resolution-preview/ceiling.py with the pixel basis; preview-run/ceiling.txt regenerated; docs/lines/client.md); nothing built, no PR, nothing merged
## Resume
Done 2026-12-06 17:16 UTC. Nothing to resume. PREVIEW-BY-LINK-FIX-REVIEW is next (a session that wrote none of PREVIEW-BY-LINK, its review or this fix).
## What changed, per finding
* **B1** (§13.3, §13.6). Sources fetched here, quoted verbatim: the WICG draft (sha256 `0e287090317b`, the same pin) gives `rtt`
  the same exclusion as `downlink` ("excluding connections made to private address space [[!RFC1918]]") and, for both, "In
  absence of recent bandwidth measurement data, the attribute value is determined by the properties of the underlying
  connection technology."; Chromium main `net/nqe/network_quality_estimator_util.h` (sha256 `32befffb5b9e`): "This includes
  localhost, hosts on private subnets, ..."; the `.cc` (sha256 `19e97721eac3`): `if (!ip_address.IsPubliclyRoutable()) {`, so
  `adb reverse`'s loopback is excluded too, not only RFC 1918. §13.6 amended (dated, before any run): `navigator.connection`
  recorded for description only; cellular out of this cell (needs a public-address host, the owner's question); branch (3)
  decides only on the metadata fetch's time, the one start reading that sees the cell's own session; `rtt` in a deployment is
  a later cell from a public-address host; `downlink` stays out (its cap). Predictions re-stated.
* **M1** (§13.1, §13.2, §13.3, §13.5). Both bases stated: ratio (the G 1 fill ratio) and pixel (the same absolute saving off V's
  G 8 decode, 1 - 111.7 / 207.1 = 0.461 on dbts_b1). `ceiling.py` computes both (`fill_factor`, *derived*); its old columns are
  unchanged byte for value. CLEAN viewable gain 344 (ratio) / 152 (pixel) ms; LTE V' 1.36 / 1.51; LOSS 2.19 / 2.60; *G*_R ~81 / ~98
  Mbit/s on the host. Matches the review's re-derivation (~150).
* **N1** LTE viewable gain "185, 174 (*viewable* a tie)". **N2** the phone's *d*_V 48 ms sourced (link-profiles.md §5,
  VIEW-FILL-PHONE-DIAGNOSIS, round 2, 32 loads), an upper bound (fill / 50, wire inside), so §7's 97 Mbit/s is a lower bound;
  at the faster pack only the ratio basis carries to a phone: ~175 Mbit/s (*derived*). **N3** `getStats` scoped to Chromium,
  Safari 26.4 noted (BCD, *source*), untested.
Not done: no mutant (no test added; the script is arithmetic, its sensitivity is the two bases' table).
## Result
1. B1 closed before any run: the phone cell's start readings can never see its laptop host (private Wi-Fi address or
   loopback, by the spec and by Chromium's code); branch (3) now decides on the page's own metadata-fetch time only.
2. M1: both bases stated; the one surviving gain at the faster pack is 152-344 ms (pixel to ratio, *derived*).
3. N1-N3 corrected; the phone's crossover sourced: at least 97 Mbit/s today, ~175 at the faster pack (*derived*).
4. Verdict unchanged (theory, this scope): no link rule; the view stays the first picture on phones.
5. Fixtures and limits: PREVIEW-RUN's three DBT volumes of one dataset (one about 2x a phone) and one clip; one 4-core cloud
   container, SwiftShader, headless Chromium 158, a userspace relay; the faster pack derived from a G 1 host measurement;
   the phone's d_V from one phone, one round, before the faster pack; no phone run.

For the owner, in plain words. The planned phone test wanted to read the browser's own guess of the connection speed at the
start of each load. Browsers deliberately leave home-network and local addresses out of that guess, and the test serves from a
laptop on your Wi-Fi, so the guess would never see the test's traffic. I rewrote the plan before anyone runs it: the guess is
still written down but decides nothing; the only start reading that counts is how long the page's own first small request
takes. Testing the browser's guess needs a server with a public address, which waits for your host. The "after the faster
decode" numbers are now given both ways; the half-size picture's only remaining edge is 0.15 to 0.34 s on one big volume on a
fast link, and on your phone it would need a link above about 175 Mbit/s. Nothing changes in the recommendation: keep the AV1
view as the first picture on phones.
