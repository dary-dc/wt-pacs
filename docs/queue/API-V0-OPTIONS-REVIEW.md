state: done
started: 2026-12-06 12:47 UTC
heartbeat: 2026-12-06 12:49 UTC
by: d8YhHYyo
outputs: findings here; claude/api-v0 cb69efacd (B1 corrected on docs/design/api-v0.md, labelled) and a35f4beec (docs/lines/client.md); nothing merged, no PR
## Resume
Done 2026-12-06 12:49 UTC. Nothing owed. B1 corrected on the page; M1, M2 and N1-N3 left for the owner's reading (none moves a recommendation).

## Result

Read blind (this session wrote none of the page): `claude/api-v0:docs/design/api-v0.md` at `cceb0ea5f`, every *read* claim against
`claude/release-2026-12-07` `972b5fe3b` (grep and reading of `client/transport/{downloader,consumer}.js`, `client/view/*`,
`client/viewer/*`, `deploy/check_equivalence.sh`, `Cargo.toml`, `docs/ARCHITECTURE.md`), every number against its status file or page.
Nothing run, nothing timed; every finding below is **read** from code or a document at the named commit.

**Checks that hold.** D1: 12 kinds in and 12 out (`downloader.js` `command`, `toConsumer`; `decode`/`init` go to decoders); the product
never sends `fill` or `cancel` (`view.js:72`, `view-worker.js:84` pass `fill: undefined`); `cancel` is the only bump of
`generation` (`downloader.js:936`); `DownloaderClient`'s nine methods; the own-Worker path (`consumer.js` constructor). D3: `cfg`'s
five defaults, `start` copies every defined key (`downloader.js:775`), 22 `cfg.` keys read, `startOf`'s keys, `refuseUnstartable`'s three
checks, `?opts` refused where `/lab/` is not served (`head.js:12`; `/lab/viewer/levers.js` in `check_equivalence.sh`'s HIDDEN). D4: the
clean-link table matches `lab/exact-race/README.md` at `6941f78f6` (first during -39 to -50 %, second during -50 to +2 % with four rule
failures, first at rest -5 to -37 %); the loss row matches EXACT-RACE-LOSS (+28/+32, +61/+43, +41/+39 %, up to +116 %). D3's one-mode and
ask-bound quotes match `one-mode.md` (`6de386331`) and ASK-BOUND's status (x0.15-0.47). D5: `client/native` in `default-members`,
`NATIVE_ALPN` `wt-pacs/1`; PR 496's gate `--quick` and handshake refusal as NATIVE-OFF states. `ARCHITECTURE.md` §Messages: 7 + 4 kinds.

**B1 (blocker, corrected in `cb69efacd`): D2's product/lab split is misread twice.** (a) `View.close` has no product caller:
`client/viewer/` never calls it, its one caller is `lab/viewer/hooks.js:72`; the page listed it among what "the page calls". (b)
`View.valueAt`'s one caller is `client/view/view.test.mjs:50`; nothing in `lab/` calls it (grep of the whole tree), against "no
caller outside the controller's tests and the lab's check". The owner decides D2 on this split: the product surface is 14 names, not
15; the door carries `close`, and `valueAt` is dead like `tick` (removed by the same probe, not hidden behind the door). Corrected in
place with the old text as *Was*; the table's D2 row and the plain words follow. Recommendation unchanged (V1 now, V2 by a probe).

**M1.** D1 cites `claude/delete-fill-cancel` `363632e45` with "product -96 +35": that count is the probe's `2bb2bfe76`; at `363632e45`
(after DELETE-FILL-CANCEL-FIX) the same eight product files read -99 +37 against `abc59e2c7` (`git diff --numstat`).
**M2.** K's "~15 sites of a generation counter": 52 lines name `gen`/`generation` across six product files (downloader 35, consumer 8,
the four decoder files 9). The cost is understated, which only strengthens P1.
**N1.** §5's product URL switches omit `?overlay=1` (`viewer.js:196`, the phone list's overlay).
**N2.** D4: "C sat at the one-connection Mathis bound (about 6 s)": EXACT-RACE-LOSS gives C ~6 s and the bound ~6.9 s.
**N3.** API-V0-OPTIONS's own Result says `cine`, `repaint` and `valueAt` were "probed: the gate fails without them"; `lab-hooks.md`
probes 6b and 7 covered `lab`, `ledger`, `check` and the worker's half only. The page itself says it rightly (§2: "not probed").

Each recommendation follows from its evidence, with the quality stated (D1 and D5 gates and blind reviews, not timed; D2 a design; D3
read only; D4 measured on one cloud host and relay). Fixtures and limits: none run here; one code tip read; the probes' and races' own.

**For the owner, in plain words.** The page that lays out the viewer's two inner conversations is right almost everywhere I could
check it against the code. One thing was wrong and is now fixed on the page: the list of what your product page actually calls on
`View`. The page never calls `close` (only the test harness does; the browser simply discards everything when the tab goes), and
`valueAt` is called by nothing but its own unit test. So the product's surface is 14 calls, not 15; `close` belongs with the
test-only calls behind the proposed lab door, and `valueAt` can simply go, like `tick`. Two numbers were slightly off (the deletion's
line count after its fix, and how widely the old generation counter is spread, which is wider than stated), neither changing a
recommendation. Your six decisions at the page's end stand as written, with decision (3) now carrying the corrected list.
