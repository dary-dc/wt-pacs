# POLICER-BUNDLES-REVIEW: findings (2026-12-23)

Blind review (the measure queue's §Reviews) of POLICER-BUNDLES: `claude/policer-bundles` `dbc9e6b8f` (PR 718) and
`claude/policer-bundles-doc` `627471efd` (PR 719). Not merged.

## Checked and right

* **Page before rows**: `rule.md` is `0aae0ff12`, the commit before the cell `1ada637f7`, pushed together; the branch's first
  workflow run (51265161571) was created 06:22:43 UTC, after both (06:22:38). No earlier run on the branch.
* **Rows are what the page says**: 16 arms × 8 rounds = 128 visits a run, Williams order (round 0's sequence read), every arm
  present; H's `nextHopProtocol` `h2`.
* **Numbers recompute**: an independent script over `rows/2026-12-23/rows.jsonl` gives every median, min and max of the result
  table; `read.py` over both runs' rows reproduces `read.txt` byte for byte and the same five verdicts.
* **Tests**: `read_test.py` passes; mutants redone: `ratio >= 3` and the no-overlap clause dropped are killed.
* **The host's chain (theory)**: the quoted `tbf_enqueue`/`tbf_segment`/`netem_dequeue` lines are the reading the setup check
  then measures (HOST 40 of every G3-G24, 560 drops for 560 datagrams lost); the claim stays theory for the host itself.

## B1 (blocker): WIRE is not a policer that judges each packet; it judges each bundle whole

`link.sh` puts WIRE's `matchall action police … mtu 64kb` on `vc`'s ingress. A veth carries a UDP GSO send to its peer as one
skb (the device has `tx-udp-segmentation: on`, `host.txt`), and the police action charges and passes or drops an skb as one
unit. **Measured, in the row's own rows**:

* probe, `probe-WIRE-qdisc.json`: the filter's `rule hit 562` for `Sent 1473684 bytes 1202 pkt`: 562 decisions for 1 202
  datagrams, i.e. 20 × (4 bundles + 24 singles) = 560 skbs (+2), not 1 200 datagrams;
* rounds, `rows.jsonl` WIRE `Wb`: the police's `drops` 8 a visit (median) against the server's `lost` 80 datagrams (median),
  7.2 datagrams a `sendmsg`; `Wbo` (no bundles) 403-426 drops against 409.5 lost, one for one.

So WIRE drops a bundle whole whenever the bucket holds less than the bundle, where a policer on a wire (seeing the bundle's
datagrams one by one, as segmented by the NIC) passes its head and drops its tail. The probe cannot tell the two apart: with
the bucket full before each trial, a 24-datagram send (29.8 kB) fits the 32 kB bucket either way. The same holds for H: TCP's
TSO skbs reach the police whole. The verdict's V2 and both texts ("a policer that passes or drops each packet as it arrives",
"a real line's limiter looks at each packet as it arrives") claim a model the cell did not run. **Theory, not measured**:
per-datagram policing loses no more than whole-bundle policing for the same bucket, so W probably does not collapse there
either; that is a prediction to measure, not the verdict.

Fix: POLICER-BUNDLES-FIX (appended), and its review.

**It bears on POLICER-PROFILE-FIX**: its option (1), a `clsact` egress `police`, runs in `__dev_queue_xmit` before the
device's segmentation, so it too judges bundles whole, and its check ("sends of 3, 7 and 24 datagrams arrive whole with the
bucket full (WIRE's row)") cannot tell. Its needs are moved to POLICER-BUNDLES-FIX-REVIEW done, and its brief notes it.

## Minors

* m1: the mutant `held((("BUNDLE"` → `either((("BUNDLE"` (V1 needing both bundled arms to collapse) survives `read_test.py`:
  no test has V1 with only one pair collapsing.
* m2: BUNDLE `Wb`: 8 of 8 visits ended by the product client's 15 s no-byte deadline, which the rule counts as misses, so V1
  for `bbr` is "not readable". Reported as such; a reader there gets no picture at all, which the plain-words paragraph could say.
