state: done
started: 2026-12-21 14:03 UTC
heartbeat: 2026-12-21 14:14 UTC
by: gr929XY7
outputs: claude/native-migration-theory 4b5994f84, PR 582

## Plan

Decided by the brief: documents only, one evidence file `docs/native/evidence/native-migration.md` on
`claude/native-migration-theory` from `claude/release-v0`; no measured claim, no choice of transport.
Steps, each pushed: (1) read network-change.md §3-§6 (terms S, D, R, X), quic.md, quic-compared.md §4.5/§8.5, WIRE.md raw QUIC;
(2) (a) the OS signals, quoted verbatim from Android and Apple developer pages, dated; (3) (b) quinn's rebind read in the source at
the version `lab/`'s Cargo.lock pins (what is sent, path validation, congestion reset), and what it lacks;
(4) (c) what a CLI over `adb shell` gets (rtnetlink, socket binding to a non-default network) and what an app does better, sourced
or labelled theory; (5) (d) per switch of network-change.md §3, a formula and a band for D (0-RTT on/off) and E (OS signal, write
error); (6) (e) the protocol: emulated run in namespaces, phone run, interleaving, decision rule, refutations, intervention checks
first. Checked by: every number labelled measured/derived/source/theory; quotes verbatim with fetch dates. Where a page cannot be
fetched, say so and label the claim theory.

## Resume

2026-12-21 14:13 UTC: 15:25 UTC: docs/native/evidence/native-migration.md pushed at 2f53a4f7b on claude/native-migration-theory. Next: line doc docs/lines/native.md, a self-check pass, draft PR into claude/release-v0, ledger done.
2026-12-21 14:06 UTC: 14:35 UTC: read; quinn 0.11.11/quinn-proto 0.11.19 rebind path read (patched/ shims, patches touch no migration code); server has no 0-RTT (rustls max_early_data_size 0) and no NEW_TOKEN (no bloom). Next: fetch Android/Apple pages, write docs/native/evidence/native-migration.md on claude/native-migration-theory (local branch, from origin/claude/release-v0).
2026-12-21 14:03 UTC: claimed. Next: the brief.

## Result

Done. `docs/native/evidence/native-migration.md` on `claude/native-migration-theory` 4b5994f84, draft PR 582 into `claude/release-v0`. Theory only; nothing was run.
(a) Android signals, `bindSocket`/`android_setsocknetwork` and "Mobile data always active" are quoted from the official pages. Apple's QUIC options name no migration, so iOS stays unknown. (b) quinn 0.11.11/proto 0.11.19 at the lab's pin: `rebind` switches to a new CID and sends one PING, with no probe. The server resets its window except on a same-IP IPv4 change and validates the path. quinn hides send errors. Today's server accepts no 0-RTT and sends no NEW_TOKEN, so the 0-RTT arm cannot run without a server option. (c) The CLI under adb gets rtnetlink, where the default switch should show as a rule change at priority 31000, and it may bind to mobile. Both are theory, checked by I5 and I6.
(d) Derived: migrate minus reconnect lies in [−R − ΔX, +R − ΔX], so §8.5's "saves one RTT" is only the best case. Binding to mobile before the default moves is the bigger possible gain. Bands are given for Wi-Fi lost and Wi-Fi back.
(e) The protocol: seven interventions first. I1 is the key one: a connection left alone may move by itself, so a do-nothing arm is added. Then an emulated netns run, then the phone with 12 interleaved rounds per block. The decision rule and the refutations are fixed now.
Fixtures and limits: the bands use the terms from one phone and one carrier on 2026-12-10. AOSP was read at `main`, not the phone's build. No iOS, no Doze, no fill on the phone.
For the owner: moving a connection to mobile data saves at most a tenth of a second against reconnecting, and can cost as much. A native app that keeps mobile data up and sends on it before the phone finishes switching could save most of the 1.6–2.7 s. The test runs both ways on your phone, with the rules fixed in advance.
