state: done
started: 2026-12-02 03:46 UTC
heartbeat: 2026-12-02 03:52 UTC
by: q7yVQXyf
outputs: claude/link-profiles-map 1d237ba95 (based on claude/eval-release 014822c5e), docs/transport/link-profiles.md §5-§7 and map.py; no PR (the brief names a branch)
## Resume
Done. Nothing left. No review row appended: the row builds nothing and opens no PR; whether the branch goes into
claude/eval-release by a PR (and its review) is the coordinator's call.
## Result
1. Theory only, nothing run; `docs/transport/link-profiles.md` extended in place on claude/link-profiles-map: plain
   words first; section 1 gains a wired hospital LAN (assumed, no measurement found) and two 5G sub-6 sources
   (Rochman et al. 2312.00957v2: best mid-band channel median 218 Mbit/s, driving; Fezeu et al. 2310.11000v1: PHY
   557-819 Mbit/s), quoted verbatim, read 2026-12-02.
2. Section 5: formulas T = max(bytes/G, N d) per delivery; crossovers independent of N. Phone dbts_b1: the view is
   decode-bound from 77 Mbit/s, the resolution preview beats it from 97, the exact series beats the view from 357
   (round 2's 48 ms view decode; ~230 on 11-22's). Cloud desktop stand-in: 36, 45, 166. dbts_a1 (no preview): 791
   phone, 368 stand-in (all derived). Three strips (Wi-Fi, wired, cellular) draw them against the profiles.
3. Size moves no crossover; it decides whether a whole fill fits: at 218 Mbit/s and 5 s, E 136 MB, R 503, V 630 of
   exact series; 1-4 GB series are the window's on every profile.
4. Section 6: the WebSocket ties WebTransport below ~500 Mbit/s and under loss (one stream either way), costs one
   round trip at start, neither survives a Wi-Fi/cellular move; the carrier decides no delivery's order.
5. Section 7: eight predictions pre-registered (P1-P8), incl. P3 against 11-22's measured dbts_a1 result and P6 on
   mmWave's single-session goodput. Section 2's "unmeasured" phone HTJ2K decode corrected in place.
6. Fixtures and limits: two DBT volumes' bytes (dbts_b1, dbts_a1), one premium phone's decode (round 2, 11-22, days
   apart), dbts_a1's phone decode scaled from cloud ratios, a 4-core GPU-less container standing in for a desktop,
   level decode d_L theory (d_E/4), 1 and 4 GB series assumed as dbts_b1's frames, no ultrasound clip, hospital Wi-Fi
   and LAN assumed, nothing on 5G measured.

For the owner: on a slow link the phone waits for the wire, so the view, the smallest download, wins. Above about
100 Mbit/s the phone waits for its own decoder; there, if the slice is at least twice the screen, the resolution
preview should put the whole series on screen first and still end exact; if not, the view stays ahead until a very
fast link. A bigger series does not change where these lines are, only whether it can all arrive in time: gigabyte
series need the window on any link. Owner decision: none.
