# ZERO-RTT-SERVER-COST-REVIEW: findings

Blind review (this session wrote none of the work), 2026-12-25, of `claude/zero-rtt-server-cost` at `3fc01819f` (draft
PR 857 into `claude/release-v0`) against its brief and the row's Plan in `docs/queue-measure-2026-12-22.md`. Replay
attacked first, then "tokens alone give it", as the brief asks. Sources read in the crates the branch's `Cargo.lock`
resolves: rustls 0.23.46, quinn 0.11.11 and quinn-proto 0.11.19 (patched copies, as built under `target/`).

## What was rerun

* **The five tests and the refusal's test**, `cargo test --locked --lib` in `server/` at `3fc01819f`: all six pass.
* **The table**, `lab/scripts/zero_rtt_summary.py` on `rows.jsonl`: identical to the page's, line for line; 225 rows,
  0 failed; 5 rounds × 5 arms × 9 cells; arms in a seeded order each round (`tokens` ran first in 4 of 5: seeded, and
  harmless for counts, not times).
* **Pushed before the run:** the protocol at `d75905378` (01:26 UTC); the run began 01:29 (its Resume); the page's
  Protocol and Predictions are unchanged from `d75905378` to `41cd213c6` (only additions). `zero_rtt_cells.sh` changed
  at `9b204577b` (01:27, seeds as strings), after the protocol and before the run: n2.
* **Mutants** (`mutants.diff`): A, the refusal removed, killed. **B, only the first early message gated, survived.**

## Replay

Confirmed from source (*source*, quoted):

* A ticket resumes once. `attempt_tls13_ticket_decryption`: `self.config.session_storage.take(ticket)`
  (`rustls/src/server/tls13.rs:129–133`), and early data is never accepted with stateless tickets: `let
  early_data_configured = config.max_early_data_size > 0 && !config.ticketer.enabled();` (`:671`); a ticket's ALPN must
  match (`:698`). wtransport's `build_default_tls_config` sets no ticketer, so rustls's default store holds: 
  `session_storage: handy::ServerSessionMemoryCache::new(256)`, `send_tls13_tickets: 2` (`server/builder.rs:112`, `:122`).
* A token validates once and only from its IP: `if ip != remote_address.ip() { return Ok(unvalidated); }` and
  `.log.check_and_insert(retry.nonce, issued, ...)` (`quinn-proto/src/token.rs:166–180`); `DEFAULT_MAX_BYTES: usize =
  10 << 20` (`bloom_token_log.rs:252`).

The page's bounds (5 100 B without a token; the first window, 240 000 B, to the token's own IP with one; 10 MB for 30 s
in memory) stand as derived.

**B1. The gate fails open when the handshake ends without completing, and its test misses mutant B.**
`serve_raw`'s reader lifts the gate on `Some(Some(_)) => handshake = None`. quinn resolves `ZeroRttAccepted` to `false`
when the connection ends before it is established: `if let Some(x) = self.on_connected.take() { let _ = x.send(false); }`
in `terminate` (`quinn/src/connection.rs:1224–1226`), and a replay's connection always ends that way (it cannot finish the
handshake; it ends at the idle timeout). Read after that, a message is taken ungated; quinn hands out data already
buffered before it reports the lost connection (`recv_stream.rs:384–395`: `ReadStatus::Failed(read, Blocked)` checks
`conn.error` only when nothing was read). Reaching it needs a later message still buffered when the reader resumes at
the timeout (the reader waits in `forward` while the asks' channel is full) (*theory*, not shown). Today it serves
nothing: the connection is gone, so every send fails. But the page's verdict rests on this rule ("built and tested now,
so a message that changes state, or a credential, cannot ride 0-RTT unnoticed"), and the rule is exactly what has to
hold once such a message exists. Separately, `only_a_read_is_taken_from_early_data` sends `[EndStream, RequestFrame]`,
so it checks only the first message: mutant B (gate the first message only) passes it. **Fix:** lift the gate on
`Some(Some(true))` alone; a test whose early flight is a read *then* a non-read, and which kills B. Lines: about the same.

## "Tokens alone give it"

Holds in its fixture. Recomputed: `tokens` crowded 2.03 against `base` 3.03–3.04 on every byte of every frame;
`tokens` used and new equal to `base`. Without early data the ask leaves after the client's Handshake flight, which
validates the address anyway (RFC 9000 §8.1), so a token can only spare the Retry: the page's reading is right.
Scope, not a defect: "crowded" was made as half the per-address bound (8 of 16 from one address); the server's
`crowded()` is also true at half the bound in all (`admission.rs`, test `half_of_either_bound_taken_is_crowded`), same
code path, not run.

**M1. "WebTransport and the WebSocket unchanged" and "none for a browser" are not what was built.** Change 1 sets
`tls.max_early_data_size` on the one rustls config the whole endpoint shares, so every ALPN's tickets now allow early
data, WebTransport's included (the page says so in §Replay, against its own line 4 and Verdict "no change to the
WebTransport path"). Change 3 is endpoint-wide too: quinn sends `NEW_TOKEN` to every connection, so a browser that
keeps tokens would also be spared a crowded server's Retry, which would be a gain for the browser, not none (*theory*;
whether the browser keeps and sends them is not read). The brief asked for the native ALPN only; with one endpoint that
is not available for 1 or 3 without a second endpoint (`Incoming` learns the ALPN only after `accept`). **Fix:** say it
in place: what reaches the WebTransport path, why it is safe (wtransport reads the CONNECT only after the handshake;
a restart empties the ticket store, so no early data outlives a change of SETTINGS, RFC 9114 §7.2.4.2), and the
browser's gain as not measured.

**M2. The gain lasts about 128 dials.** The ticket store is 256 places for the whole server and each handshake, a
resumed one too, puts two tickets in it (sources above): a reader's ticket is gone once about 128 other dials have come
since (*derived*). The page names "the store's 256 places full" as a fallback, but its Gain, its Recommended and the
plain-prose paragraph do not: on a server with readers, a reader returning after a busy hour gains nothing. Raising the
store is one line and some hundreds of bytes a place (*not measured*). **Fix:** name it in the Gain and the owner's
paragraph, as one of the inputs the recommendation is provisional on, with the store's size as the lever.

**M3. The regression cell is the common phone case.** `early` (tickets and early data, no valid token) is what `all`
becomes for a phone whose address changed since its last visit, which the Limits call common. Its 262 144 B frame read
4.95 used and 5.26 crowded against `base`'s 4.27 and 5.05 (5 rows, ranges overlapping: 4.28–7.78 against 4.01–4.97):
not shown to be a regression, not shown not to be. **Fix:** the verdict names this cell as owed before adoption, not
only in §Results.

## Minors (wording; gathered later, no fix row of their own)

* m1. `server/Cargo.toml`'s comment says the tokens are "sent and checked once each": they are sent two a connection
  (quinn's default) and checked once each; "checked once each" is enough.
* n1. Change 2's row says "27 added, 6 removed"; `git diff 1671b667d f3f2ae70f` reads 140 added, 7 removed in its two files,
  tests included; the product lines alone were not recounted to the line.
* n2. The protocol names `zero_rtt_cells.sh`, changed (seeds as strings) one minute after the protocol's push and
  before the run; name `9b204577b` as the script the run used.

## Simpler form looked for

The gate is already the small form (one function, a match in the reader). Change 1 and 3 have no smaller form on one
endpoint. None found.

## Verdict

Not ready to merge as it stands: B1 is a fix to the code (one match arm and a test), M1–M3 to the page. The counts and
the replay bounds stand. Fix row ZERO-RTT-SERVER-COST-FIX and its review appended to `docs/queue-measure-2026-12-22.md`.
The branch is not merged in any case: the owner decides.
