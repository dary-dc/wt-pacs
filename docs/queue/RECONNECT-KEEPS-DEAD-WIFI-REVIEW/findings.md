# RECONNECT-KEEPS-DEAD-WIFI-REVIEW: which of two fixes of one defect is kept

Blind review, 2026-12-26, of PR 945 (`claude/reconnect-keeps-dead-wifi` at `099f0482b`, into
`claude/native-first-version-phone-arm`) against PR 949 (`claude/switch-client-keep-on-lost` at `1c955b835`, `c6ac37650`
its code, into `claude/release-v0`). Fixtures: this container, loopback, debug builds; `rows_of`'s synthetic series
(945: 40 frames of 256 KiB; 949: 8 frames of 8 MiB). Behaviour only, no time quoted as a phone's.

## The two rules (read)

* **945:** once the new connection opens, every owed frame is asked on it; the old connection only races to finish
  what it owed and is closed once that is whole on either. `retire_old`'s re-ask removed. No loss detection.
* **949:** `still_assigned` replaced by `path::routed` (bind to the path's address, on Android set its network,
  connect); each rtnetlink message while a make-before-break keeps the old connection closes it once its path no
  longer routes, and what it kept is asked on the new one (a fill as a fill).

The two sit on different lineages of `lab/switch-client`: 945's base imports `native_client::path`
(`client/native`, the native first version B3 builds); 949's base is `claude/release-v0`'s older copy with
`src/path.rs` and `src/netlink.rs`. 949 does not apply to B3's build.

## Rerun (measured, this container)

| check | 945 | 949 |
| --- | --- | --- |
| `cargo test -p switch-client` (from `lab/`) | 31 of 31 | 26 of 26 |
| its new test with the rule taken out | fails (945: on_dialled asks only the frames not kept; `frame … not asked again`) | fails (949: `lose_old` returns at once; panics at the row order) |
| the old path dark at a make-before-break, **no loss word after it** | its own test (`Then::LostAddressListed`, pace and fill): passes | `cross-check-949.patch` (945's per-client relay, `Then::AppearsDark`): **times out at the harness's 20 s** |
| gate | `--quick --no-browser --parts lab,native` OK, 175 s (`gate.log`); product part and browser not run | not rerun here |

945's cell recomputed from `read-counted.jsonl` (run 51867649904 at `093af25fa`, whose `lab/switch-client/src` equals
`099f0482b`'s): NQR A median 0.143 s (0.141–0.187), 5 of 5 recovered; NQM 0.079 s (0.053–0.134), 5 of 5 carried. Page
`659a94330` pushed 23:58:55, run created 23:59:06: before the first counted run.

## Verdict

**Keep 945.** It is the simpler form (it removes code and adds no detection), it matches the product's own redial
(`client/native/src/redial.rs`: "every ask still owed is asked again on it"), and it covers the case 949 misses:
an old path that goes dark with no rtnetlink message after the change that tells `routed` so (shown above, 20 s
timeout). 949 covers no case 945 misses: a loss read after the make-before-break finds every frame already asked on
the new connection. 949's Android premise (connect refused on a network with no route) is theory it did not measure.

Cost of 945 (*derived*, 945's page, not run): when Wi-Fi merely appears, up to one frame sent twice, about 1.06× bytes
per byte needed at that change; 949 sends none twice there. Nothing is to be done about it now: taking it away
needs a loss word, which is the case shown failing; the Wi-Fi-back cells measure it.

**Worth taking from 949's tests (minor, m1):** its end bound (`rows.last().t < 10 s`) and its wait for a frame in
flight before the change, both into 945's test. Not 949's `routed` test: the function is not kept.

**m2:** `claude/release-v0`'s `lab/switch-client` keeps the defect until `claude/native-first-version-phone-arm`'s
lineage reaches it; no fix row (its switch-client is replaced there).

**B3 runs `D1` on `099f0482b`.** 949 is closed as superseded in its status file and PR text; nothing deleted.

ready to merge: claude/reconnect-keeps-dead-wifi, 099f0482b (into claude/native-first-version-phone-arm; not merged by this row)
