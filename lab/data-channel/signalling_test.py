import io
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import signalling  # noqa: E402


def q(**kw):
    return {k: [str(v)] for k, v in kw.items()}


class Relay(unittest.TestCase):
    def test_offers_are_listed_from_the_one_asked_for(self):
        """A peer polling with `after` sees only the offers it has not yet answered, in the order they came."""
        r = signalling.Relay()
        r.handle("POST", "/offer", q(pc="a", n=0), b"sdp-a0")
        r.handle("POST", "/offer", q(pc="b", n=0), b"sdp-b0")
        r.handle("POST", "/offer", q(pc="a", n=1), b"sdp-a1")
        status, _, body = r.handle("GET", "/offers", q(after=1), b"")
        self.assertEqual(status, 200)
        self.assertEqual([(o["pc"], o["n"], o["sdp"]) for o in json.loads(body)], [("b", 0, "sdp-b0"), ("a", 1, "sdp-a1")])

    def test_an_answer_is_kept_per_connection_and_offer(self):
        """A restart's answer never stands in for the first offer's, nor another connection's."""
        r = signalling.Relay()
        r.handle("POST", "/answer", q(pc="a", n=0), b"ans-a0")
        self.assertEqual(r.handle("GET", "/answer", q(pc="a", n=0), b""), (200, "application/sdp", b"ans-a0"))
        self.assertEqual(r.handle("GET", "/answer", q(pc="a", n=1), b"")[0], 204)
        self.assertEqual(r.handle("GET", "/answer", q(pc="b", n=0), b"")[0], 204)

    def test_a_peer_row_is_stamped_and_written_whole(self):
        """The peer's rows carry the runner's clock, beside what the peer sent."""
        out = io.StringIO()
        r = signalling.Relay(out)
        r.handle("POST", "/log", {}, b'{"what": "channel", "state": "open"}')
        row = json.loads(out.getvalue())
        self.assertEqual((row["what"], row["state"]), ("channel", "open"))
        self.assertIsInstance(row["unix_ms"], int)


if __name__ == "__main__":
    unittest.main()
