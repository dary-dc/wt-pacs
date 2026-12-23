"""A series of FRAMES frames of FRAME_BYTES seeded random bytes, loose as pack-series reads them: rule.md §Fixture."""
import json, pathlib, random, sys

FRAMES, FRAME_BYTES = 8, 467_835  # frame 0 of dbts_b1-q8-g8, the size H2-ARM-EXT and POLICER-CAUSE timed

out = pathlib.Path(sys.argv[1])
(out / "frames").mkdir(parents=True, exist_ok=True)
rng = random.Random(1223)
for i in range(FRAMES):
    (out / "frames" / f"{i:03}.htj2k").write_bytes(rng.randbytes(FRAME_BYTES))
(out / "metadata.json").write_text(json.dumps({"frameCount": FRAMES, "seriesLabel": "policer-bundles"}))
