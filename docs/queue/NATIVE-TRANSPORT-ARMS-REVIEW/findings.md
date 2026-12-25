# NATIVE-TRANSPORT-ARMS-REVIEW: findings

Blind review (session `6YKp47rr`; the work's `dKpJ7aNk`), 2026-12-25, of `claude/native-transport-arms` at `106bdd98c`
(draft PR 900 into `claude/release-v0`), `docs/transport/evidence/native-transport-arms.md`. Not merged.

## What holds

* **Protocol before rows.** `209ff169a` (17:04), amended `2834f9e0b` (17:38) and `c373b0d79` (18:22:59, the BR metric,
  informing only); counted run 51828616413 created 18:23:03 at `c0fd18e78`. Nothing under `lab/native-arms`, `run.mjs`,
  `checks.mjs`, `server/` or `.github/` changed from the mutants' commit `2834f9e0b` to the counted one.
* **Recomputed.** `summary.py --ref NQ` and `summary.py` (WT reference) over the committed counted rows, in a scratch
  directory: `summary.md`, `aa/` and `aa-wt/` byte-identical. Every cell of §11's table read against `summary.md` (see m1).
  Absolute J medians from the rows (measured): NQ 1.79–1.88 s at 40 ms, 2.79–3.70 s at 150 ms; NH3 0.98–1.37 s; NH2
  0.95–1.22 s; NQS 1.08–1.15 s and 1.92–2.04 s, so "half (`c150`) to seven eighths (`c40`)" holds (0.51, 0.88).
* **The counted rows carry each check's property directly** (read here from every row): `tcpCongestion` `bbr` on 638 of
  640 NH2 and NWS visits (the two others are the two `VOID`, nothing read); the banner's `congestion=bbr` (and
  `lab_get=` for NH3) on all 1 280 QUIC visits; every delivered frame `exact` on all 1 920 native visits; frame 40 before
  every owed fill frame but one on 479 of 480 NQS, NH3 and NH2 jumps (the other a `TIMEOUT` with no ask). So the
  verdict, C on every lossy form, stands on these rows.
* **Merged onto `claude/release-v0` `f238db911`** in a scratch tree: no conflict; line docs within 12 288 bytes;
  `scripts/comment_budget.sh` ok. The `server/` change is the ported `lab-get` path behind its cargo feature, off in the
  default build, with a test of each.

## Each control arm at its best (the brief's own check)

None is a straw man; no setting found lacking that would move a verdict.

* **NQ**: the product's client windows (6 MB a stream, 15 MB a connection, as `client/native`), the server's defaults.
* **NH3**: the same quinn windows; the server's own `bbr` through `TransportTuning` (`lab_get.rs` `spawn`); a jump drops
  the request stream (quinn stops an unfinished receive stream on drop); the rest re-asked on frame 40's last byte, as the
  browser's H3. What it is not: Cronet, HttpEngine or URLSession (named in §3 and §9).
* **NH2**: TLS 1.3, `TCP_NODELAY`, the stream window 6 MB and the connection window 15 MB. §5 says Chromium's HTTP/2
  windows were *not read*; read here, they are the same (m3). nginx `tcp_nodelay on`, the kernel's `bbr`,
  `tcp_notsent_lowat` 16384 in the server's namespace (in every row's `tcpSettings`), `RST_STREAM` at a jump. It lacks
  only the server's own controller: the release's server has no HTTP/2 path, and the quinn-overflow confound is named.
* **NWS**: the product's WebSocket fallback as it ships; tungstenite's defaults (a 64 MiB message limit above the 2.1 MB
  envelopes), `TCP_NODELAY`, the same sysctls. Its slower jump is the wire's lack of a cancel, not a setting; a socket
  closed and redialled at a jump would be another wire.
* *Theory, inherent, not a lack*: F counts the dial, so TCP+TLS 1.3 pays one round trip more than QUIC: ≤ 1 % of F
  (0.15 s of 15 s), under the 2–13 % the TCP arms trail by.

## Blockers

**B1. The release's deploy image does not build with this branch.** PR 900's `deploy` job fails (run 51838903357, job
160264861666): `error: failed to load manifest for workspace member /src/lab/native-arms ... failed to read
/src/lab/native-arms/Cargo.toml`. The branch adds `lab/native-arms` to the workspace's `members` (`Cargo.toml`) but
`deploy/Containerfile` copies each lab member by hand (`lab/cc-classify`, `lab/noise-ingest`, `lab/http3-get`) and not
this one. Merged, it breaks `claude/release-v0`'s image (its own `deploy` is green at `f238db911`). The result's "CI's
gate did not run on PR 900" is also wrong: the gate's four jobs are green on `106bdd98c`; only `deploy` is red.

**B2. §11's *Interventions* says more than the mutant run showed.** "`cubic` check 1 on NH2 and NWS ... `ask-after-fill`
check 4 on NQS, NH3 and NH2, `digest` check 5 on the five native arms". `run.mjs` (lines 317–319) passes a mutant when
*any* visit fires, and a check 4 or 5 stop ends the run; the job logs of run 51823178945 show:

* `ask-after-fill`: one visit, NQS (`check 4: frame 40 landed after frame 6, ..., 15`); NH3 and NH2 never ran.
* `digest`: one visit, NQ (`check 5: frame 0 false`); NQS, NH3, NH2 and NWS never ran.
* `cubic` (artifact 17862943664, rows read): both visits wrote `tcp_congestion_control` `cubic` and both timed out at
  180 s; `tcpCongestion` is `[]` on both, the sockets gone before `ss` read them. NWS was `VOID` for `the server's sockets
  ran nothing read`, NH2 not `VOID` at all (failed, so exempt in `checks.mjs` line 156). Check 1's TCP read was never
  shown catching a controller that is not `bbr`. *Derived*: cubic at 3 % loss and 150–250 ms carries about
  1448 B / RTT × 1.22/√0.03 ≈ 0.3–0.5 Mbit/s, so `b3-150`'s 34 MB takes 500–800 s, past any visit limit.

Scope: the counted verdict is not moved (the rows show the properties, above). What is false is the claim that each
check was shown working on each arm (CLAUDE.md §Measurement, "Mutate every new test"). The mutant rows are also only an
artifact, not committed (§Rules of this file, *CI machines*).

## Minors

* **m1.** §11's table says "run 1 / run 2" but about a dozen cells are low/high: J `r3-40` NH3 (0.54/0.52), NH2
  (0.60/0.52), NWS (0.95/0.94), NQS (0.61/0.59); J `r1-40` NH3, NH2, NWS (0.963/0.945), NQS (0.63/0.59); G `r1-40` NH2
  (1.18/1.15), NWS (1.14/1.12); J `c150` NQS (0.73/0.71); F `b1-150` NWS (1.09/1.08). G `c40` NWS is 1.184/1.187, not
  "1.19". Either order the cells by run or say "low/high".
* **m2.** §3 sends the HttpEngine `setDefaultNetworkMigration` and Cronet quotes to `connection-migration.md`; they are in
  `migration-mechanics.md`. The WWDC22 "Using connection migration eliminates those stalls." is in
  `apple-network-change.md`, not `connection-migration.md`.
* **m3.** §5 NH2, "*not read*: Chromium's HTTP/2 windows". Chromium `net/http/http_network_session.cc`, tag
  `158.0.8127.88` (read 2026-12-25): "// The maximum receive window sizes for HTTP/2 sessions and streams." /
  "const int32_t kSpdySessionMaxRecvWindowSize = 15 * 1024 * 1024;  // 15 MB" / "const int32_t
  kSpdyStreamMaxRecvWindowSize = 6 * 1024 * 1024;    //  6 MB", the stream one sent as `SETTINGS_INITIAL_WINDOW_SIZE`.
  NH2's windows are Chromium's own HTTP/2 ones; say so.
* **m4.** `docs/lines/transport.md` names a queue row ("row NATIVE-TRANSPORT-ARMS-CHANGE"); CLAUDE.md §Names keeps
  row names out of `docs/`. Name the owed run by what it measures.
* NH2's server CPU is not counted (nginx under a wrapper); §11 says so and CPU only informs: nothing to do.

## Ends

Fix rows: NATIVE-TRANSPORT-ARMS-FIX (B1, B2, m1–m4) and NATIVE-TRANSPORT-ARMS-FIX-REVIEW, appended to
`docs/queue-measure-2026-12-22.md`. Not ready to merge.
