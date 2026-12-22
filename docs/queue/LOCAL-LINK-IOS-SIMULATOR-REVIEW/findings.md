# Review of the iOS simulator checks (claude/local-link-ios, 8d6648d3d, PR 616)

Blind: this session wrote none of the work. Read against the row's brief and the file's §Reviews, 2026-12-22.

## What was checked, and how

1. **The page before the first counted run.** The page with its predictions, rules, fixtures and order is in
   `6e92df3bf` (pushed 00:19:29 UTC). Runs on the branch: `50932849286` (aac822f7e, a listing), `50933844998`
   (6e92df3bf, pilot), `50937221163` (f9d93890e, pilot 2), `50941651719` (d5f5e1215, counted, created 01:07:46),
   `50946941206` (8d6648d3d, cancelled, docs only). `git diff 6e92df3bf 8d6648d3d` on the page adds only the two
   pilot notes and the Results: no prediction, rule, fixture or order changed after it was pushed. Between the
   page and the counted run the harness changed twice (CA trust, then the CA's extensions), each disclosed as a pilot.
2. **The rows are the run's.** The counted run's artifact `ios-shell-rows` is byte-identical (`cmp`) to
   `docs/native/evidence/ios-shell/rows-d5f5e1215.jsonl`: 54 rows, 9 per runtime per round, 3 rounds, no timeout.
3. **The order is the seeded one.** `random.Random(20261222 + round).shuffle` of the nine checks, each round runtime
   18.6 then 26.2, reproduces the rows' order exactly (independent script). As the page says, runtimes are not
   interleaved within a round; for behaviour, with one outcome per check throughout, this moves nothing.
4. **The numbers recompute.** `verdict.py` gives the page's table. An independent script that groups each check's
   result fields (minus URL, port and user agent) finds **one distinct result per check across all 6 runs**, and
   each matches the page's table cell word for word (i1: secure, COOP/COEP read back, `crossOriginIsolated` false,
   `typeof SharedArrayBuffer` "undefined", buffer tagged shared, post throws DataCloneError; i1b all present, both
   writes seen, wait "ok", one woken; i1c both arms: 4 pool posts + 1 throw DataCloneError, module not ready;
   i3/i3-localnet: 64 KiB and 4 MiB echoed exact; i4: `error` before open, trust ok; i5: 8 reads, 524288 bytes,
   0 waits timed out).
5. **The rules are the page's.** `verdict.py`'s rule per check matches §Protocol "How each check reads E or R"; the
   i1c R is reported as R by the rule with the mechanism stated, not re-scored.
6. **Scope of the change.** Files only under `lab/devices/ios-shell-probe/`, `docs/native/evidence/ios-shell*`,
   `docs/lines/native.md` and a new workflow. The workflow: push to `claude/local-link-ios` only,
   `permissions: contents: read`, no secret, every action pinned by commit (checkout's pin is gate.yml's; the
   artifact actions' pins were not checked against their tags from here: the session cannot read `actions/*`).
   No queue-row name in `docs/`. Comment budget: ok.
7. **Claims inside the fixtures.** Every result says simulator, behaviour only, two runtimes, one device type,
   one Mac runner, the https page served by the runner itself; Apple's pages are quoted for what a simulator cannot
   answer. No time is quoted.
8. **Gate.** Local `scripts/gate.sh --quick` stops at its prerequisite (no `client/transport/wasm/pkg`; the row's
   own result says the same); log beside this file. `gate.yml` does not run on `claude/local-link-ios`, so this
   review pushed the same commit to `claude/release-local-link-ios` (§Merges of the network-change queue); CI's
   gate run `50947910482` there at 8d6648d3d: **success**.

## Blockers

None.

## Minor (no fix row; for the coordinator and the owner)

* **m1, the "either-or" sentence reaches past the two origins tested.** "So the iOS shell gets either the relay or
  shared memory, not both" is derived from the scheme page (i1, i3) and the remote https page (i1b, i4). A third
  origin the app can give its page was not tested and is not in §9.4: an in-app HTTP server on `http://127.0.0.1`
  (the probe already runs a Network-framework listener there). Theory, not run: a loopback http origin is
  potentially trustworthy (a secure context), its responses pass through WebKit's network process (where the https
  page did get isolation), and a `ws://` socket from an `http` document is not mixed content by the WebKit reading
  the page cites (`MixedContentChecker.cpp:44-51`). If that held, the same app would have both, and the owner's
  decision (accept single-threaded decoding on iOS) would not be forced. Suggested wording: "on the two page origins
  tested"; and a one-check follow-up (the same probe, the page from an in-app loopback HTTP server) before the
  owner treats the trade-off as fixed.
* **m2, i4's cause is not recorded.** `error` before `open` with no console text; the scheme page's i3 opened the same
  listener, so a block by the https origin is the reading, consistent with the WebKit source the page cites, but the
  rows do not distinguish mixed-content blocking from another failure. Not a verdict change.
* **m3, the work row skipped the `claude/release-*` push** that §Merges asks for; this review made it
  (`claude/release-local-link-ios` at 8d6648d3d), changing nothing.
* **m4, isolation's "why" is untraced**, as the page says. A pointer for whoever traces it (theory): WebKit performs
  COOP handling in the network process's resource loader, which a `WKURLSchemeHandler` load does not pass through.

## Verdict

Ready to merge: claude/local-link-ios, 8d6648d3d (PR 616, into claude/release-v0; not merged by this row).
