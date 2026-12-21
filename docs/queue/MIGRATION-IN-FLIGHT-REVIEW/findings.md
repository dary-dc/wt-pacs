# MIGRATION-IN-FLIGHT-REVIEW: findings

Blind review, 2026-12-21 15:12–15:50 UTC, of `docs/transport/evidence/migration-mechanics.md` §5 on
`claude/migration-mechanics` at `ced06ed09` (PR 579), against MIGRATION-IN-FLIGHT's brief and its `## Plan`.
Nothing run; a reading of documents and code.

## What was checked, and held

* **Sources re-fetched 2026-12-21 15:12 UTC**: RFC 9000 (sha256 `f88aae47f8b1`) and RFC 9002 (`3a8a54eea1ad`), the
  prefixes the file gives; quinn-proto 0.11.18 (`a9746dbde176`) and 0.11.19 (`0e750cca55fe`) from crates.io, the
  prefixes the file gives; `Cargo.lock` pins 0.11.18 on `claude/migration-mechanics`, 0.11.19 on `claude/release-v0`.
* **All 17 quotes verbatim**, each in the section named (RFC 9000 §2, §2.2 ×2, §9.4 ×2, §13, §13.3 ×2; RFC 9002
  §6.1 ×2, §6.1.1, §6.1.2 ×2, §6.2, §6.2.1, §6.2.2), whitespace and page breaks normalised. "RFC 9002 §9 is its
  references": true.
* **Every quinn 0.11.18 line named** reads as claimed: `connection/mod.rs` :3046–3057, :3066, :3072, :3099, :1695,
  :1700, :1727, :1791, :1806, :1923, :3733; `paths.rs` :102, :131, :159, :181, :303; `config/transport.rs` :381, :383;
  `send_buffer.rs` :97; `streams/state.rs` :613, :728; `assembler.rs` :60–73. `diff -r` of 0.11.18 and 0.11.19:
  `config/transport.rs`, `connection/mod.rs`, `packet_builder.rs`, `streams/state.rs` (two stream-limit checks),
  `endpoint.rs` and tests; none of the functions read. The file's account holds.
* **Derivations redone** (*derived*): `333 + 4 × 166.5 + 25 = 1 024` ms; `n = ⌈log₂(262 144/12 000 + 1)⌉ = ⌈4.51⌉ = 5`
  (cumulative 12k, 36k, 84k, 180k, 372k B); `(n+1)·R + d = 6R + d`; every cell of the table from `R` = 49–62–111 and
  33–37–48 ms; quinn's 12 000 B is `14720.clamp(2·1200, 10·1200)` (`congestion/cubic.rs:266`). The RTT band, 28.7–29.0 s,
  191–397 ms and 2.1–2.5 R match `network-change.md` §5 on `claude/network-change-theory`.
* **Client at `ea5173268`**: `landed`'s guard and quote, `fillHandlers` (`downloader.js:560` and its comment),
  `watch` (:586), `deadlines.stallMs` 3 000, `retire`'s epoch, `resume` → `reaskOwed`, `consumer.js`'s one waiter per
  index, `frame-session.ts` `deliver`: as described. The server at `ea5173268`: `--stream-mode` default `shared`
  (`server/src/transport/server.rs:49`), `link.rs` `Media::send`, `ask_priority`'s quote: as described.

## Blocker

**B1. §5(c), and what rests on it, describe a server the release no longer runs.** The file reads the server at
`ea5173268` and says "on `claude/release-v0` the same lines differ only in dropping the generation check beside the
epoch check (`downloader.js`), which changes nothing below". True of the client functions read (`landed`,
`fillHandlers`, `issueFill`, `watch`, `lost`, `retire`, `resume`, `connect`); **false of the server**. On
`claude/release-v0` (`0318beb2d`) `server/src/transport/stream_mode.rs` does not exist and `link.rs` reads "A uni
stream a frame, every ask's ranked above every fill's. `docs/adr/stream-shape.md`." (`struct Media`, :46);
`docs/adr/stream-shape.md` there: "**Superseded 2026-12-02** … one stream a frame, every ask ranked above the fill, is
the only shape; `--stream-mode` is removed … **Adopted 2026-12-11** … the release ships ranked streams." So on the
release, the product MIGRATING-CLIENT-DESIGN starts from (`claude/release-v0`):
* "under the default `--stream-mode shared` … **nothing can overtake**" is false: every frame is its own stream, and
  by the file's own (b) a later frame can complete before one begun on the old path;
* an ask outranks every fill (`take_ask_priority`), so an ask written after the move goes before a lost fill frame's
  retransmission, not only within "that first round trip" ((b)'s last sentence); earlier fills outrank later ones
  (`fill_priority`, the renamed `ask_priority`);
* "the one order assumption … matters only under `per-frame`" (§5(c), §Fixtures) and "re-sends bytes under per-frame
  only" (the Result) apply to the release's only shape: when a run's last frame overtakes an earlier one, the next
  fill starts at the earlier frame and it is sent again (*derived*, as the file derives it for `per-frame`);
* the plain-words paragraph — "Our server sends all pictures of a session one after another on one stream, so none
  can overtake another" — is wrong for the release.
The verdict "a move delays, breaks nothing" may well survive (the client keys by index, drops second copies, and the
release's `landed` and `fillHandlers` are the same), but it must be re-derived on the release's server, not on a shape
the release removed. *Fix*: read the server at `claude/release-v0`'s tip (or say why `claude/migration-official`'s is
the one meant, and then say the release differs), rewrite (b)'s last sentence, (c), §Fixtures' line and the
plain-words paragraph; correct the Result.

## Minor

**m1. The PTO times assume no backoff carried over.** "the PTO fires at 1 024 ms, then 2 048 ms" and (c)'s "two lost
probes on the new path, 1 024 + 2 048 ms" take `pto_count` = 0 at the move. quinn's `pto_count` is one per connection,
not per path (`connection/mod.rs:224`), multiplies the PTO (`pto_time_and_space`, :1835, `2^pto_count`), is raised by
each PTO fired on the dead old path (:1691) and is reset only by an ACK that newly acknowledges a packet
(`on_ack_received` returns early on none, :1502–1503; the reset at :1561–1562). Say the condition, or that a client
whose first new-path packet acknowledges nothing new inherits the old path's backoff (*derived*).

**m2. (a) models the lost tail only.** The client's first packet from the new address carries its ACK frames; quinn
processes them before `migrate` (:3057 runs after the frames), with the old path's RTT. Old-path packets lost **below**
the client's highest-received one are therefore declared lost at `t₀ + R/2`, not `t₀ + 3R/2 + d`, and their
retransmission can start a round trip sooner, within the amplification limit (*derived*). One sentence suffices;
the tail case, the usual one on a Wi-Fi loss, is right as written.

**m3. The window growth names no controller.** "the window doubles each round" is labelled *theory*, but the
controller is not named: `claude/migration-mechanics`' default is `CubicRestart`, `claude/release-v0`'s is `Bbr`
(`server/src/transport/tuning.rs`, `#[default]`); both start at 12 000 B. Name it, and keep the doubling *theory* for
BBR's startup.

## Nits

**n1.** (d): the fill is not asked after the dial; it rides the session URL (`connect`: "The range is known here, so
it rides the session URL and is served behind the accept rather than a round trip later"), so only `reaskOwed`'s asks
pay the extra `R`. **n2.** (c): `deadlines.stallMs` is 3 s only until the first stall; `watch` doubles `quietMs` at
each one and nothing resets it (`downloader.js:592`, :778). **n3.** At `ea5173268`, (c) omits the lab lever
`--ask-stream-priority` (`SharedAsksApart`: asks on a second uni of their own); moot once B1 reads the release.

## Verdict

One blocker (B1), three minor, three nits. Every quote and every quinn claim holds; the derivations reproduce. Not
merged. MIGRATION-IN-FLIGHT-FIX and its review are appended to `docs/queue-network-change-2026-12-20.md`.
