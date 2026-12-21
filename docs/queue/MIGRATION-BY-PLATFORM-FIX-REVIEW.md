state: done
started: 2026-12-21 13:59 UTC
heartbeat: 2026-12-21 14:01 UTC
by: ABgWxpYz
outputs: findings in docs/queue/MIGRATION-BY-PLATFORM-FIX-REVIEW.md (62188a457); PR 577 reviewed at 3210857e9, not merged

## Findings

Blind review of the fix on PR 577: `git diff 45fa9321e..3210857e9` (`claude/migration-by-platform`, one commit, three
files: `transport/evidence/connection-migration.md` §6, `transport/design.md`, `lines/codecs.md`) read whole; nothing
outside the five findings and the brief's restated-claim paragraph changed. Documents only; no gate (no code changed);
`scripts/check_links.py` on the tip: 1 unresolved (`docs/av1/queue.md:180`), the same at `45fa9321e`, not this change.
Every new or changed quote re-fetched 2026-12-21 13:59-14:10 UTC and found verbatim; every sha256 prefix matched.
**No blocker. M1, m1, m2, n1, n2 closed.**

**Closures (each re-read at its source).**
* **M1 closed.** `components/cronet/url_request_context_config.cc` at `160.0.8195.60` (`1417eaabc543`) lines 963-965 and
  at `159.0.8154.112` (`23d476c37359`) lines 951-953: "// Explicitly disable network-change migration on Cronet. This is
  tracked // at crbug.com/1430096." `quic_context->params()->migrate_sessions_on_network_change_v2 = false;`, inside
  `if (enable_quic)`, before `SetContextBuilderExperimentalOptions(...)`: "before the app's experimental options apply"
  holds. HttpEngine's default carries *theory*, as asked; the table cell keeps "*document*" for the opt-in.
* **m1 closed.** Version-history API, `filter=endtime=none`, re-fetched 14:00 UTC: Android `159.0.8154.107` 0.4975, `.109`
  and `.112` 0.24875, `160.0.8195.60` 0.0025; WebView `.107` 0.995, `160.0.8195.60` 0.0025; Windows and macOS
  `159.0.8154.113` 1, `160.0.8195.44` 0.005, `.45` 0; Linux `159.0.8154.112` 1. Every figure §6 quotes matches.
* **m2 closed.** `design.md`'s handover line reads "Chromium 159–160, Firefox 162, WebKit *derived*".
* **n1 closed.** WebKit `main` and `a633ccc4` give identical files: `UnifiedWebPreferences.yaml` (`a96face0c1c5`)
  `WebTransportEnabled` `default: false`, `WebKit: WebKit::defaultWebTransportEnabled()`; `WebPreferencesDefaultValues.cpp`
  (`1497c83aa99a`) `return true` under `HAVE(WEBTRANSPORT_WITHOUT_SOFT_LINKING)`, else under `HAVE(WEBTRANSPORT)` the
  `canLoad_Network_nw_...` list and the quote "This makes it so TahoeE+ has WebTransport, even if a TahoeA SDK was used to
  build WebKit." verbatim, else `false`; `PlatformHave.h` (`d7eb2de24fec`) sets the first for macOS and iOS min-required
  `270000`, the second for `260000`. The derivation and its label hold.
* **n2 closed.** `lines/codecs.md` "Last verified 2026-12-21", and its §6 entry owes this review.
* **The restated claim's next request.** `HasActiveRequestStreams()` is `GetNumActiveStreams() + num_draining_streams() > 0`
  (QUICHE `848d07c2c51e`, Chromium 160's DEPS, `quic_spdy_session.cc`): any open request stream counts, as §6 says.
  `quic_session_pool.cc` (`759e96f51033`): `OnNetworkMadeDefault` calls `set_has_quic_ever_worked_on_current_network(false)`
  when `migrate_sessions_on_network_change_v2` (with `kAssumeQuicBrokenUntilVerifiedOnCurrentNetwork` off by default,
  `features.cc` at the tag), and `FinishCreateSession` sets `require_confirmation = true` under the quoted comment,
  verbatim. `quic_chromium_client_session.cc` (`40179ad50058`) `SetDefaultEncryptionLevel` runs the callback at
  `ENCRYPTION_FORWARD_SECURE` or `ENCRYPTION_ZERO_RTT` regardless of `require_confirmation_`: the *theory* label fits.

**New findings (none a blocker).**
* **m1 (the next request is raced, not only QUIC).** §6.4 says "The next request then opens a new QUIC connection on the
  new network". With QUIC not yet known to work there, `QuicSessionPool::GetTimeDelayForWaitingJob` returns zero
  (`!has_quic_ever_worked_on_current_network()`, and `need_to_check_persisted_supports_quic_` is false after start-up,
  line 1523), and `http_stream_factory_job.cc` (`1cc971143d4c`, line 931) hands that to `MaybeSetWaitTimeForMainJob`:
  the TCP job is not delayed, so the request goes over whichever of a new QUIC connection (full confirmation required)
  or a new TCP+TLS connection is ready first (*source code*, `160.0.8195.60`; `kHappyEyeballsV3` off by default).
  Suggested wording: "opens a new connection on the new network, QUIC raced against TCP with no head start for QUIC".
* **n1.** "the same lines at `159.0.8154.112`": the same code, at lines 951-953 there; say so.
* **n2.** "at `main`, not a Safari tag": the three WebKit files hash the same at `a633ccc4`, the commit §6 already
  cites; name it so the scope is pinned.
* **n3.** The version list omits serving releases (Android and WebView `159.0.8154.108` at 0.0025; Windows and macOS
  `.108` 0.495, `.110`, `.112` 0.2475, `.109` 0.005); none changes the scope label, but "among others" keeps it true.

## Resume

2026-12-21 13:59 UTC: claimed 13:59; read review findings and git diff 45fa9321e..3210857e9 (3 files, 1 commit); next: re-fetch new quotes (Cronet config 160/159, version-history API, WebKit 3 files, quic_session_pool.cc, quic_chromium_client_session.cc), then findings
2026-12-21 13:59 UTC: claimed. Next: the brief.

## Result

Blind review of the fix on PR 577 (`claude/migration-by-platform` 3210857e9, `git diff 45fa9321e..` read whole: three files,
nothing outside the findings changed), not merged. **No blocker; M1, m1, m2, n1, n2 all closed**; findings in §Findings.
Every new or changed quote re-fetched 2026-12-21 and verbatim; every sha256 prefix matched (Chromium 160 and 159, QUICHE at
160's DEPS, WebKit at `main` = `a633ccc4`, the version-history API at 14:00 UTC). Link check: one unresolved link, the same
before the fix. New, small: m1 §6.4's "the next request opens a new QUIC connection" leaves out that Chromium races TCP with
no head start for QUIC on a network where QUIC has not yet worked (`GetTimeDelayForWaitingJob` returns zero); n1-n3 wording
(Cronet's line numbers at 159, pin WebKit to `a633ccc4`, "among others" on the version list). No fix row appended.
Line doc not touched: it lives on PR 577's branch, which is not this session's.

For the owner, in plain words: the corrections are right and match their sources. Android's app library has migration off
unless the app turns it on; most Chrome users are on 159, with 160 just starting; Safari offers WebTransport from its 27
releases. One detail to add: after a switch, Chrome's next request tries a fresh QUIC connection and a TCP one at once and
uses whichever is ready first, so it may not be QUIC. None of this changes the conclusion: no browser keeps a WebTransport
session across a network change.
