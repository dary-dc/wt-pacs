state: started
started: 2026-12-08 23:46 UTC
heartbeat: 2026-12-08 23:50 UTC
by: bi85Dnv7
outputs: claude/phone-kit-fix 8673c1e92 (from claude/us-element c1f3a469f): (b), (c), (d), (e)
## Resume
Done: (b) (e) every step of hwclip.sh, phone.sh, gpu_depth.sh reads /dev/null, prompts read fd 3 (lab/devices/prompts_test.sh, fails before on all five); adb calls stdin=DEVNULL; (c) close_pages closes only tabs on the kit's origin; (d) Phone.open brings its page to the front and closes other kit tabs (hwclip_test.py, both fail before). Next: (a) the collector's cookie (per-port name, SameSite=Lax, Max-Age) with a browser test, on claude/phone-kit-fix and cherry-picked onto branches from claude/hardware-table and claude/cache-cold-read; README; result.
