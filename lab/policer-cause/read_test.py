"""read.py's two rule functions against rule.md: `python3 -I lab/policer-cause/read_test.py`."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read import intervention, reproduced  # noqa: E402


class Rule(unittest.TestCase):
    def test_reproduced_needs_x4_and_no_overlap(self):
        """x4 on the medians with every policed round above the slowest shaped one reproduces; either missing does not."""
        self.assertTrue(reproduced([40, 41, 45], [9, 10, 11]))
        self.assertFalse(reproduced([30, 39, 45], [9, 10, 11]), "median x3.9")
        self.assertFalse(reproduced([10.5, 41, 45], [9, 10, 11]), "a policed round under the slowest shaped one")
        self.assertIsNone(reproduced([], [1]))

    def test_intervention_holds_refutes_or_leaves_undecided(self):
        """Half the median with every off round under on's median holds; x0.8-1.25 refutes; between is not decided."""
        self.assertEqual(intervention([4, 5, 6], [10, 12, 14]), "holds")
        self.assertEqual(intervention([4, 5, 13], [10, 12, 14]), "not decided", "an off round above on's median")
        self.assertEqual(intervention([11, 12, 13], [10, 12, 14]), "refuted")
        self.assertEqual(intervention([8, 8.5, 9], [10, 12, 14]), "not decided")


if __name__ == "__main__":
    unittest.main()
