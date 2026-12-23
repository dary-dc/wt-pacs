# QUIC-PART-LEVERS-FIX-2-REVIEW: findings

Blind review (this session wrote none of the work) of `claude/quic-part-levers` at `17b5b91f4` (PR 711) against
`docs/queue/QUIC-PART-LEVERS-FIX-REVIEW/findings.md` N1, 2026-12-23. Diff read: `badf76cfe..17b5b91f4`.

## N1: closed

* §1.5 option 3 now says a TC-assigned socket is re-chosen inside a reuseport group at v6.12, with the path quoted,
  and gives the two ways it can work (sockets outside a reuseport group; a map hand-off the reuseport program reads),
  each with its cost, labelled theory, neither built. The *was* is given. §3's clause moved with it (its *was* given).
  The verdict (back only with steering, only for server CPU) did not move.
* Each new quote re-read at its pin (fetched 2026-12-23 from the kernel's GitHub mirror, tag `v6.12`, and
  rfc-editor.org); every sha256 prefix in the sources table matches the fetched file:
  * `filter.c:7495–7511` (`7c08a0f9164b`): `bpf_sk_assign` sets `skb->sk = sk; skb->destructor = sock_pfree;` (line 7511).
  * `inet_hashtables.h:460–475` (`be728da1a31c`): for UDP, `if (sk->sk_state != TCP_CLOSE) return sk;`, then
    `inet_lookup_reuseport(...)`.
  * `inet_hashtables.c:351–367` (`3f6571db1137`): `if (sk->sk_reuseport) { ... reuseport_select_sock(sk, phash, skb, doff); }`.
  * `udp.c:2425` (`aef73b6f1327`): `sk = inet_steal_sock(net, skb, sizeof(struct udphdr), ...)`.
  * `bpf.h` (`7d67e542c00f`) `struct sk_reuseport_md` (line 6511): `__u32 hash; /* A hash of the packet 4 tuples */` (line 6533).
  * RFC 9000 §9 (`f88aae47f8b1`): "Clients are responsible for initiating all migrations." (line 2678–2679).
* Nothing else changed: the diff touches only §1.5 option 3, five sources-table rows, §3's clause and
  `docs/lines/native.md`'s one entry.
* The line doc on the merged tree (`claude/release-v0` `d38be878b` merged `--no-ff` with `17b5b91f4` in a scratch
  tree, no conflict): `docs/lines/native.md` 9 510 bytes; no line doc over 12 288. Not run here: the rest of the gate
  (docs only).
* PR 711: draft, into `claude/release-v0`, head `17b5b91f4`, body names the correction.

## Minor (wording; gathered at the end, no fix row, per §Rules of this file)

* **m1.** The first way (sockets outside a group) says that without egress restoration "the client sees the server
  move, which RFC 9000 leaves to clients". The same paragraph of §9 is stronger: "If a client receives packets from an
  unknown server address, the client MUST discard these packets." The consequence is a dead connection, not a rule
  nuance; the cost (a third program) is stated rightly.
* **m2.** "The reuseport program's context carries no mark from TC, only "A hash of the packet 4 tuples"" reads as if
  the hash were all it has; `sk_reuseport_md` also carries the packet's bytes (`data`, `data_end`), which is how
  steering reads the ID. True for what TC can pass on; narrower wording: "carries nothing TC wrote".

Ready to merge: `claude/quic-part-levers`, `17b5b91f4`.
