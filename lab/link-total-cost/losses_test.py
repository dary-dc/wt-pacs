"""losses.py on a visit written here: docs/native/evidence/asked-frame-steps.md §What is read."""
import contextlib
import gzip
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import losses  # noqa: E402

T0 = 1_766_700_000_000.0  # ms since the epoch
# /proc/net/udp's inode, local and remote address and uid, as android.sh writes them.
CARRIER = "7 0100007F:A000 00000000:0000 10123"
CHROMIUM = "8 0100007F:A001 0100007F:1151 10123"


def sample(ms, sent, lost, session=0):
    return {"session_id": session, "unix_ms": int(ms), "sent_packets": sent, "lost_packets": lost, "lost_bytes": 1200 * lost,
            "congestion_events": lost, "sent_bytes": 1200 * sent, "cwnd": 1, "rtt_us": 100}


def write(root, asks, stamps, sockets, samples):
    d = Path(root) / "1-port-d0"
    d.mkdir()
    page = {"arm": "port", "decode": False, "asks": [{"at": a, "ms": m, "bytes": 120_000} for a, m in asks]}
    (d / "visit.json").write_text(json.dumps({"result": {"page": page, "stamps": stamps}}))
    (d / "socket-drops.txt").write_text("".join("".join(f"{s} {n}\n" for s, n in lines) + f"t {int(t * 1e6)}\n" for t, lines in sockets))
    with gzip.open(Path(root) / "path.jsonl.gz", "wt") as f:
        f.writelines(json.dumps(s) + "\n" for s in samples)
    return Path(root)


class Losses(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        asks = [(T0, 8.0), (T0 + 310, 40.0), (T0 + 660, 18.0)]
        us = lambda ms: int(ms * 1000)
        # Ask 0 fast; ask 1 behind a loss: its carrier socket drops 3 between written and whole.
        stamps = [[4, us(T0 + 1), 0], [6, us(T0 + 7), 0], [4, us(T0 + 311), 5], [6, us(T0 + 349), 8], [8, us(T0 + 349.5)]]
        # Each read stamped after it, as android.sh writes it: the last starts before ask 1's post and ends after.
        sockets = [(T0 - 100, [(CARRIER, 5), (CHROMIUM, 0)]), (T0 + 290, []), (T0 + 315, [(CARRIER, 8)])]
        # A loss in ask 0's pause before ask 1 is posted, the other session idle: ask 1 owns only its own.
        samples = [sample(T0 - 50, 100, 1), sample(T0 + 50, 200, 1), sample(T0 + 300, 201, 2), sample(T0 + 360, 301, 5),
                   sample(T0 + 700, 301, 5), sample(T0 - 50, 0, 0, 1), sample(T0 + 700, 0, 0, 1)]
        self.rows = losses.visit_rows(write(self.root.name, asks, stamps, sockets, samples) / "1-port-d0",
                                      losses.server_rows(Path(self.root.name)))

    def tearDown(self):
        self.root.cleanup()

    def test_a_folder_whose_visits_each_carry_their_server_s_file_never_reads_the_one_above(self):
        """With every visit's own path file, a broken file above them (android.sh with ROUNDS=0) is not read."""
        top = Path(self.root.name)
        (top / "1-port-d0" / "path.jsonl.gz").write_bytes((top / "path.jsonl.gz").read_bytes())
        (top / "path.jsonl.gz").write_bytes(gzip.compress(b"cat: no such file\n"))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            losses.main(top)

    def test_each_ask_has_its_own_window_s_losses_at_both_ends(self):
        """The server's lost packets, the carrier's own drops and the device's socket drops are each ask's alone."""
        fast, slow, _ = self.rows
        self.assertEqual((fast["server"]["lost_packets"], fast["carrier_drops"]), (1, 0))
        self.assertEqual((slow["server"]["lost_packets"], slow["carrier_drops"]), (3, 3))
        self.assertEqual(slow["server"]["sent_packets"], 100)
        self.assertEqual(fast["socket_drops"], {"app_connected": 0, "app_unconnected": 0})
        self.assertEqual(slow["socket_drops"], {"app_connected": 0, "app_unconnected": 3})

    def test_a_stepped_ask_is_counted_against_its_visit(self):
        """The ask 32 ms over the fastest is in a step and the one 10 ms over is not; the visit is not (one of three), and
        the stepped ask's loss is counted with the stepped."""
        losses.mark_steps(self.rows)
        got = losses.summary(self.rows)["port d0"]
        self.assertEqual((got["stepped"], got["visits_in_steps"]), ("1 of 3", "0 of 1"))
        self.assertEqual((got["stepped_with_server_loss"], got["stepped_with_carrier_drops"]), ("1 of 1", "1 of 1"))

    def test_a_read_straddling_a_post_is_the_later_ask_s(self):
        """The read that began before ask 1's post and ended after it holds ask 1's drops, not ask 0's."""
        fast, slow, _ = self.rows
        self.assertEqual((fast["socket_drops"]["app_unconnected"], slow["socket_drops"]["app_unconnected"]), (0, 3))

    def test_bytes_sent_a_byte_needed_are_the_asks_sums(self):
        """Two asks sent once and a stepped one sent twice: 1.33 a byte needed, where the asks' median says 1.00."""
        ask = lambda k, packets, step: {"visit": "1-port-d0", "arm": "port", "decode": False, "ask": k, "ms": 40.0 if step else 8.0,
                                        "bytes": 120_000, "server": {"lost_packets": 0, "sent_bytes": 1200 * packets},
                                        "carrier_drops": 0, "socket_drops": {}, "step": step}
        got = losses.summary([ask(0, 100, False), ask(1, 200, True), ask(2, 100, False)])["port d0"]
        self.assertEqual(got["sent_per_byte_needed"], 1.333)

    def test_an_arm_s_losses_and_drops_are_its_asks_sums(self):
        """The server's lost packets and the carrier's drops add over the arm's asks; the wait is their median."""
        losses.mark_steps(self.rows)
        got = losses.summary(self.rows)["port d0"]
        self.assertEqual((got["server_lost_packets"], got["carrier_drops_in_asks"], got["wait_ms_median"]), (4, 3, 18.0))


if __name__ == "__main__":
    unittest.main()
