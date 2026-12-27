# Route A's cost on the S23, 2026-12-27

Written before the first counted visit. Protocol: `docs/app/evidence/page-whole-phone-cost.md` at `1458f17e7d` on `claude/page-whole-phone-results`
(`f5e9c9d84` plus one step, below). Kit: `page-whole-phone-apks` of run 51986699115, its digest and all 8 sums checked. Seven rounds, four arms,
seeded orders; the decision table is that page's, unchanged. Data only: nothing decided here.

* **Uncounted first pass** (15:08 UTC, one visit an arm): the arm64 libraries' first run on a device. 4 of 4 exact, each arm proved, none killed.
* **The one change after it, before any count**: Compose's Android compatibility dialog stayed over the next arm's visit; `run.sh` now closes it
  before each visit. Tried first in one uncounted pair, Compose then route A.
* **Known before the count**: route A's arm uses the loopback WebSocket. On this S23 that link costs more processor and less peak memory than
  `journal` ([`PHONE-LINKS-2026-12-26.md`](PHONE-LINKS-2026-12-26.md)), so it is no upper bound for route A on memory.
* **The path**: the phone on Wi-Fi (5 GHz); the laptop answers on its Wi-Fi address but its frames leave by its Ethernet port. The same for every arm.
