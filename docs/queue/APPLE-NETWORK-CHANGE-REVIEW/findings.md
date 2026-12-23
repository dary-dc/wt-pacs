# APPLE-NETWORK-CHANGE-REVIEW: findings

*2026-12-23, a blind review of `docs/transport/evidence/apple-network-change.md` on `claude/apple-network-change` at
`2a77eaabd` (draft PR 680), by §Reviews of `docs/queue-measure-2026-12-22.md`, with an advocate for the web and one for
native, each from a session that wrote none of it. Line numbers are the page's at `2a77eaabd`.*

**Verdict.** Not ready to merge: one blocker (B1). The page's top verdict, "the product must be native" does not follow,
stands on L3 (no browser migrates the product's WebTransport session) and L1 (the Apple share unknown); B1 and the majors
change what the page says Safari's run showed and how large native's gain is, not that verdict.

## What holds (checked)

* **Pre-registered first.** The page at `fe9aa98e0` (committed 22:15:08); setup run `51183971548` created 22:15:21 at
  `b7322b869`, counted run `51186222014` created 22:26:42 at `718bf0b63`. Between `fe9aa98e0` and `718bf0b63` no line of the
  page was removed: protocol, cells, predictions unchanged. The setup-run rule (§Runs) was added after the setup run, which
  served no frame (every dial refused by the origin check): no result could steer it. (m1 below.)
* **Rows are what the page says.** 18 rows a runner, `wt`/`ws` × `none`/`blip`/`lost` × 3, every frame `exact`; both
  `rows.jsonl` byte-identical to the run's artifacts (`cmp`, downloaded 2026-12-23).
* **Recomputed** from the rows (own script): `wt` closes after the cut 0.041–0.184 s (`macos-15`) and 0.062–0.149 s
  (`macos-26`), 12 of 12; `ws` blip served R+0.06–2.11 s, 6 of 6; `ws` lost `FrameTimeoutError` at 15.05–15.12 s, retry
  "session closed" at 25.02–25.10 s from the cut; server logs: 5 + 5 `timed out`. The derived 0.2–0.56 s: `2.1R` 0.103–0.233
  plus `T` 0.098–0.333 s gives 0.20–0.57 s (the page truncates; m2).
* **Sources.** The WebKit `NetworkTransportSessionCocoa.mm` quote is verbatim at `4cdfac945f55` (`waiting` shares a `return`
  with `invalid`; `failed` sends `DidFail`); the EU and Japan quotes, MDN BCD `api.NetworkInformation` `false`, the WWDC22
  10078 opt-in and NWParameters `.handover` texts verbatim (both advocates, re-fetched 2026-12-22/23).
* **CI cell** by §Rules (*CI machines*): a new workflow, push to the row's branch only, `contents: read`, no secret,
  actions pinned by commit. Comment budget ok; `scripts/check_links.py` 3 unresolved, the same 3 on `claude/release-v0`;
  no personal path. Docs and lab only.

## Blocker

**B1. The run cannot tell "Safari closes when the path dies" from "Safari closes at the next send"; the page claims the
first.** `page.js` asks frame 3 as soon as it sees `cutAt` (a 50 ms poll), so every cut round has a send 0.003–0.18 s
after the removal. In 11 of 12 closed rows the close lands 0.002–0.008 s after that ask (e.g. `macos-15` order 0: ask
+0.176 s, close +0.184 s; `macos-26` order 16: +0.096, +0.100). The twelfth (`macos-15` order 4, close +0.066 s, ask +0.101 s)
had frame 2 arrive 0.002 s before the cut, so Safari's own ACK of it was due inside the gap (*theory*: a QUIC receiver
acknowledges within its max ACK delay, 25 ms by default, RFC 9000 §18.2): it too fits a send failing on a removed local
address. So the measured fact is "Safari failed the session at its first send after the address went, 12 of 12". Not
shown, and claimed: "Safari tells the page at once" / "`D_wt` on Safari is about a tenth of a second" (L15, L193–194,
L222–223, L270, L296, and the `docs/transport/design.md` line), and "a 3 s loss ends it as surely as a 20 s one" / "every
short loss costs a re-dial" (L13–15, L197–198, L269–271, L298): a send was made inside every gap; a reader with nothing
in flight, or an outage that keeps the address (no send error at all), was not tested. Fix: correct in place
(`docs/adr/disk-access.md` §2's way) and, for a measured answer, one more cell pre-registered as a dated section: `quiet`
rounds where the page sends nothing from the cut until 1 s after the restore (blip 3 s and lost 20 s, both arms), recording
`closed` and whether the first ask after the restore is served on the same session.

## Majors

* **M1 (native advocate). The saving is a floor written as a ceiling.** L216 calls the moved wait "an upper bound", so
  `(D_wt − D_os) + T + 2.1R` is the least a move saves; L16, L231 ("the most a move saves"), L299 give 0.2–0.56 s as the
  saving. And "a wait whose bulk is the device's own switch" (L221, L260, L280, L301) is not measured: network-change.md §5
  says its rows "cannot split" `S` from `D` (no OS network event). Fix: "at least 0.2–0.56 s, plus an unmeasured share of
  `S + D`, one Android phone's numbers".
* **M2 (native). §4 leaves out the other system modes and the OS's better-path event.** Apple's
  `NWParameters.MultipathServiceType`: `.interactive` "Enable multipath to use other interfaces when the primary interface
  encounters loss or delay."; `.aggregate` "Enable multipath to maximize bandwidth across multiple interfaces."; QUIC
  support for either not documented (WWDC22 shows `.handover` only). `betterPathUpdateHandler`'s documentation describes a
  make-before-break dial on a better path, which L238's "nothing on Wi-Fi back" omits. The URLSession row quotes the
  NWParameters wording, not URLSession's own. Fix: each API's own text; the three modes; better-path for Wi-Fi back.
* **M3 (native). "Not the product's wire" overstates the barrier for Network.framework QUIC** (L239, L262): WebTransport
  over HTTP/3 is framing on QUIC streams and datagrams (`NWProtocolQUIC`, datagrams since iOS 16 per WWDC22), so an
  in-app framing keeps the server's wire with the OS's move; `docs/native/quic.md` §1 already lists in-app WebTransport
  clients. Fix: a fourth row, *theory*, cited.
* **M4 (web). The best re-dial on Safari is short of three things.** (a) Safari has `online`/`offline` events (MDN BCD
  `api.Window.online_event`: Safari "4", iOS "3"); `page.js` recorded them and every row has `online: []`, unreported, and
  this fixture cannot fire them (`en0` stays up). (b) A warm WebSocket beside the session: the page's own run shows it
  riding a 3 s loss, 6 of 6. (c) Resuming a partial frame (`X(F)` against `X(f)`, L224, L232) is the protocol's choice, open
  to a re-dial, not native's alone. Fix: into "what a better re-dial removes", *theory*.
* **M5 (both). A short loss's cost is outside §5's sums.** The run is evidence that, where a send meets the loss, Safari pays
  a whole re-dial for a blip the server would have kept to its 30 s idle timeout (L269 calls this a refuter "off the
  table"); a native connection, or a warm WebSocket, pays the gap. Fix: a separate line in §3 and §5, scoped by B1.

## Minors

* m1. §Runs's setup-or-counted rule was written after the setup run; say so in the page (no frame was served in it).
* m2. 0.2–0.56 s is 0.20–0.57 s; and its denominator 1.6–2.7 s is the lab page's wait without `T` (the viewer's, with `T`, is
  1.7–3.0 s, network-change.md); `T`'s "up to 5 s more if it hangs" tail, which a move never pays, is dropped.
* m3. L184 quotes `en0` `192.168.64.2`, the setup run's; the counted runs' are `.5` (`macos-15`) and `.3` (`macos-26`).
* m4. L48 "on by default for macOS and iOS 27, on 26 only with a late enough OS": Safari 27.2 on macOS 15.8.3 opened every
  session; say what the source gate means for Safari 27 on macOS 15, or that the run contradicts the reading.
* m5. The top summary, the owner's words and the design.md line give "the product's numbers" without "one Android phone,
  Chrome" and "on the re-dial starts at once" without "macOS runners, loopback".
* m6. `docs/lines/transport.md`'s pointer to `../transport/` lost its description to make room; outside the brief, harmless.
