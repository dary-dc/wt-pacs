# Step (1): the preset in the address, reproduced (2026-12-23 19:10 UTC, this container)

Fixture (a stand-in for the hosts' DBT series, whose data stays off the repository): 40 copies of
`client/contract/frames/grey-16.j2c` (160×160, 16-bit grey, its xxh3 digest), packed with `pack-series`, the metadata
saying 2048×2048 at 16 bits so `memoryWindow` gives 32 frames of 40. What it lacks: the frame's real size (the
picture decoded is 160×160), a real link (loopback), a GPU (SwiftShader). Behaviour only; no time is quoted.
Chromium headless, client ts, `claude/release-v0` at `f893d7743`.

| run | received | strip (`?strip=1`) | check |
| --- | --- | --- | --- |
| `--series` (nearby) | 32/40 exact | — | 4 failing: fill 32 of 40, exact 32 of 40, frame 39 never arrived (two readbacks) |
| `--series --preset whole-series --strip` | 32/40 | 32 ready to show · 8 on this device · 0 on the way · 0 not asked for | 5 failing (the 4 + the strip) |
| `--series --preset wider --strip` | 32/40 | 32 ready to show · 8 on this device · 0 on the way · 0 not asked for | 5 failing |
| `--series --preset on-demand --strip` | 3/40 | — | passes |
| `--url http://127.0.0.1:8811/ --strip` | 32/40 | 32 ready to show · 0 on this device · 0 on the way · 8 not asked for | 5 failing |
| `--url http://127.0.0.1:8811/?preset=whole-series --strip` | 32/40 | 32 ready to show · 8 on this device · 0 on the way · 0 not asked for | 5 failing |

Verdict (measured, this fixture): the page honours `?preset=whole-series` in the address: the 8 frames past the
window go from "not asked for" to "on this device". It looked unchanged because the check counts decoded frames,
which are the window under every preset but on demand, and the check expects all of them. No product fault; no fix
row. The fault is the check's (step 2).
