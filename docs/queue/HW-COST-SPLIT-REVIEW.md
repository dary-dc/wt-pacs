state: started
started: 2026-12-06 20:08 UTC
heartbeat: 2026-12-06 20:10 UTC
by: hB5fVqyU
outputs: findings in this file (pending)
## Resume
2026-12-06 20:10 UTC: the 14 files of §22.5 re-fetched at tag 157.0.8103.79: every sha256 prefix matches; quotes of steps 0-8, 10a-b and the dav1d lines checked at their lines (hold). Read beyond them: frame_info_helper.cc, maybe_render_early_manager.{h,cc}, codec_image.cc (a decoder's first frame is rendered to the front buffer and waited for before output; early render on an image's release). Tool read: each run makes two WebGL2 contexts, so each timed draw is its context's first.
Next: BUILD=/home/user/build ingest/tools.sh (running), python3 lab/devices/make_cost_units.py $BUILD, node lab/devices/hwcost.test.mjs --rounds 3; then a probe of the draw's first-context cost (one context reused against one a run, interleaved); findings here.
