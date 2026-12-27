# RELAY-BYTES-BALANCE-REVIEW: findings

2026-12-27, blind (this session wrote none of RELAY-BYTES-BALANCE). Reviewed: `claude/relay-bytes-balance` `b934dbec1`
(draft PR 1057, into `claude/first-flight-pause-short-queue`), `docs/queue/RELAY-BYTES-BALANCE/page.md` and the
in-place corrections `dffbd8027` on `claude/work-ledger`.

*Fixtures and limits:* one cloud container (4 cores), headless Chromium, the userspace relay on loopback with
`run.mjs`'s cellular link (its queue as every row on file had it, 100 ms of the link), one server build
(`edf816bd5`, release), `fixture.py`'s 64-frame synthetic series (61 858 122 B), one round, `open` and `jump`, arms
`cubic-restart` (no flag, named `next` here) and `bbr`. Behaviour and byte counts only; no time quoted.

## 1. The three counts, from one visit (measured)

`run.mjs` at `b934dbec1`, its server wrapped to keep its output (review only, not committed): the server already logs
`session path ... sent= lost= datagrams_tx=` once per session (`server/src/transport/server.rs` `report_path`), which
the brief's step 2 asked for and the parent row did not read. Rows: `visit-rows.jsonl`; server lines: `server-logs.txt`.

| visit | server: packets sent, lost (quinn) | relay: delivered + overflowed packets | relay overflowed bytes | kernel drops |
|---|---|---|---|---|
| `bbr` open | 87 026 (datagrams 87 026), lost 42 789 | 44 237 + 42 789 = **87 026** | 62 108 606 | 0 |
| `cubic-restart` open | (no line: the session outlived the visit) | 43 393 + 1 858 | 2 697 816 (= 1 858 × 1 452) | 0 |

In the one visit whose server line was written, the three agree exactly: every datagram the server sent reached the
relay, and quinn's lost count is the relay's overflow count. Three of four servers were killed before their session's
close, so wrote no line; that leaves `cubic-restart`'s sent unchecked against the server (its relay counts agree with
each other as in the parent's drop-log pass).

Sent ÷ needed from these rows (`summary.py`): `cubic-restart` 1.06 open, 1.13 jump (the parent's 1.06, 1.13);
`bbr` 2.02 open, 1.32 jump (the parent's one round: 1.82, 1.51).

## 2. The fix's test, mutated (measured)

`link_impair_check.sh` at `b934dbec1`: bytes delivered 15 000, sent 500 000, ok. Mutant (`Pipe.offer`'s overflow no
longer adds to `bytes[2]`): sent 15 000, **FAIL**. Restored: ok. The same three or four other checks fail with and
without the change (Gilbert-Elliott delivered, survivors on the 1 200 kbit trace, the neighbour's time, once the
self-timing p99), on a container also building; none touches the code changed.

## 3. Every corrected figure, recomputed (derived)

An independent script (`recompute-mine.py`, void rows left out) over every row file at `2af1a74c7` gives every cell of
the page's table and of the three corrected pages, to the hundredth, but one: cellular v0's scroll is 1.76 over its
4 counted visits where the page gives 1.74 over 5 (the parent's `recompute.py` counts a void row). No range quoted moves.

## 4. Code

Simplest form: yes. `Pipe` already kept the four byte counts; the udp plane only prints them, and `sentPerNeeded` is
accepted plus dropped bytes. Nothing outside `lab/` and the line doc changed. Comment budget ok on the merged tree.

## Minors (no fix row, per the rules of this file)

* **m1** The brief's step 2 asked for the server's own sent and lost counters; the server already prints them
  (`session path`), and §1 here reads them. The page should say it set the kernel's count in their place.
* **m2** `kernelDrops` is `/proc/net/snmp`'s `Udp: RcvbufErrors`, the whole network namespace's (browser and server
  sockets too); the page calls it the relay's socket buffer. An upper bound, 0 in every row, so nothing moves.
* **m3** The new check covers the client→server half of the bytes line; `run.mjs` reads the server→client half, which
  no test pins (a swapped pair in the format string passes the check). §1 shows that half right in a real visit.
* **m4** `bbr`'s measured sent ÷ needed is wider than the page's "1.5–1.8 (measured, one round)": 1.32–2.02 in this
  round. `bbr` is no candidate; no verdict moves.
* **m5** v0 scroll 1.74 counts a void row (§3).
* **Merge** `b934dbec1` no longer merges clean onto `claude/first-flight-pause-short-queue`'s new tip `3068beca8`: one
  conflict in `lab/release-whole/README.md`'s table, resolved by keeping both sides (this branch's
  `relay-bytes-balance.jsonl` line, the base's two corrected short-queue lines). On that merged tree: comment budget
  ok, line docs ok, `node --check run.mjs` ok, `summary.py` reproduces the page's second-pass table, the new check
  passes. `scripts/gate.sh --quick` stops at `check_links.py` on three links in `docs/av1/queue.md` and
  `docs/cloud-queue.md`, which the base fails too (four there: the fix resolves the fourth), so the later gate steps
  did not run here (`gate.log`). CI did not run.

## Verdict

The parent's cause stands: both counts were bytes delivered past the relay's queue, and the server's own counters now
confirm it for one visit. The fix is the simplest form and its test catches its mutant. Every corrected figure
recomputes.

ready to merge: claude/relay-bytes-balance, b934dbec1 (into claude/first-flight-pause-short-queue, the README table's
conflict resolved by keeping both sides).

**For the owner, in plain words:** I checked the earlier finding three ways. The server's own record of what it sent
matches what the test network received plus what it threw away, packet for packet, so the corrected figures are real:
the release candidate sends about 6 % more than the picture needs on a fresh visit and 13 % on a jump; the older
controllers up to about twice. The repair to the test rig is small and its test works. Nothing for you to decide.
