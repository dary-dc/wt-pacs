#!/usr/bin/env python3
"""The runs' order: every arm twice, shuffled with one seed. docs/client/evidence/nearby-small-window.md §Protocol

  python3 lab/viewer/small-window/order.py     prints one run a line: PORT N G HELD CLIENT LABEL
"""
import random

arms = [(8765, 8, held, client, "pair") for held in (4, 8, 16, 32) for client in ("ts", "ws")]
arms += [(8766, 1, held, client, "exact-only") for held in (4, 8, 16, 32) for client in ("ts", "ws")]
arms += [(8767, 8, held, "ts", "pair-slow-link") for held in (4, 8, 16, 32)]
runs = arms * 2
random.Random(20261224).shuffle(runs)
for port, g, held, client, label in runs:
    print(port, 64, g, held, client, label)
