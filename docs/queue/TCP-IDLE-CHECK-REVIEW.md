state: done
started: 2026-12-11 20:08 UTC
heartbeat: 2026-12-11 20:10 UTC
by: kibADvZk
outputs: this file; docs/queue/TCP-IDLE-CHECK-REVIEW/ (rederive.py, rederived.txt, margin-sweep.txt, absolute.txt)
## Resume
2026-12-11 20:10 UTC: done, no blocker. Nothing to resume. TCP-IDLE-ADOPT's need (this review done, no blocker open) is met.
## Result

Read blind against TCP-IDLE-CHECK's rule (status file `e53617f9c`), its rows (`TCP-IDLE-CHECK/rows.txt`, run 48854076755) and
switch log. **No blocker.** The reading stands as written.

1. **The rule before the first row** (*measured*, git): the rule at `36c1cdc3a` (2026-12-11 12:15 UTC), its amendment at
   `0dbb4e044` (12:18 UTC); the first row's `t0` 1797015886367 (19:04:46 UTC). The Rule section is byte-equal from
   `0dbb4e044` to `e53617f9c`; the reader changed once after the run (`9a75deda0`: a line without a time is skipped), a parse fix
   that leaves every timed line's reading unchanged.
2. **Read-backs per block** (*measured*, `switch.log`): blocks 0-6 read every namespace (host, `wt-pacs-web-1`, `-server-1`,
   `-h3`) at the set value at both ends, none absent; block 7 has no end read (cut by the stop) and is dropped. The stop's
   `end` line reads 1 in all four.
3. **Rows re-derived** with this review's own script (`rederive.py`, written from the rule's text before reading `idle_read.py`;
   `rederived.txt`): the same rounds kept (10 at 0, 13 at 1), every E and its verdict equal to `reading.txt` to 0.1 % in the
   point and within one resample's step at the ends. C2a5: WS E −61.3 % [−72.0, −54.3], H2 −58.4 % [−67.6, −50.6], m 30.2 %,
   both **lower**, X ÷ W at 0 not worse: **the idle cost goes away**. C2a: WS −38.1 %, H2 −32.2 % against m 34.7 %: **not
   decided**. C2r: not decided, inside ±8 % both. The script checked by intervention: the log's settings swapped turn both C2a5
   E to **higher** (+158 %, +141 %); a planted read-back mismatch drops its blocks.
4. **The placebo's floor against the claim**: WW ÷ W moved +17.3 % [+0.1, +30.2] on C2a5. In absolute medians
   (`absolute.txt`) W and WW moved in opposite directions (−7.1 %, +11.8 %): two QUIC arms disagreeing at 10 and 13 rounds,
   not a common drift. WS and H2 fell −62.2 % and −63.5 % in absolute terms, so the claim does not rest on W's ratio. C2a5's
   upper ends (−54.3 %, −50.6 %) clear the floor by 20 points or more.
5. **Clock margin** (`margin-sweep.txt`): kept rounds identical from 0 to 5 s; at 10 s one round drops and both C2a5 verdicts
   hold; at 15 s the 0 arm has 7 rounds (under the rule's 8). A clock error under about 10 s cannot change the verdict.

**Minor, no fix row** (each a wording or record, the reading unaffected):
* m1: the rule's procedure step 3 and its allowance read the host's clock offset at start and end; no offset value is recorded
  (the Resume says "NTP-synchronized"). Item 5 bounds what it could change.
* n1: Result item 1 says "8 outside a kept block (round 0, the straddles, block 7)": round 0 lies inside block 0 and is dropped
  as the warm-up; the straddles are rounds 3, 7, 11, 16, 21, 25 and block 7 holds 30, 31: 8 outside plus round 0, 9 dropped of 32.
* n2: `reading.txt`'s first line says "blocks dropped for a read-back: 1"; block 7 was dropped for being cut short (no end read).
* n3: the A/A at 0 on C2a5 is [−5.5, +15.6] in `reading.txt`, [−5.5, +13.1] here: two resamplers at n = 10; no verdict moves.

**Fixtures and limits** (TCP-IDLE-CHECK's, unchanged): `dbts_b1` frames 0-15 (34 277 351 B) and 40 (2 123 432 B); one
GitHub-hosted runner (4 vCPU, software GL, AWS us-west-2), one path, one evening; the host 2 vCPU, its path's cap about
53 Mbit/s each way (binds C2r; the asks under a second); **one run**, so the verdict is one run's. Never a phone, a radio, a
UDP-blocked network, Firefox or Safari. This review re-read rows; it ran nothing against the host. No line doc changed: the
review's findings live here, and `docs/lines/transport.md` is not on `claude/work-ledger`.

**For the owner, in plain words**: I checked the test that turned off TCP's "slow down again after a pause" setting, without
trusting its own scripts. The rule was written seven hours before the first measurement and never changed; the setting really
was off or on in every place it had to be, checked at the start and end of every five-minute block; and my own count of the
same rows gives the same answer. After 5 seconds of silence, both TCP fallbacks lost their penalty (about 1.5 s down to about
0.6 s, level with WebTransport) when the setting was off. The control arm wobbled, but the two WebTransport arms wobbled in
opposite directions, which is noise, and the effect is three times the wobble. After 1 second, the gain is likely real but
smaller than this run's noise, so it stays undecided. It is still one run on one path: TCP-IDLE-ADOPT, next, repeats it with
the change in the deploy and adds a lossy link to see what the burst after a pause costs.
