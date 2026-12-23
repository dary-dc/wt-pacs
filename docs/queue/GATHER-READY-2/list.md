# GATHER-READY-2: the list (2026-12-23)

**Cut: 2026-12-23 12:55 UTC.** Every open PR whose last review on `claude/work-ledger` ended "ready to merge" and
whose reviewed commit `19b9465fa` (the start, by the brief) does not hold, read from the review status files; PRs 590
and up. The 108 open PRs below 590 aim at retired bases (`claude/core`, `claude/unified`, `claude/docs-client`, `main`
and the like) and were settled by the earlier gathers; none is taken. Each tip equals its reviewed commit. On
`claude/release-gather-2`, in merge order. A line-doc conflict is resolved to the gathered side at every merge, and
the line docs are written once at the end (`9b067f95b`).

## In: merged `--no-ff` at the reviewed commit

| PR | branch, commit | what it changes | conflict resolved |
| --- | --- | --- | --- |
| 728 | half-rtt-flake `fd26e28a2` | test: the half-RTT flight test counts only its own connection's datagrams | — |
| 696 | crafted-port-race `d278782da` | test tool: the crafted-link check takes TCP and UDP on one free port | — |
| 682 | deploy-exact-websocket `c411ad98f` | deploy check: catches the second server's TCP port mis-set; the defaults page names the flags passed | — |
| 676 | gate-lab-aside `884933186` | CI: native tests run when their data changes; a quick second push keeps the first's checks | `scripts/gate.sh`: the PR's parts taken whole, the release's ten step changes since `524e57ed0` put back inside them |
| 689 | server-flags-trim `1793b2742` | server: two tuning flags no deployment uses become lab-only; nothing a deployment passes changes | with PR 673 (in): `--reply-repeated-initial` stays gone; `main.rs` tests, `server/README.md` (nine flags), `docs/defaults.md`, the absence check |
| 685 | url-aliases-out `4c3a0a486` | reader: `?fill=0` and `?window=v0`, aliases of `?preset=`, and the dead `?view=` refusal taken out (a stale link opens the one view) | — |
| 692 | first-dial-closed-wait `c851b1b1d` (holds 686 `2078a05de`) | reader: a closed viewer makes no last connection attempt | — |
| 690 | session-close-on-leave `979ffb86f` | reader: a page left gives back its place on the server (older Chrome) | `check.mjs` usage line: 685's `--preset` and this `--leave` |
| 691 | av1-lossless-to-lab-fix `c03b02bc6` | test: the native viewer's signed offset tested on a lossy frame | — |
| 727 | first-visit-443 `1061a3494` | deploy: the transport on UDP 443, **off by default**, its two faults fixed | — |
| 721 | viewer-across-drops `e8a4fba8e` (holds 680 `6529c618a`, 715 `54c595106`) | evidence: Apple's network change, short drops, the viewer across drops | — |
| 725 | redial-after-drop-fix `cae9bbf35` | reader: after a drop the viewer dials again when Chrome gives up, not a second later (picture back ≈1.1 s after a 3 s cut, not 2.1 s) | `downloader.test.mjs`: the release's fallback tests kept, the PR's clause in the closing line |
| 731 | safari-paint-hold `33a0ae081` (holds 726 `8914c043f`) | reader: the painter paints again after Safari loses and restores its context | **composed with PR 645's kept textures**: `prepare()` also forgets the kept frame and table (else a restore binds a deleted texture); its mutant caught; `paint/check.mjs` runs both probes; `lab/redial-after-drop/run.sh`: 725's `CURRENT` arm or 731's WebSocket and `VARIANT` arms (same ports) |
| 674 | element-buffer-control `98ff8aa99` | evidence | — |
| 677 | surface-census `668c02b25` | docs: the census of the product's surface | — |
| 688 | transport-names-proposal `4aee96371` | docs: a names proposal, nothing built | client design §Open: both questions kept |
| 698 | first-visit-round-trips `faf356631` | evidence | transport design's UDP 443 line: both clauses |
| 706 | ruled-out-corrections `e7488af00` | docs corrected in place | — |
| 708 | phone-sitting-1-read `23fe366c6` | evidence: the first phone sitting read | native design: the PR's measured line, then the release's survey |
| 709 | viewer-cells-messages `f36508a87` | evidence | — |
| 711 | quic-part-levers `17b5b91f4` | docs | — |
| 712 | switch-best-designs `5b6df4623` | docs: each switch design at its best | transport design: the release's measured move kept, the PR's sentence after it |
| 713 | data-channel-switch `92de2c1c5` | evidence and its lab rig | `lab/session-survival`: three-way on `a8afb103d` (the PR's copy of the rig); `handover.py` keeps the release's HTTP/3 summary and adds the data-channel arm; tests pass |
| 714 | switch-wait-first-ask `cfcae20f6` | evidence, its reader in the gate | `scripts/gate.sh`: its step back inside 676's lab part |
| 710 | probe-loopback-design `5d8a2d61b` (holds 671 `67bb35c3d`, 707 `4edf54562`) | docs: app frameworks, app options, the probe's loopback design | — |
| 720 | app-trial-react-native `1b0dc4e8e` | lab app and evidence | — |
| 734 | app-trial-compose `91cd4ac4e` | lab app and evidence | `lab/Cargo.toml` both members; `lab/Cargo.lock` resolved by cargo at the PR's versions, `lab_lock_follows_root()` empty |
| 738 | app-trial-flutter `52a8e62e1` | lab app and evidence | the same, three members |

## Documents and lab tools taken as files, not merged

| PR | branch, commit | taken | left at the commit, and why |
| --- | --- | --- | --- |
| 735 (holds 716) | app-trial-no-socket `63d2333c8`, viewer-in-app-shell `1572ef1c6` | `docs/`, `lab/` | product code: 716 drops the page's isolation check on its lab branch; 735 adds an app session carrier to `client/transport` |
| 701 | frames-over-http3-design `8c7d66454` | the page and its rows | the server's `lab-get` change; the branch's `lab/session-survival` readers (they read the lab-get arm) |
| 697 (holds 683) | transport-by-link `14e859023`, fast-link-run `2d42a6871` | `docs/`, `lab/` | the server's `lab-get` change; `lab/htj2k-transports` stays the release's adjusted copy of 603 |
| 723, 732 | tcp-controllers `b7055df54`, ws-controller-run `bd137bdb5` | `tcp-controllers.md`, `lab/tcp-controllers`, `lab/ws-controller` | fifteen merges of the sent-bytes and jump-wait stacks (Out) and a server telemetry crate |

Then (`14c1f04c3`) 69 files that name a runner's checkout path left at their commits, as `0131c725e` did; each page
points there. Five paths outside the tree named beside their commit (`7a1eada01`).

## Out, with the question each waits on

One plain line each for the owner: what a reader gets, what it costs.

| PR | branch, commit | the choice |
| --- | --- | --- |
| 694, 695 | exact-pauses-fill `c79063c68`, exact-pauses-fill-review `cd686c6be` | the lossless picture ≈1.3 s sooner on a lossy link (0.8 s deep-buffered) by pausing the fill and cancelling what is in flight; costs ≈0.7 s more to finish the download |
| 700 (holds 698), 704, 733, 737 | first-visit-h3-fair `c061fe6f8`, first-visit-h3-viewer `d0f8aa8bb`, first-visit-port-hint `21c5b8f20`, first-visit-port-hint-build `3f37eea9a` | HTTP/3 for the page saves the viewer one round trip on page and settings (8–14 ms at ordinary delays), and a hint line looks up the picture server early; costs the DNS record, nginx's HTTP/3, and a page line the container's shell writes |
| 702 | on-demand-from-kept `938c4f807` | whether *on demand* stays a choice beside *nearby*; if yes, its c8 form is to build; nothing changes for a reader until then |
| 703 | wt-start-mode `7b13f68b2` (on 683) | a patch to quinn's BBR start would remove a slow first ≈150 ms on some visits; held for the owner's word, and it carries the server's lab-get change |
| 724 | ws-controller `7cbe995d0` | the WebSocket fallback on BBR on a stock host: 3–6 × faster fills on a lossy link and fewer reconnects; a server default and a host setting change |
| 736 | start-loss-redial `3fbc435f5` | a first connection that fails is retried up to five times, not shown as an error; costs ≈4 s before a truly unreachable server is reported |
| 669 | openjph-c-abi `22618409e` | 13.9 KB gz less on every first HTJ2K open against a decode probably 1–2.5 % slower on two of six sets |
| 646 | idle-decoders `ff0a8361f` | its page did not adopt it; `idleDecoderMs` stays the owner's |
| 632, 654, 664, 658, 667 | the jump-wait stack | which stop on a jump: the owner's (as in GATHER-FIXES) |
| 648, 678, 705 | disk-readers `ac7319f44`, disk-fills-first `afa040b2c`, fill-one-buffer `cbf03fb32` | 1.5–4.5 MB less server memory a session against a fill 5–11 % slower at 103 Mbit/s; 648 itself has no ready review |
| 718, 719, 722 | policer-bundles `8c9d4c16a`, policer-bundles-doc `f4bdfa07b`, policer-profile-fix `77b6ff286` | lab only; they sit on `claude/policer-cause`, `-doc` and `claude/h2-arm-build` (22–69 commits outside the release) whose own reviews were not into the release; which stack the lab keeps is the owner's |
| 605 | defect-hunt `928f7183e` | its fixes are in through 620 and 621; nothing more to take |
| 729 | redial-crossing-dial `0b5210361` | no review yet |
| 730 | fetch-fill-phone-tools `c3d058395` | its review found two blockers |

## Out: reviewed ready, conflicting with the release since the review (rows appended)

| PR | branch, commit | the conflict |
| --- | --- | --- |
| 687 | wire-asks-trim `e78d86b0d` | the planner's fill and end commands and four server tests, rewritten since by the gathered goodbye and close fixes (629, 641); four files |
| 684 | page-messages-trim `3138fc48a` | the consumer's telemetry, `View.connect`'s dial, the painter's own worker and the isolation test, all moved since its base `524e57ed0`; eight files |
| 717 | probe-loopback-fix `9f616db92` | a second fix of the probe's loopback and title bar the release already holds through PR 618 (`eeb73a6e3`, `060ca50fd`); five files; which version stays is a choice |

WIRE-ASKS-TRIM-ONTO-GATHER, PAGE-MESSAGES-TRIM-ONTO-GATHER and PROBE-LOOPBACK-ONTO-GATHER, each with its review, are
appended to `docs/queue-measure-2026-12-22.md`.
