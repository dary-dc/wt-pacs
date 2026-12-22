# HTJ2K-TRANSPORTS-PROTOCOL-FIX-REVIEW: findings

Reviewed 2026-12-22 by a session that wrote neither the page, its review nor its fix. Read: `git diff 45e2d69a3 97962bda9`
on `claude/htj2k-transports` (the fix commit; it touches `docs/transport/evidence/exact-frames-under-loss.md` only),
against `docs/queue/HTJ2K-TRANSPORTS-PROTOCOL-REVIEW/findings.md` and the code each finding cites. Nothing was run:
a protocol review, no counted row exists.

**Verdict: every blocker closed, every minor handled, nothing else changed. Ready to run: `claude/htj2k-transports`, `97962bda9`.**

## Blockers

* **B1 closed.** Check 2 now owes a TUN-plane drop log (one line per model drop, direction, arrival index) to the build,
  quotes the refusal verbatim (`link_impair.py:793`, checked), and adds a mutant: a one-direction log fails the
  line-count-equals-tally check. The tally strings it names (`tun client->server … lost`, `server->client … lost`) are the
  relay's (`link_impair.py:715-716`, checked).
* **B2 closed.** One relay process a visit, its seed drawn per visit from (form, run, round, arm, visit kind) and written in
  the row; no two visits share a draw, WT and WT′ included. Owed by the build too.
* **B3 closed.** A visit past its timeout is `TIMEOUT`, counted against its arm at the timeout (a lower bound, ranked
  slowest; WT timed out makes the round's other ratios upper bounds); counts printed. `VOID` is machine faults only and
  checks 1-3 (checks 4-5 stop the run, unchanged). The timeout's owner is fixed: 3× the slowest arm's pilot median, per
  form and visit kind.
* **B4 closed.** B split into B-H2 (a stock server, `bbr` and `tcp_notsent_lowat` 16 kB named as conditions) and B-H3 (a
  `GET` path inside this server on its quinn controller, not a stock server), each with what it leads to; §10 says so.

## Minor

* m1 WS's J band ×1.5-2.0, derived from `send_frame` feeding a whole frame and flushing (`websocket.rs:53-60`, checked):
  J ≈ 1.7 s against WT's 0.95-1.1 s gives ×1.55-1.79, inside the band (derived). The `notsent_lowat` rationale rewritten.
* m2 the build list now owes nginx's one file and offset index, `Range` in the carrier and on the quinn path
  (`lab_get.rs` `route` on `claude/transport-arms`, checked), the `GET` endpoint's controller in the banner.
* m3 the `bbr` write named, read back, the pilot's first check; refusal stops the TCP arms on that machine.
* m4 refutation now: a TCP arm's G above its band's top on a `b` form (×1.4 `b3-150`, ×1.10 otherwise); unnamed forms
  take the `c`/`r` band. Consistent with the table (columns F, G, J).
* m5 JF required for B-H2 and B-H3 (§1, §6, §8). m6 `aa_rule.py`'s words throughout (`:84-85`, checked).
  m7 "each way", tally per direction. m8 §6.6 pinned to `claude/transport-design` `dd7548948` (figures 0.501-0.682 and
  0.525-0.548 found there at l. 561, 563).

## Nit (no fix row; changes no verdict)

* **n1** §1: B-H3's row says "and not B-H2", the next line "B-H2 and B-H3 can both hold; B-H2 is then the one reported
  first". Either reading reports B-H2 when both tie; the run reports both lines when both hold.

## For the owner, in plain words

The four problems the first review found are fixed on the page: burst losses can now be checked, every visit gets its
own random losses, stalled loads count against whoever stalled, and a tie by the HTTP/3 contender is no longer read as
"an ordinary server would do". The smaller points are fixed too. The plan is ready to run as written.
