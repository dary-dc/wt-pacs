# FEATURES-NATIVE-ROUTES-FIX-REVIEW: findings

*2026-12-26, a blind review (this session wrote none of the work).* Reviewed: `claude/features-native-routes`
`dfe0cfb66..bb8af91f6` (`ddbddd48a` the page, `bb8af91f6` the line doc), draft PR 888 into `claude/app-features-by-route`,
against the brief, its plan and `docs/queue/FEATURES-NATIVE-ROUTES-REVIEW/findings.md` B1. Docs only; nothing run but the
link check and the line-doc size step.

## B1: closed at its source

Each changed sentence read against the code it quotes (*read*):

| sentence | where | verdict |
| --- | --- | --- |
| `redialling` opens each session with `dial_bounded(url, hash, &Windows::default(), held).await?` | `client/native/src/view.rs` 201 at `851d5130c`; `dial_bounded` is `connect(...)`, no retry (`transport.rs` 56-57) | holds, verbatim |
| `redialling` called by `window.rs` | `window.rs` 415 at `851d5130c` | holds |
| B's painter: `dial(url, cert, &Windows::default()).await?` | `lab/app-painter/src/lib.rs` 139 at `3b24e66a2`, in `load`, once, then one `fill` | holds, verbatim |
| `sessions`: `Ok(s) => break s` or else `tokio::time::sleep(RETRY).await`, `RETRY` 500 ms, no limit | `view.rs` 21, 241-247 at `851d5130c` | holds, verbatim |
| dials again once a session ends and frames are still wanted | `view.rs` 260-264: `sleep(RETRY)`, `want.wait_for(\|w\| !w.is_empty())` | holds |
| the compose, rn, flutter cores run `sessions` | `lab/{compose,rn,flutter}-app/core/src/lib.rs` 130, 70, 125 at `851d5130c`: `runtime.spawn(sessions(...))` | holds |
| the Swift core is the Compose core | `lab/swift-app/core/src/lib.rs` 4 at `1c84df7b6`: `use compose_app_core as core;` | holds, verbatim |
| "The Rust window dials once; a failed dial ends its downloader ..." | `plan-parity.md` §4 at `5eac1b221`, line 145 | holds, verbatim |
| A and Cv: depends on the part not yet written | A's kept trials carry frames from the page's JavaScript (`lab/loopback-relay/page.js` 37 `DownloaderClient.connect` at `63d2333c8`), neither Rust function | holds |

Sums (*derived*): shared pieces 30 (was 30 + 8 ≈ 40); B 340 + 8 = 348 ≈ 350; Cu 530 + 8 = 538 ≈ 540; Cn, Cc, Cf unchanged
at 530 ("as B's plan" keeps Cn at 340 + 40 + 150). §Nothing to fix and §For the owner say the same as the shared section.

## Nothing else changed

`git diff --stat dfe0cfb66 bb8af91f6`: the page (26 lines in, 15 out) and `docs/lines/app.md`; every hunk is §What every
route shares, the closing table's B, Cn and Cu cells and its lead-in, §Nothing to fix, §For the owner, and the line doc.
`check_links.py`: 3 unresolved on both base and tip, the same three (`docs/av1/queue.md` 180, `docs/cloud-queue.md` 9 and
230). Line docs within 12 288 bytes on the tip (`docs/lines/app.md` 8 770); the tip merges cleanly onto
`claude/app-features-by-route` (`15723b1fc`, already its ancestor). CI did not run: no check runs on `bb8af91f6` (the PR is not
into `claude/release-v0`); the gate was not run here (docs only; the fix row's own gate stopped at its prerequisites).

## Minors (none blocks; for the row that gathers them)

* **m4** B's 8 lines are borrowed: `plan-parity.md` §4's "about 8 lines in `redialling`, the dial tried again a second
  apart while the want is not empty. Its want lives on in its `watch`" sizes the window only. The painter's `load` dials
  once and `fill`s once with no want, so its retry would re-ask the frames not held: likely more than 8 lines
  (*theory*). And PLAN-PARITY-RUST-FIX, which the page names as the action, is the window's; the painter is a lab trial,
  so no fix row is owed, but the page could say B's figure is the window's estimate carried over.

ready to merge: claude/features-native-routes, bb8af91f6
