import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("summary", pathlib.Path(__file__).with_name("summary.py"))
summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summary)


def row(link, arm, jump=None, fill=1000.0, sent=1100, received=1000, **extra):
    tally = {"sentBytes": sent, "queueP50Ms": 10, "queueP99Ms": 20}
    return {"round": 0, "link": link, "arm": arm, "jumpMs": jump, "fillMs": fill, "link_tally": tally,
            "arrivals": {"bytes": received}, **extra}


class Summary(unittest.TestCase):
    def test_k1_refuted_only_past_a_quarter_slower(self):
        """K1 on a shallow link is refuted when C's median jump is over 1.25 B's, and holds at exactly 1.25."""
        held = summary.verdicts(summary.medians([row("R1", "C", jump=1250), row("R1", "B", jump=1000)]))
        broken = summary.verdicts(summary.medians([row("R1", "C", jump=1260), row("R1", "B", jump=1000)]))
        self.assertIn("holds", held[0])
        self.assertIn("REFUTED", broken[0])

    def test_errored_and_void_visits_are_left_out(self):
        """A visit that erred or whose relay was VOID counts in no median."""
        rows = [row("R1", "C", jump=100), row("R1", "C", jump=9000, error="x"), row("R1", "C", jump=9000, void=True)]
        self.assertEqual(summary.medians(rows)[("R1", "C")]["jump"], 100)

    def test_k2_band_is_the_received_bytes_at_the_reno_rate(self):
        """K2's band is the bytes received × 8 at 5.5 Mbit/s for 1 %, ±25 %."""
        received = 5_500_000 // 8  # one second at 5.5 Mbit/s
        inside = summary.verdicts(summary.medians([row("K1", "C", fill=1240, received=received)]))
        outside = summary.verdicts(summary.medians([row("K1", "C", fill=1260, received=received)]))
        self.assertIn("holds", inside[0])
        self.assertIn("REFUTED", outside[0])

    def test_ratio_is_sent_over_received(self):
        """Bytes sent ÷ needed divides the link's offered bytes by the frame bytes the viewer received."""
        self.assertAlmostEqual(summary.medians([row("R2", "B", sent=1300, received=1000)])[("R2", "B")]["ratio"], 1.3)


if __name__ == "__main__":
    unittest.main()
