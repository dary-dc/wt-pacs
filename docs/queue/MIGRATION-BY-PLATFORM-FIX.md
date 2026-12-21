state: done
started: 2026-12-21 13:55 UTC
heartbeat: 2026-12-21 13:57 UTC
by: C9yb672H
outputs: claude/migration-by-platform 3210857e9, PR 577 (updated, draft, not merged)

## Plan

The brief's own plan (docs/queue-network-change-2026-12-20.md §MIGRATION-BY-PLATFORM-FIX); each source re-fetched before use.

## Changes, each against its finding

Commit `3210857e9` on `claude/migration-by-platform` (PR 577), documents only; `git diff 45fa9321e..3210857e9`.
* **M1**: §6.2 *Cronet* corrected in place: default **off**, quoted verbatim from `components/cronet/url_request_context_config.cc`
  (`1417eaabc543`) lines 963-965 at `160.0.8195.60` (the review cited 961-965; 963-965 at this tag, 951-953 at `159.0.8154.112`,
  both re-fetched 2026-12-21); HttpEngine's default labelled *theory*: off. Table cell: "Cronet's default off (*source code*),
  HttpEngine's not documented (*theory*: off)"; §6.4 refinement adds "Cronet has migration off unless the app turns it on".
* **m1**: §6's versions line relabelled "Chromium 159 (the bulk of stable) and 160 (a rollout)" with the version-history API's
  fractions per platform, fetched 2026-12-21 13:56 UTC (they match the review's); table rows and §6.4's scope "159 / 160";
  `transport/design.md`'s handover line "Chromium 159–160".
* **m2**: `transport/design.md`'s handover line keeps "WebKit *derived*".
* **n1**: §6.2 *WebKit* and the Safari WebTransport cell: offered on macOS and iOS 27 by default, on 26 only with the OS's
  Network.framework functions (`UnifiedWebPreferences.yaml` `a96face0c1c5`, `WebPreferencesDefaultValues.cpp` `1497c83aa99a`,
  `PlatformHave.h` `d7eb2de24fec`, WebKit `a633ccc4`), *derived*, not a Safari tag.
* **n2**: `lines/codecs.md` "Last verified 2026-12-21"; its migration item now owes the corrections' review.
* **Also (the brief)**: §6.4 in plain words: any open request (an on-demand ask counts, `HasActiveRequestStreams()`) migrates, an
  idle one closes with `ERR_NETWORK_CHANGED`; the next request opens a new QUIC connection on the new network, created with
  `require_confirmation = true` (`quic_session_pool.cc` `759e96f51033`, `OnNetworkMadeDefault`, `FinishCreateSession`); 0-RTT
  not settled by the code read (`quic_chromium_client_session.cc` `40179ad50058` `SetDefaultEncryptionLevel` releases at
  ZERO_RTT too): *theory*, not read through. §6's head notes the in-place correction and its fetch date.
* Checked: `scripts/check_links.py`: one unresolved link, `docs/av1/queue.md:180`, not in this diff (pre-existing);
  `scripts/comment_budget.sh` clean. No gate run: no code changed.

## Resume

2026-12-21 13:57 UTC: done with 3210857e9 (all findings closed, status file lists each); next: PR 577 note, line doc done, ledger done
2026-12-21 13:55 UTC: claimed. Next: the brief.

## Result

The review's M1, m1, m2, n1, n2 closed on `claude/migration-by-platform` (PR 577) at `3210857e9`, documents only; each change
named against its finding in §Changes. Every quote re-fetched 2026-12-21 before use; the review's findings verified, none disputed.
M1: Cronet's default network-change migration is off, quoted from `url_request_context_config.cc` lines 963-965 at
`160.0.8195.60` (951-953 at `159.0.8154.112`); HttpEngine's default *theory*: off. m1: scope "Chromium 159 (the bulk of
stable) and 160 (a rollout)", version-history fractions fetched 13:56 UTC. m2: `transport/design.md` keeps WebKit *derived*.
n1: Safari has WebTransport by default on macOS and iOS 27, on 26 only with a late enough OS (*derived*, WebKit `a633ccc4`).
n2: the line doc's date. §6.4 now says in plain words: any open request migrates, an idle connection closes, the next request
opens a new QUIC connection on the new network created with handshake confirmation required; whether it gets 0-RTT is *theory*.
Links: one unresolved, `docs/av1/queue.md:180`, outside this diff. No gate (no code). Owed: MIGRATION-BY-PLATFORM-FIX-REVIEW.

For the owner, in plain words: the study's conclusion stands and is now worded correctly. Android's app networking library has
migration switched off unless the app turns it on; most Chrome users run version 159, which behaves the same as 160; Safari
does offer WebTransport on the latest Apple systems but does not move it. After a Wi-Fi to mobile switch Chrome on Android
carries over any request that is in progress, and the next new request starts a fresh connection on the new network.
