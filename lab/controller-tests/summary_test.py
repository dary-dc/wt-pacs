import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location("summary", pathlib.Path(__file__).with_name("summary.py"))
summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summary)


def row(link, arm, jump=None, fill=1000.0, sent=1100, received=1000, cell="F", total=10, frames=10, **extra):
    tally = {"sentBytes": sent, "queueP50Ms": 10, "queueP99Ms": 20}
    return {"round": 0, "link": link, "arm": arm, "jumpMs": jump, "fillMs": fill, "link_tally": tally,
            "cell": cell, "total": total, "arrivals": {"bytes": received, "frames": frames}, **extra}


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

    def test_needed_is_the_window_plus_frame_0_in_a_jump_not_what_arrived(self):
        """Bytes needed are the window's frames, plus frame 0 in a jump, at the mean received frame size: frames that
        arrived beyond them count as sent, not as needed, so two arms with the same window share one denominator."""
        stale = summary.medians([row("D", "C", cell="J", total=10, frames=26, received=2600, sent=2860)])[("D", "C")]
        self.assertAlmostEqual(stale["ratio"], 2860 / 1100)
        self.assertEqual(stale["extra"], 15)
        fill = summary.medians([row("K", "C", cell="F", total=16, frames=16, received=1600, sent=1760)])[("K", "C")]
        self.assertAlmostEqual(fill["ratio"], 1.1)
        self.assertEqual(fill["extra"], 0)

    def test_k3_jump_refuted_only_past_a_tenth_over_cubic_restart(self):
        """K3 on a shallow recorded link is refuted when Q's median jump is over 1.10 C's, and holds at exactly 1.10."""
        held = summary.k3(summary.medians([row("R1", "Q", jump=1100), row("R1", "C", jump=1000)]))
        broken = summary.k3(summary.medians([row("R1", "Q", jump=1110), row("R1", "C", jump=1000)]))
        self.assertIn("holds", held[0])
        self.assertIn("REFUTED", broken[0])

    def test_k3_fill_is_judged_against_the_lossless_control(self):
        """Under iid loss Q's fill is refuted above 1.5 times K0's median fill, the host's own line rate."""
        k0 = [row("K0", "C", fill=1000), row("K0", "Q", fill=1000)]
        held = summary.k3(summary.medians(k0 + [row("K1", "Q", fill=1500)]))
        broken = summary.k3(summary.medians(k0 + [row("K1", "Q", fill=1510)]))
        self.assertIn("holds", held[0])
        self.assertIn("REFUTED", broken[0])

    def test_policer_loss_counts_every_packet_not_delivered(self):
        """The policer's loss is the packets lost, overflowed or dropped over those offered; over 3 % refutes K3."""
        r = row("P50", "Q")
        r["link_tally"].update(delivered=969, lost=1, overflowed=30, codel=0)
        verdict = summary.k3(summary.medians([r]))
        self.assertIn("3.10 %", verdict[0])
        self.assertIn("REFUTED", verdict[0])


if __name__ == "__main__":
    unittest.main()
