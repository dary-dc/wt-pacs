"""The token bucket's rate in kbit/s at which the series' mean frame takes 2 s on the wire.
  rate.py SERIES.sbnd METADATA.json"""
import json
import os
import sys

SECONDS_A_FRAME = 2

sbnd, metadata = sys.argv[1:3]
frames = json.load(open(metadata))["frameCount"]
print(round(os.path.getsize(sbnd) / frames * 8 / SECONDS_A_FRAME / 1000))
