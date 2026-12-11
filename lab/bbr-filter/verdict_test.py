import math, unittest
from verdict import fisher_fewer


class FisherTest(unittest.TestCase):
    def test_none_of_twenty_against_fourteen_of_forty_is_fewer(self):
        """0 of 20 against 14 of 40 by chance has p = C(46,20)/C(60,20): 60 visits, 46 calm, AF draws 20."""
        p = fisher_fewer(0, 20, 14, 40)
        self.assertAlmostEqual(p, math.comb(46, 20) / math.comb(60, 20), places=12)
        self.assertLess(p, 0.05)

    def test_equal_rates_are_not_fewer(self):
        """7 of 20 against 14 of 40 is the same rate: p well above 0.05."""
        self.assertGreater(fisher_fewer(7, 20, 14, 40), 0.5)


if __name__ == "__main__":
    unittest.main()
