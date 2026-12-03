state: done
started: 2026-12-01 14:13 UTC
heartbeat: 2026-12-01 14:37 UTC
by: xR4w86ti
outputs: claude/cache-arms bef0b652 (fill keys ce0e6706; rows lab/cache-arms/rows/chromium-1201/, 6 keys + W;
  README §Fills; docs/lines/client.md); no PR (the brief asks none)
## Protocol (written 2026-12-01 14:17 UTC, before any counted run)
Rig: claude/cache-arms lab/cache-arms (cache-plan.md §8 rig), cell L, Chromium 158 headless, this 4-vCPU cloud
container, throttle 1, pilot-chromium.json (OPFS-ASYNC group=8MiB&inflight=3&read=sync; OPFS-SYNC default).
Change to the rig (only this): --size takes a fill key; L then feeds one timed DBT volume, held 4 + its frames, at
its loopback fill rate. Rates derived from source: loopback fills 1.7 / 4.6 / 2.0 s for dbts_a1-q8-g8-cut,
dbts_b1-q8-g8, dbts_c1-q8-g16-cut (docs/lines/proposals.md, MEASURE-1's saturation line); decoded frames 16-bit
at the volume's shape (1142x1785, 2560x3328, 976x2513; 56, 50, 69 frames: FIXTURES.md); coded frames of the
view's mean coded size (4.6 MB / 56; 23 208 296 B / 50; 6 085 KB / 69: devices.md, cache-options.md, the R1 jump rows).
Derived feed: a1 decoded 134 MB/s, coded 2.7 MB/s; b1 185 / 5.0; c1 169 / 3.0.
Arms: none, opfs-async, opfs-sync; Williams order, 6 rounds per fill key (6 keys: a1|b1|c1 x decoded|coded).
Measured per run: fill time (last post - first post, ms), delivered MB/s, feeder stall ms, frames unwritten 5 s after
the last post, the store's write MB/s, missed paint ticks and paint delay p99, PSS growth, every frame read back exact.
Rule (cache-plan.md §11.7, stated before the run): decoded frames "keep up" on this host for a volume when, against
none at the same frames, paired by round: median fill-time ratio <= 1.05, stall 0 in >= 5 of 6 rounds, unwritten at
+5 s = 0 in every round, every frame exact. All three volumes keep up -> D5 is a desktop candidate on the owner's yes
(question 4); any fails -> D5 waits for the phone (P1, P2). Coded arms judged by the same rule. D4 is the base either way.
Limits stated now: synthetic frames (the rig's fields, not the volumes' pixels); a frame's write is the only work
modelled (no decode CPU, no wire); first picture is not on the rig's path (the warm frames are written before the
fill starts), so it is not measured here (CACHE-BUILD-MINIMAL's N2 cells time it in the product); one cloud host
whose OPFS-ASYNC ceiling was ~490 MB/s (cache-plan.md §9): nothing here speaks for a phone.
Amendment 1 (2026-12-01 14:19 UTC, before it runs): where the host saturates. Cell W (1 000 MB on credit) at S2
(2560x3328), arms opfs-async and opfs-sync, Williams order, 2 rounds, after the six keys: this host's write ceiling
on Chromium 158 beside §9's 493 / 480 MB/s on Chromium 153. The decoded feeds are read as a share of it.
## Resume
Done. Nothing left to run.
## Result
Every fill kept up, decoded and coded, by the rule written first: 108 runs (3 volumes x decoded|coded x none,
OPFS-ASYNC, OPFS-SYNC x 6 Williams rounds), fill time within 1.003x of no cache (paired max), no feeder stall,
nothing unwritten at +5 s, every frame read back exact (measured). Decoded feeds 136 / 189 / 172 MB/s (dbts_a1/b1/c1),
coded 2.7 / 5.1 / 3.1 MB/s, written at the feed. Cost of decoded frames: PSS growth 32-93 MiB above no cache
(b1: +77 async, +93 sync), coded 6-32 MiB. Host ceiling (W, S2, 2 rounds): OPFS-ASYNC 380-402 MB/s, OPFS-SYNC
2 266-3 360 MB/s, so the largest feed ran at ~0.5 of saturation (derived). By cache-plan.md §11.7: D5 is a desktop
candidate, on the owner's yes to §11.11 question 4 (Amendment 2 answered it: coded only in this release, decoded
later); D4 stays the base. Fixtures and limits: synthetic 16-bit frames at the three timed volumes' shapes and mean
coded sizes, fed at their loopback fill rates (derived from source); Chromium 158 headless, one 4-vCPU cloud
container, throttle 1; no decode CPU or wire beside the writes; first picture not on the rig's path (not measured);
nothing for a phone or Firefox.
For the owner: we pretended to be the decoder and handed the browser's disk store each volume's slices exactly as
fast as a real fill on this server produces them, once as the big decoded pictures and once as the small compressed
ones. On this desktop-class machine the disk kept up every time: the fill took the same time with or without the
cache, no slice waited, and every slice came back bit for bit. Decoded slices write 37 to 56 times more bytes (derived) and cost
about 80-90 MB more memory on the biggest volume, and the store could take about twice what the fastest fill sends.
So on a desktop keeping decoded slices is possible; whether a phone's flash can do the same is still unknown, which
is why the release keeps the compressed bytes, as you decided.
