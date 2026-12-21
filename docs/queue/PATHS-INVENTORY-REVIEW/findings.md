# PATHS-INVENTORY-REVIEW: findings, 2026-12-21

Reviewed: `docs/paths-inventory.md` on `claude/paths-inventory` `d4f389a3e` (PR 595) against `claude/release-v0` `aa8e4958e`, which
is both the page's stated base and the release's tip at this review. **Blind.** A sweep of `client/`, `server/`, `common/` and
`deploy/` came first (client by this session; server+common and deploy each by a subagent that did not read the page). Every row
was then re-read in the code, and each "decided" was traced to its quoted source on `claude/work-ledger`. A reading by text search
only: nothing was built, run or timed, and no fixture is involved.

**Verdict: no blocker.** One major finding (M1), five minors (m1 to m5) and two nits. Not merged (by the brief).

## Major

**M1. The short list proposes deleting `recycleAtBytes`, which the owner decided to keep.** Item 6 says "**C10's three keys**,
already removed on `claude/delete-lab-hooks`". Row C10 names those three as `startOnNeed`, `recycleAtBytes` and `readMin`.
`claude/delete-lab-hooks` `b8e35c57b` really does remove all three: `client/transport/consumer.js` there has no `recycleAtBytes`, and
its `lab-hooks.md` keeps deletions 1, 2, 3 and 6a, where 2 is `recycleAtBytes`. That branch dates from 2026-12-06. The owner's word
came after it, on 2026-12-09 (`docs/queue-client-2026-12-09.md` line 14, verbatim): "(2) `recycleAtBytes` kept: nothing to do".
The page itself marks `recycleAtBytes` decided, both in C10 and under *Not proposed*, so it contradicts its own short list. The
brief asks that the owner's keeps be marked decided, not offered as candidates. Settling item 6 as written would merge a deletion
the owner refused. **Fix:** item 6 names two keys (`startOnNeed`, `readMin`), and says that settling it means taking those two
deletions from that branch and leaving its `recycleAtBytes` deletion out. Row C10 says the same.

## Minor

**m1. C12 says "no user sets it"; eight `lab/` files set `?view=`.** Six of them set `?view=worker` on their links:
`lab/ranked-deep-cause/run.mjs:128`, `lab/asks-first/run.mjs:109`, `lab/window-v0/jump.mjs`, `lab/read-ahead/run.mjs` and
`lab/av1/delivery/total-time/run.mjs`, plus that directory's README and its two `verdict.txt` files. Two others,
`lab/proposals/r5_cells.mjs:108` and `lab/proposals/link_cells.mjs:89`, still send `?view=page`, which the tip refuses
(`client/viewer/viewer.js:273`). So the refusal does have callers. Removing it would leave the `worker` links harmless but make
`page` succeed silently, and those two lab scripts are stale either way. The row's "decides it" should name them.

**m2. D8 lists `VISIT_REPORTS` as "lab and gate switches"; it is the owner's decided deployment switch.** The owner's word,
2026-12-18 (`docs/lines/coordination.md` line 112, verbatim): "a user's yes is the only switch the client's telemetry has, and a
deployment that wants none shows no option". `VISIT_REPORTS=0` is that switch. Under it `deploy/nginx/entrypoint.sh` installs no
receiver (`deploy/entrypoint_test.sh:22`), so `offered()` in `client/viewer/telemetry.js:73` returns false and the page shows no
option. It should be marked **decided**, with that source.

**m3. "Off the product build" is not true of every lab lever's code.** S6, S7 and S8 say the levers sit off the product build. The
flags do, but some fields and the branches that read them compile into the default build:
- `Link::Quic { stall_left, cwnd_ahead }` (`server/src/transport/link.rs:23-26`) has no `cfg`.
- So do `TransportTuning.reply_repeated_initial` and `.segmentation_offload` (`server/src/transport/tuning.rs:80-86`, `#[arg(skip)]`).
- So does `Sessions`' `advise_tile_names`, `stall`, `cwnd_follows` and `fill_resumes` (the server sweep; not re-read line by line here).

Two consequences. Removing an unused lever (short-list item 3) also deletes product-build lines. And `--reply-repeated-initial`
and `--segmentation-offload` each have two ways in: the lab flag and the hidden tuning field that the tests set directly
(`tuning.rs:199,216`; `server.rs:2295,2307`).

**m4. Places the page does not list**, all at `aa8e4958e`:
- `--allow-origin` (`server/src/transport/origin.rs:7`, `Origins::{SameHost, Listed}`; default SameHost). Its users are
  `scripts/demo-pair.sh:36`, `lab/origin/probe.cjs:14` and a test.
- The listening-address fallback (`server.rs:279-283`): dual-stack `[::]` first, then `0.0.0.0`. No caller chooses it; it depends
  on the host.
- `?overlay=1` and `?strip=1` (`client/viewer/viewer.js:31,33,387`; `client/viewer/strip.js`): diagnostic views inside the
  product page. Their lab users are `lab/net-client/exact.mjs:49`, `lab/proposals/*` and `lab/viewer/check-page.js:42`.
- `deploy/check_equivalence.sh --cert`: no caller found. The gate runs the image mode and `--local`.
- `.github/workflows/image.yml:87`'s `:sha-stats` tag, "for a host whose deploy.sh predates `-dev`": no user found.
  (`.github/` is outside the brief's four trees, but it decides what ships.)
- `WS_URL`'s default differs: `wss://127.0.0.1/` in `deploy/compose.yml:20`, empty in `deploy/server-start.sh:6`.
- `deploy/host-setup.sh:20-40`'s firewall: ufw, iptables, or nothing. This is host adaptation, probably not a candidate; listed so
  the page can say why it is left out.

The page says what it excludes (single values, which belong to `defaults.md`). On that ground the lab-only transport flags
(`--initial-window-bytes`, `--initial-rtt-ms`, the keep-alive and idle timeouts, `--send-window-bytes`, the admission limits) are
rightly left out.

**m5. X1 leaves two things out.**
- The nginx comment's second clause is stale too: "losing these degrades the client silently rather than failing". At the tip,
  losing isolation fails loudly at `configOf`'s guard (`client/transport/consumer.js:243`).
- `performance.measureUserAgentSpecificMemory`, which the lab's memory pages call (`lab/av1/decode/memory/page.js`,
  `lab/downloader-cost/page.js`), is offered only to cross-origin isolated pages (*theory*, from the API's definition; not
  re-fetched here). Dropping isolation would therefore also end the lab's in-browser memory measure. That bears on C9's
  memory-against-fill-cost choice, which X1 names as its decider.

## Nits

- n1. The defaults at S2 are right at the tip (`tuning.rs:16`, `#[default] Bbr`). Two `lab/av1/delivery/*/run.mjs` scripts
  (lines 316 and 367) still take `cubic`/`cubic-restart` as the server's default when its banner names none. That is a stale lab
  reading, worth a line under *Found on the way*.
- n2. D9's "no override found in CI or the deploy" is right as scoped, but `lab/scripts/stop_timing.sh:5` does override
  `MEMLOCK` and `NOFILE`.

## Checked and right

- **Client:** C1 to C11 and C13 to C15 re-read and right, apart from M1 in C10. C8's sources (`raf`, `channel`, `wait`, `posted`)
  have no caller outside `client/view/clock.test.mjs`; `timeout` is the only one used (`view.js:162`, `lab/viewer/levers.js:83`).
  C14's `wireBuffers: 0` is the contract's alone (`ring.ts`; `downloader.js:816` always sets the ring).
- **Server:** S1 to S5 and S9 to S11 right. `bbr-bound` (261 lines) and `--hold-sessions`, `--reply-repeated-initial` and
  `--fill-resumes-after-asks` each have no user outside tests, found by both sweeps. `--opening-ask` is only ever passed bare.
- **Deploy:** D1 to D7 and D10 right. `Containerfile.prebuilt` and `build-arm64.sh` are built by nothing. `CLIENT=wasm` is set
  only by `gate.yml:182`.
- **X1's core claim** holds. The product cine uses `timeout`. A `SharedArrayBuffer` appears only under `pixels: "shared"`, in the
  `wait` clock, and in check and contract pages. The shipped dav1d and OpenJPH builds have no `-pthread` (`inside.sh`). The nginx
  comment and `client/README.md:606` state the stale reason. The page has no cross-origin subresource; its only external URLs
  are two plain links.
- **The four stale doc lines** are all confirmed: `client/README.md:558`, `docs/transport/design.md:50`,
  `docs/client/design.md:39` and `docs/CLIENTS.md:116`.
- **Every "decided" traces to its verbatim source:**
  - C1, `CLIENTS.md` (10-16) and `coordination.md:359` (12-11).
  - C4, `IMAGES-DEV-PROD.md`.
  - C6, `queue-2026-11-30.md:134`, under Amendment 3.
  - C7 and `recycleAtBytes`, `queue-client-2026-12-09.md:14,19`.
  - C15, `queue-client-2026-11-14.md:647`.
  - S4, `queue-client-2026-12-09.md:15`.
  - D5, `coordination.md:359`.
- **Standing keeps:** no other owner keep in `coordination.md` §How the coordinator works is missing, apart from m2's.

**Limits.** Text search of one tree at one commit, like the page's own. A switch reached by a computed name would be missed by
both. The `Sessions` fields in m3 come from the subagent's sweep and were not re-read here. No line count was re-measured.

## In plain words

The inventory is sound. Its rows match the code, and its owner decisions are quoted correctly. One mistake matters: its short list
offers to delete `recycleAtBytes`, a downloader setting the owner said on 12-09 to keep. That item should name two keys, not three.
Beyond that, one row says nobody uses a URL setting that eight lab files use, the report-collection switch should be marked as the
owner's decision, and a handful of small switches are missing.
