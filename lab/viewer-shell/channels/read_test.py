import unittest

from read import cells, nearest_rank, offset


def run(arrivals, sends, pings):
    plan = {"pings": 2, "blocks": [{"block": 0, "arm": "port-worker", "load": "idle", "size": "gesture", "bytes": 11}]}
    return {"plan": plan, "sends": sends, "pings": pings, "page": {"arrivals": arrivals}}


class ReadTest(unittest.TestCase):
    def test_nearest_rank(self):
        """p50 and p95 are nearest-rank values of the sample, not interpolated."""
        self.assertEqual(nearest_rank([4, 1, 3, 2], 50), 2)
        self.assertEqual(nearest_rank(list(range(1, 21)), 95), 19)
        self.assertIsNone(nearest_rank([], 50))

    def test_offset_takes_least_round_trip(self):
        """The clocks are joined at the ping with the least round trip, at its midpoint."""
        self.assertEqual(offset([[0, 105, 10], [20, 1021, 22]]), (1000, 2))

    def test_latency_order_and_exactness(self):
        """Latency is arrival minus offset minus send; a wrong length or arm is not exact; out of order is counted."""
        pings = [[0, 1001, 2], [10, 1011, 12], [100, 1101, 102], [110, 1111, 112]]
        r = run([[0, 1, 1011, 11, True, "port-worker"], [0, 0, 1005, 11, True, "port-worker"], [0, 2, 1020, 10, True, "port-worker"],
                 [0, 3, 1023, 11, True, "port-main"]],
                [[0, 0, 3], [0, 1, 6], [0, 2, 9], [0, 3, 12]], pings)
        (row,) = cells(r)
        self.assertEqual((row["sent"], row["arrived"], row["exact"], row["in_order"]), (4, 4, 2, 0))
        self.assertEqual((row["p50_ms"], row["p95_ms"]), (5, 11))
        self.assertEqual(row["offset_drift_ms"], 0)
        self.assertIsNone(row["socket_offset_minus_ms"])

    def test_socket_offset_is_checked_against_the_stream(self):
        """The socket's pings give their own offset, reported as its difference from the stream's."""
        r = run([], [], [[0, 1001, 2], [10, 1011, 12]])
        r["socketPings"] = [[0, 1004, 2], [10, 1013, 14], [20, 1, 30]]
        (row,) = cells(r)
        self.assertEqual(row["socket_offset_minus_ms"], 3)


if __name__ == "__main__":
    unittest.main()
