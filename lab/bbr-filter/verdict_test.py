import math, unittest
from verdict import BANNER, START, fisher_fewer, fisher_more, rate2_firm, rate2_verdict, rate_firm, reading, START2, start2_firm, start2_verdict, start_firm, start_verdict


class FisherTest(unittest.TestCase):
    def test_none_of_twenty_against_fourteen_of_forty_is_fewer(self):
        """0 of 20 against 14 of 40 by chance has p = C(46,20)/C(60,20): 60 visits, 46 calm, AF draws 20."""
        p = fisher_fewer(0, 20, 14, 40)
        self.assertAlmostEqual(p, math.comb(46, 20) / math.comb(60, 20), places=12)
        self.assertLess(p, 0.05)

    def test_equal_rates_are_not_fewer(self):
        """7 of 20 against 14 of 40 is the same rate: p well above 0.05."""
        self.assertGreater(fisher_fewer(7, 20, 14, 40), 0.5)


    def test_the_upper_tail_mirrors_the_lower(self):
        """More blown visits is fewer calm ones: 14 of 20 against 0 of 40 has the p of 6 calm of 20 against 40 of 40, C(46,6)/C(60,20)."""
        self.assertAlmostEqual(fisher_more(14, 20, 0, 40), math.comb(46, 6) / math.comb(60, 20), places=15)
        self.assertAlmostEqual(fisher_more(14, 20, 0, 40), fisher_fewer(6, 20, 40, 40), places=15)


class ReadingTest(unittest.TestCase):
    def test_a_reading_with_no_kept_visit_is_named_not_dropped(self):
        """No kept AB visit: the reading says unreadable with both counts, where it used to vanish."""
        test = [{"fillMs": 100.0}, {"fillMs": 110.0}]
        ab = [{"fillMs": 90.0, "void": True}]
        self.assertEqual(reading(test, ab, [], "fillMs"), {"unreadable": (2, 0)})

    def test_one_visit_each_is_read(self):
        """One kept visit an arm is still a reading (the caller marks it), not a silent gap."""
        g = reading([{"fillMs": 200.0}], [{"fillMs": 100.0}], [], "fillMs")
        self.assertEqual((g["r"], g["n"]), (2.0, (1, 1)))


class RateFirmTest(unittest.TestCase):
    BANNERS = {a: f"transport={w}" for a, w in BANNER.items()} | {"AR": "transport=congestion=bbr,bbr_delivery_rate"}

    def visit(self, label, form="LOSS", taken=2_500_000, decreases=0):
        return {"label": label, "form": form, "cell": "J1", "round": 0, "trace": [{"decreases": decreases, "takenMax": taken}]}

    def test_a_clean_run_breaks_nothing(self):
        """Banners naming each arm, AR's samples within 3x, AB's estimate never falling: no firm difference broken."""
        self.assertEqual(rate_firm([self.visit("AR"), self.visit("AB")], self.BANNERS), [])

    def test_a_sample_over_three_times_the_link_breaks_it_on_loss_not_on_jit(self):
        """AR's bound is derived for the forms without jitter only."""
        self.assertEqual(len(rate_firm([self.visit("AR", taken=7_600_000)], self.BANNERS)), 1)
        self.assertEqual(rate_firm([self.visit("AR", form="JIT", taken=7_600_000)], self.BANNERS), [])

    def test_a_wrong_banner_and_a_falling_release_estimate_are_named(self):
        """AB's banner carrying AR's flag, and AB's estimate falling, each break the rule."""
        banners = self.BANNERS | {"AB": "transport=congestion=bbr,bbr_delivery_rate"}
        self.assertEqual(len(rate_firm([self.visit("AB", decreases=1)], banners)), 2)


class Rate2(unittest.TestCase):
    BANNERS = {"AB": {"banner": "transport=congestion=bbr", "sha256": "a"},
               "AR": {"banner": "transport=congestion=bbr,bbr_delivery_rate", "sha256": "a"},
               "AR2": {"banner": "transport=congestion=bbr,bbr_delivery_rate", "sha256": "b", "strict": True}}

    def visit(self, label, taken=2_500_000):
        return {"label": label, "form": "LOSS", "cell": "J1", "round": 0, "trace": [{"takenMax": taken}]}

    def test_a_clean_run_breaks_nothing(self):
        """Banners, AR2's own binary from the strict source, samples in every visit under the bound: nothing broken."""
        self.assertEqual(rate2_firm([self.visit("AR"), self.visit("AR2"), self.visit("AB", None)], self.BANNERS), [])

    def test_ar2_on_ars_binary_or_its_old_source_is_void(self):
        """AR2 run on AR's binary, or built from a source without `<`, breaks the run."""
        self.assertEqual(len(rate2_firm([], self.BANNERS | {"AR2": self.BANNERS["AR2"] | {"sha256": "a"}})), 1)
        self.assertEqual(len(rate2_firm([], self.BANNERS | {"AR2": self.BANNERS["AR2"] | {"strict": False}})), 1)

    def test_an_ar2_banner_without_the_flag_is_named(self):
        """AR2's server must carry `bbr_delivery_rate`, as AR's."""
        banners = self.BANNERS | {"AR2": self.BANNERS["AR2"] | {"banner": "transport=congestion=bbr"}}
        self.assertEqual(len(rate2_firm([], banners)), 1)

    def test_ar2_with_no_sample_or_over_three_times_the_link_is_void(self):
        """An AR2 visit with no taken sample, or one 3x the link, is named."""
        self.assertEqual(len(rate2_firm([self.visit("AR2", None), self.visit("AR2", 7_600_000)], self.BANNERS)), 2)

    def test_the_verdict_words(self):
        """The cost goes, stays, or partly; and a run where AR costs on under two start readings says nothing."""
        n = len(START)
        tie, cost = ["tie"] * n, ["costs"] * 2 + ["tie"] * (n - 2)
        self.assertEqual(rate2_verdict({"AR": cost, "AR2": tie}), "the start cost goes with the departure")
        self.assertEqual(rate2_verdict({"AR": cost, "AR2": cost}), "the start cost stays")
        self.assertTrue(rate2_verdict({"AR": cost, "AR2": ["costs"] + ["tie"] * (n - 1)}).startswith("partly"))
        self.assertTrue(rate2_verdict({"AR": ["costs"] + ["tie"] * (n - 1), "AR2": tie}).startswith("the run did not"))


class Start(unittest.TestCase):
    BANNERS = {"AB": {"banner": "transport=congestion=bbr", "sha256": "a"},
               "AR": {"banner": "transport=congestion=bbr,bbr_delivery_rate", "sha256": "a"},
               "AH": {"banner": "transport=congestion=bbr,bbr_delivery_rate,bbr_upstream_sample_rounds=10", "sha256": "a"}}

    def visit(self, label, taken=2_500_000, at250=4_000_000):
        return {"label": label, "form": "LOSS", "cell": "J1", "round": 0, "trace": [{"takenMax": taken, "series": [[100, at250]]}]}

    def test_a_clean_run_breaks_nothing(self):
        """One binary, the three banners, samples in every visit, AH's early estimate the release's: nothing broken."""
        self.assertEqual(start_firm([self.visit("AR"), self.visit("AH"), self.visit("AB", None)], self.BANNERS), [])

    def test_two_binaries_or_a_wrong_banner_are_named(self):
        """Every arm on one binary; AR without the hold's rounds, AH with 10 of them."""
        self.assertEqual(len(start_firm([], self.BANNERS | {"AH": self.BANNERS["AH"] | {"sha256": "b"}})), 1)
        self.assertEqual(len(start_firm([], self.BANNERS | {"AR": self.BANNERS["AH"]})), 1)
        self.assertEqual(len(start_firm([], self.BANNERS | {"AH": self.BANNERS["AR"]})), 1)
        self.assertEqual(len(start_firm([], self.BANNERS | {"AB": self.BANNERS["AR"]})), 1)

    def test_a_hold_that_did_not_take_is_void(self):
        """AH's estimate at 250 ms under 1.2x the link at the median breaks the run, and an AH visit with no sample too."""
        self.assertEqual(len(start_firm([self.visit("AH", at250=2_500_000)], self.BANNERS)), 1)
        self.assertEqual(len(start_firm([self.visit("AH", None)], self.BANNERS)), 1)

    def test_the_verdict_words(self):
        """Holds on two first-picture helps and no cost; refuted on none; partly else; nothing said without AR's cost."""
        n = len(START)
        cost, tie = ["costs"] * 2 + ["tie"] * (n - 2), ["tie"] * n
        self.assertTrue(start_verdict({"AR/AB": cost, "AH/AR": ["helps"] * 2 + ["tie"] * (n - 2)}).startswith("holds"))
        self.assertTrue(start_verdict({"AR/AB": cost, "AH/AR": ["tie"] * 4 + ["helps"] * 2}).startswith("refuted"))
        self.assertTrue(start_verdict({"AR/AB": cost, "AH/AR": ["helps"] + ["tie"] * (n - 1)}).startswith("partly"))
        self.assertTrue(start_verdict({"AR/AB": cost, "AH/AR": ["helps"] * 2 + ["tie"] * 3 + ["costs"]}).startswith("partly"))
        self.assertTrue(start_verdict({"AR/AB": ["costs"] + ["tie"] * (n - 1), "AH/AR": tie}).startswith("the run did not"))


class Start2(unittest.TestCase):
    BANNERS = {"AB": {"banner": "transport=congestion=bbr", "sha256": "a"},
               "AR": {"banner": "transport=congestion=bbr,bbr_delivery_rate", "sha256": "a"},
               "AS": {"banner": "transport=congestion=bbr,bbr_delivery_rate,bbr_nominal_start_rounds=10", "sha256": "a"}}
    FEW = {("AS", "LOSS"): (0, 40), ("AB", "LOSS"): (20, 40), ("AS", "JIT"): (0, 40), ("AB", "JIT"): (30, 40)}

    def visit(self, label, form="LOSS", taken=2_500_000):
        return {"label": label, "form": form, "cell": "J1", "round": 0, "trace": [{"takenMax": taken}]}

    def words(self, ar_ab="tie", as_ab="tie", as_ar="tie", costs=2):
        ar = {k: ("costs" if i < costs else ar_ab) for i, k in enumerate(START2)}
        return {"AR/AB": ar, "AS/AB": {k: as_ab for k in START2}, "AS/AR": {k: as_ar for k in START2}}

    def test_a_clean_run_breaks_nothing(self):
        """One binary, the three banners, samples under the bound: nothing broken; JIT's samples are not bounded."""
        rows = [self.visit("AR"), self.visit("AS"), self.visit("AB", taken=None), self.visit("AS", "JIT", 9_000_000)]
        self.assertEqual(start2_firm(rows, self.BANNERS), [])

    def test_wrong_banners_binaries_and_samples_are_named(self):
        """AS needs its rounds and not the hold's, AR neither, all on one binary; an AS sample 3x the link off JIT is named."""
        self.assertEqual(len(start2_firm([], self.BANNERS | {"AS": self.BANNERS["AR"]})), 1)
        self.assertEqual(len(start2_firm([], self.BANNERS | {"AR": self.BANNERS["AS"]})), 1)
        self.assertEqual(len(start2_firm([], self.BANNERS | {"AS": {"banner": self.BANNERS["AS"]["banner"] + ",bbr_upstream_sample_rounds=10", "sha256": "a"}})), 1)
        self.assertEqual(len(start2_firm([], self.BANNERS | {"AS": self.BANNERS["AS"] | {"sha256": "b"}})), 1)
        self.assertEqual(len(start2_firm([self.visit("AS", "CLEAN", 40_000_000)], self.BANNERS)), 1)

    def test_the_verdict_words(self):
        """Recovers when AS helps on half of AR's costs and costs nothing against AB; worth carrying only with no cost
        and fewer blown visits on LOSS and JIT."""
        v = start2_verdict(self.words(as_ar="helps"), self.FEW)
        self.assertIn("the start recovers", v)
        self.assertIn("worth carrying", v)
        self.assertIn("does not recover", start2_verdict(self.words(), self.FEW))
        self.assertIn("does not recover", start2_verdict(self.words(as_ar="helps", as_ab="costs"), self.FEW))
        many = self.FEW | {("AS", "JIT"): (30, 40)}
        self.assertIn("not the start to carry", start2_verdict(self.words(as_ar="helps"), many))
        self.assertIn("is not read", start2_verdict(self.words(costs=0), self.FEW))

if __name__ == "__main__":
    unittest.main()
