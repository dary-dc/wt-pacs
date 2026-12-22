# OLD-BASE-AUDIT-REVIEW: findings

Reviewed 2026-12-22: PR 600, `claude/old-base-audit` `026837e23`, the four commits past `claude/migration-docs-review`
`45954012a` (PR 592 with its fixes), against `claude/release-v0` `aa8e4958e`. Every correction re-read in the release's
code; the pinned crates fetched from crates.io (sha256 `a9746dbde176`, `0e750cca55fe`, `35a133f956da`, `af66907df186`,
matching `scripts/patch_crate.sh` and `Cargo.lock`) and diffed. Labels: every verdict is a reading of code or of a
document (*source*) or arithmetic on it (*derived*); nothing was run but `scripts/check_links.py` (3 unresolved, the same
3 as the audit's) and CI's gate run 50932720507 read (success on `026837e23`).

## Each correction, re-read

| correction | release reading | verdict |
| --- | --- | --- |
| NC §2: the transport fixed in `head.js` `CLIENTS` | `client/viewer/head.js:25,40-42` | true |
| NC §4: 12 000 B is `cubic-restart`'s; `bbr` the default at 240 000 B | `tuning.rs:15-17` `#[default] Bbr`; test `the_initial_window_is_each_controller_s_unless_the_flag_sets_it` asserts 240 000 default, 12 000 stock; stream-shape.md §Adopted | true |
| NC §4: 1 MB ≈ 3R, half ≈ 2R; 262 144 B ≈ 2 rounds under `bbr` | *derived*: doubling from 240 000 B reaches 240k, 720k, 1.68M (and from 12 000 B, 7R/6R, 5 rounds) | true |
| NC §7: `networkChanged()` at 906-908 on PR 583, 905-907 on PR 590, none at the release | `41066cd87:downloader.js:906,908`, `c31d7bc7e:…:905,907`; release `:893-894` call `watch()`, which re-checks the stall (`:595-602`) | true |
| CM §5: `--allow-origin http://localhost:8792` | `origin.rs` `SameHost` when none listed; a `localhost` page dialling `<host>` is refused; `server.rs:67` | true |
| MM §3, §4, §5: release pins quinn-proto 0.11.19 (patched), quinn-udp 0.5.16, quinn 0.11.11 | `Cargo.lock`; `patches/` | true |
| MM §3 sources: diffs leave `migrate`, `update_rem_cid`, the path checks, `AF_INET6` conversion unchanged; `migrate` :3063, `unix.rs` :781 | `diff -r`: mod.rs hunks are MTU padding, CONNECTION_CLOSE room, a test; `paths.rs` unchanged; `migrate` 3066→3063, `AF_INET6` 767→781 | true |
| MM §3: PR 589's patch not in the release | `patches/` holds only the two 0.11.19 patches and quinn's | true |
| NM §2: patch hunks at `:222`, `:344`, `:1685`, `:2704`, `:2720`, `:2745`, `config/transport.rs` | the two patches' `@@` lines; no line NM cites falls inside 2704–2777 | true |
| NM head: `lab/switch-client/` not in the release; MC §4: only `lab/session-survival/`, no `arm=fetch` | `lab/` listing; `page.js` | true |
| AS §The answer: level/exact/pair fetches, `/visit-report` offered on 204; dialling link (`?port=`) dials before the file, `checkDial` refuses another `wt_url` or client | `viewer.js:311,333`, `pair.js:17,50`, `telemetry.js:9,73,141`, `head.js:34-38`, `dial-link.js:19-52`, `list.js:9-11` (AV1 views, `meta.lossy`) | true |
| AS §3: four clock sources need no shared memory | `clock.js:14,19,44,53,64` (`posted`, `raf`, `timeout`, `MessageChannel`); `wait` uses `Atomics.wait` | true |
| Stream shape: design.md (2 rows), transport-conclusions.md (2), CLIENTS.md (3), rig-limits.md, README.md | `link.rs:132-134,203-219` one uni stream a frame, asks at `i32::MAX − n`, fills ≤ 0; no `--stream-mode`; stream-shape.md §Asks first, §Adopted | true |

Nothing else changed: the diff from `45954012a` holds these 11 files and the two line docs' dated entries.

## Findings

**B1 (blocker): the brief's search for other present-tense claims of a shared stream is incomplete.** The brief: "search
`docs/` for any other present-tense claim of a shared stream"; the result: "fixed everywhere it still claimed to be
current". At `026837e23` these still state it in the present tense:
* `docs/decode/README.md:619`: "In the product's `shared` stream mode one stream carries every frame, so the bound is one
  stream's window." and `:632-633` ("In `shared` mode the ask's bytes follow every fill byte … Today the fill bytes ahead
  of an ask …"). The bound is a conclusion of that section; under a stream a frame it is not one stream's window (*theory*).
* `docs/native/quic-compared.md:80`: "Today's `per-frame` flag leaves more ahead of an ask than `shared`"; `:84` "an ask on
  the shared stream".
* `docs/av1/adr-unit.md:185`: "Groups land one after another on the shared stream".
* `docs/native/README.md:504`: "the stream mode stays process-wide and untold"; `docs/WIRE.md:459` and
  `docs/native/README.md:595,601`: tests "in both stream modes" (one shape at the release).
Each wants the dated in-place correction the others got (the conclusion it moves said, or "the reading to 2026-12-11").

**m1: CLIENTS.md's date.** `docs/CLIENTS.md:33-36` says the stream a frame is "the only shape since 2026-12-02" and the
shared stream "removed 2026-12-02"; in the release both are 2026-12-11 (stream-shape.md §Asks first: "Not adopted for the
2026-12-04 release"; §Adopted 2026-12-11), as the same file's `:45` and transport-conclusions.md say.

**n1:** `connection-migration.md` §5 puts the `--allow-origin` note after the `dev-server.py` line, not on the server
command it belongs to.

Not ready to merge: OLD-BASE-AUDIT-FIX closes B1 and m1 on `claude/old-base-audit`, then its review.
