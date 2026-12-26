import unittest

from first_picture import differences, segments, steps

VISIT = {"result": {"page": {"firstShownMs": 812.4, "timing": {
    "issuedAt": 1000_000.0,
    "boot": {"dial": 1000_010.0, "sessionOpen": 1000_040.0, "decodersReady": 1000_300.0},
    "first": {"i": 10, "lastByte": 1000_500.0, "decoded": 1000_700.0, "page": 1000_750.0, "painted": 1000_812.0}}}}}
LOG = """1000.020 session 1 opened, opening ask ask=fill:0-55
1000.060 session 1 QUIC connected
1000.090 session 1 from the server: a stream
1000.400 session 1 from the server: frame 0
1000.410 session 1 to the page: frame 0
1000.450 session 1 from the server: frame 10
1000.460 session 1 to the page: frame 10
"""


class FirstPicture(unittest.TestCase):
    def test_each_step_is_ms_from_the_connect_and_the_relay_lines_are_the_first_frames(self):
        """Page stamps and relay lines are read on one clock from `issuedAt`; frame 0's lines are not frame 10's, the first painted."""
        s = steps(VISIT, LOG)
        self.assertEqual(s["dial"], 10)
        self.assertEqual(s["painted"], 812)
        self.assertEqual(s["relay: page's socket"], 20)
        self.assertEqual(s["relay: frame read"], 450)
        self.assertEqual(s["relay: frame to the page"], 460)
        self.assertEqual(s["first picture"], 812)

    def test_arm_b_has_no_relay_steps_and_a_less_b_is_taken_on_shared_steps(self):
        """With no relay log only the page's steps exist, and the difference is over the steps both hold."""
        b = steps(VISIT, "")
        self.assertNotIn("relay: QUIC connected", b)
        a = dict(b, painted=b["painted"] + 700, **{"relay: QUIC connected": 40})
        self.assertEqual(differences(a, b)["painted"], 700)
        self.assertNotIn("relay: QUIC connected", differences(a, b))

    def test_the_segments_cut_the_chain_at_each_stamp_and_sum_to_painted(self):
        """Each segment is its stamp less the one before it, from the connect; together they are the paint's time."""
        g = segments(steps(VISIT, LOG))
        self.assertEqual(g["to dial"], 10)
        self.assertEqual(g["to session open"], 30)
        self.assertEqual(g["to last byte"], 460)
        self.assertEqual(sum(g.values()), 812)


if __name__ == "__main__":
    unittest.main()
