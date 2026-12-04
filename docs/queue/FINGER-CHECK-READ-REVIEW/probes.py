"""Probes of finger.py at 2bb222f3a for the review's findings; run from lab/devices: python3 PATH/probes.py"""
import finger
from finger_test import kept, rest

# N1: slice 1 painted; 2 asked at 100; the hand back on 1 at 120 (no longer behind); rests; 3 asked at 2000, painted at 2050.
r = finger.judge(kept([(1, 0), (2, 100), (1, 120), (3, 2000)], [(1, 20), (3, 2050)], rest(3)), 0, {"slice": 3})
print("N1 stillMs", r["stillMs"], "(the rule as written: 50)")

# N2: the test the surviving mutant 'bound from the last ask' needs: 1 asked, overtaken by 2; 1 asked again, painted; then 5.
r = finger.judge(kept([(1, 0), (2, 10), (1, 3000), (5, 4000)], [(2, 40), (1, 3020), (5, 4030)], rest(5)), 0, {"slice": 5})
print("N2 shown", r["shown"], "(expected [3, 4])")
