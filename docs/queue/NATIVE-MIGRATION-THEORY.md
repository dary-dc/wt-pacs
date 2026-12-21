state: started
started: 2026-12-21 14:03 UTC
heartbeat: 2026-12-21 14:13 UTC
by: gr929XY7
outputs: claude/native-migration-theory 2f53a4f7b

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
