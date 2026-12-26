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

    def test_k2_band_has_a_lower_edge_and_k01_is_17_3_mbit(self):
        """K2 is refuted under 0.75 of the predicted fill as well as over 1.25; K01's rate is 17.3 Mbit/s."""
        received = 5_500_000 // 8
        self.assertIn("REFUTED", summary.verdicts(summary.medians([row("K1", "C", fill=740, received=received)]))[0])
        self.assertIn("holds", summary.verdicts(summary.medians([row("K1", "C", fill=760, received=received)]))[0])
        at_17_3 = summary.verdicts(summary.medians([row("K01", "C", fill=1240, received=17_300_000 // 8)]))
        self.assertIn("holds", at_17_3[0])

    def test_deep18_is_refuted_under_1_2_and_above_2_0(self):
        """DEEP18's fill C/B holds from 1.2 to 2.0 and is refuted outside."""
        for c_fill, verdict in ((1150, "REFUTED"), (1200, "holds"), (2000, "holds"), (2100, "REFUTED")):
            got = summary.verdicts(summary.medians([row("DEEP18", "C", jump=1, fill=c_fill), row("DEEP18", "B", jump=1, fill=1000)]))
            self.assertIn(verdict, got[0], c_fill)

    def test_a_pause_cell_needs_its_window_only_and_the_fill_rate_is_in_mbit_per_s(self):
        """A P visit needs its window's frames, no frame 0; the fill rate is received bits over the fill in Mbit/s."""
        pause = summary.medians([row("R1I", "C", cell="P", total=16, frames=16, received=1_000_000, sent=1_100_000)])[("R1I", "C")]
        self.assertAlmostEqual(pause["ratio"], 1.1)
        self.assertEqual(pause["extra"], 0)
        self.assertAlmostEqual(pause["mbit"], 8.0)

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
