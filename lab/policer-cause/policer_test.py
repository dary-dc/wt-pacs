"""The relay's token bucket against tbf's arithmetic: `python3 -I lab/policer-cause/policer_test.py`."""
import argparse
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
import link_impair  # noqa: E402

MTU = 1200


def pipe(police_kbit=10000, burst=32 * 1024, police=True):
    args = argparse.Namespace(delay_ms=0.0, jitter_ms=0.0, jitter_mode="reorder", queue_pkts=0, queue_bytes=0,
                              queue_ms=0.0, loss=0.0, loss_model="iid", ge_p=0.0, ge_r=0.0,
                              police_kbit=police_kbit, police_burst=burst)
    return link_impair.Pipe(args, random.Random(1), link_impair.Link(), police=police)


def offer_burst(p, now, n):
    for _ in range(n):
        p.offer(now, b"x" * MTU, False)


class Policer(unittest.TestCase):
    def test_a_full_bucket_passes_its_burst_and_drops_the_rest(self):
        """A back-to-back burst at one instant passes floor(32 KiB / 1200 B) = 27 packets and drops the rest."""
        p = pipe()
        offer_burst(p, 0.0, 100)
        self.assertEqual(len(p.pending), 27)
        self.assertEqual(p.policed, 73)

    def test_the_bucket_refills_at_the_rate(self):
        """After emptying it, 0.1 s at 10 Mbit/s refills 125 000 B, capped at the burst: 27 more pass, not 104."""
        p = pipe()
        offer_burst(p, 0.0, 100)
        offer_burst(p, 0.1, 100)
        self.assertEqual(len(p.pending), 54)
        q = pipe()
        offer_burst(q, 0.0, 100)
        offer_burst(q, 0.0096, 100)
        self.assertEqual(len(q.pending), 27 + 10, "9.6 ms refills 12 000 B: ten packets")

    def test_a_paced_sender_under_the_rate_loses_nothing(self):
        """1200 B every 1 ms is 9.6 Mbit/s: under 10 Mbit/s, so nothing is dropped over 10 s."""
        p = pipe()
        for i in range(10000):
            p.offer(i / 1000.0, b"x" * MTU, False)
        self.assertEqual(p.policed, 0)

    def test_a_paced_sender_over_the_rate_keeps_the_rate(self):
        """Paced at 2x the rate for 10 s, what passes is the rate plus one bucket, within one packet."""
        p = pipe()
        for i in range(20000):
            p.offer(i / 2000.0, b"x" * MTU, False)
        passed = len(p.pending) * MTU
        self.assertAlmostEqual(passed, 10 * 1_250_000 + 32 * 1024, delta=2 * MTU)

    def test_only_the_policed_side(self):
        """A pipe built without `police` ignores the setting: the client->server direction is never policed."""
        p = pipe(police=False)
        offer_burst(p, 0.0, 100)
        self.assertEqual((len(p.pending), p.policed), (100, 0))


if __name__ == "__main__":
    unittest.main()
