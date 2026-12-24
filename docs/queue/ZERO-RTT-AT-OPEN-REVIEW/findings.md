# ZERO-RTT-AT-OPEN-REVIEW: findings

Reviewed 2026-12-24 23:50–00:00 UTC, blind (this session wrote none of ZERO-RTT-AT-OPEN, `decision.md` or `reconnect-0rtt`).
The work under review: `f660573ca` (`docs/app/decision.md`) and `d9fb13c86` (`docs/lines/app.md`) on
`claude/native-transport-decision`, PR 823 (draft into `claude/app-options`). Nothing was built or run, so there are no
tests to rerun and no mutants to redo; the review rereads the reading.

**Verdict: no blocker. Ready to merge: `claude/native-transport-decision`, `d9fb13c86`** (this row's change; the branch's
later commits, `08b7191b8`'s successors `fe084e836` to `15ffc0496`, are other rows' and carry their own reviews). Not merged, per the brief.

## What was checked, and how

* **Scope** (*read*, `git show`). `f660573ca` changes three hunks of `decision.md`: the table's row 3, §3's bullets, and
  §Owed item 7 (added). `d9fb13c86` changes two lines of `docs/lines/app.md`. Nothing else. Holds.
* **Quotes at their pins** (*source*). `reconnect-0rtt.md` is the same blob at `d90d0e217` and `claude/reconnect-0rtt`'s tip
  (`7b18d487b`); there §(a) line 86, "| 0-RTT request with a token valid for this IP | 1, no cap | theory |", verbatim; §(d) item 1,
  a stateful ticket lives "`24 * 60 * 60`" s (24 h); §(e) the `R` columns 49–111 ms and 33–48 ms and "`F` > 12 000 B ≫ `A` ≈ 3.3 KB".
  `quic-compared.md` §8.1, "T_first = H × RTT + RTT + T_xfer(F)        H = 1 on a fresh connection, 0 with 0-RTT and an address
  token", verbatim. `network-change.md` §5's table: "the reader's longest wait | 1 625 – 1 697 – 2 668 ms | 251 – 459 – 647 ms",
  and "the old session's last frame before `resumedAt` | 2 221–3 343 ms before | 970–1 179 ms before". `docs/ingest/metadata-draft.md`
  line 141, "Today's cold open, measured (headless Chromium, …)". All found.
* **quinn-proto 0.11.19** (crates.io tarball, sha256 `0e750cca…befbe`; the version in `claude/release-v0`'s `Cargo.lock`), read:
  * `token.rs:166–180`: a validation token is refused (`Ok(unvalidated)`) when `ip != remote_address.ip()`, when
    `issued + lifetime < now`, or when the log's `check_and_insert` fails. So a token holds for the issuing IP only (the IP alone,
    any port), and only once with `BloomTokenLog`; `NoneTokenLog` (no `bloom`) refuses every token (`token.rs:72–75`).
  * `config/mod.rs:531`: `lifetime: Duration::from_secs(2 * 7 * 24 * 60 * 60)`, two weeks; `sent` is 2 with `bloom`, 0 without.
  * `token_memory_cache.rs:42–45`: "Defaults to a maximum of 256 servers and 2 tokens per server"; `take` pops a token (single use).
  * `config/transport.rs:366–379`: `STREAM_RWND = 12 500 000 / 1000 × 100 = 1 250 000`; `send_window = 8 × STREAM_RWND` = 10 MB.
  * `connection/streams/state.rs:841–845`: `write_limit = (max_data − data_sent).min(send_window − buffered_data)`.
* **Numbers** (*derived*, recomputed). 33–111 ms is the union of the two paths' `R`. 49 / 2 668 = 1.8 %, 111 / 1 625 = 6.8 %: "2–7 %"
  holds against the reader's longest wait at Wi-Fi lost (`reconnect-0rtt` §(e)'s 2–8 % is against another band, the lab's
  1.43–2.65 s; both stated with their denominators, so no conflict). Back to Wi-Fi the old session served to 970–1 179 ms before
  the new was ready: "about 1 s" holds. `T_first` with `H = 1` gives `2R` to the first byte, `R` with 0-RTT and a token: "at most
  half" holds (*theory*).
* **The findings closed.** M2: the open on a used address has its case, "not now" provisional on two named unknowns, owed as §Owed 7.
  m2: "three server changes" in row 3 and §3. m1: the replay's cost to the send window and the 30 s timeout. M1 and n1: a clause each. Closed.
* **The line-doc size step** on a scratch merge onto `claude/app-options` (`--no-ff`, clean, of `d9fb13c86` and of the tip
  `15ffc0496`): every line doc ≤ 12 288 B (`docs/lines/app.md` 3 783 B and 4 497 B). Green.

## Findings (minors and nits for the gathering row; no fix row)

* **m1: tokens end with the server's process too, and this is a fourth server change if they are to outlast it.** The page says
  "the server's stateful tickets end with its process". So do its tokens: the server builds `quinn::ServerConfig::with_crypto`
  (`server/src/transport/server.rs:298` on `claude/release-v0`), which "Uses a randomized handshake token key"
  (`config/mod.rs:395–408`), so every token fails to decrypt after a restart or a deploy; and `BloomTokenLog` is in memory, so a
  persisted key would need its log kept too or reuse is open for a token's two weeks (*source*, read; *theory* as a whole). It
  narrows "opens on an address used before with its stores alive" to the server's uptime as well; the verdict does not move.
* **m2: two places outside the brief's scope still say otherwise.** §1's mechanism table, row **0-RTT**: "two server changes";
  "For the owner" (line 42): "needs a server change and saves at most a tenth of a second on a quiet server" (one `R` at the open is
  33–111 ms, so the second half holds; the first is singular). The brief kept the row to §3, row 3 and §Owed; one clause each.
* **n1:** §Owed 7 says "on a Wi-Fi it used before"; the token is by the public IP the server sees, which a network keeps only
  as long as its NAT does (a carrier's shared NAT may not). §3 says "address", which is right.

## Fixtures and limits

Nothing run. Sources: the repository at `f660573ca`, `d9fb13c86`, `15ffc0496`, `d90d0e217`, `claude/release-v0` and
`claude/app-options` (fetched 2026-12-24 23:47 UTC); quinn-proto 0.11.19 as published on crates.io, read 2026-12-24. Every time is
the page's arithmetic on the 2026-12-10 phone rows (one phone, an S23, Chrome, one host, a quiet server); nothing here is measured.

## For the owner, in plain words

The decision page now says the one place 0-RTT could matter: opening the app again on a network it used before, where the first
picture could arrive one round trip (a few tens of milliseconds to a tenth of a second) sooner. Every quote and number in the
correction checks out against its source and against the QUIC library's code. "Not now" stands, but only provisionally, because
nobody has timed an app opening on a phone. One fact to add: the server forgets its tokens when it restarts, so a deploy also
resets the benefit. Two older sentences outside the corrected section still say "two server changes"; they are wording, left for
the end-of-file tidy-up.
