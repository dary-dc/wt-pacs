#!/usr/bin/env python3
"""lab/host/idle_deploys.py: the settings alternate 0, 1, 1, 0 on the host's clock, 1 is an override and 0 the deployed
compose, a block holds only when every switched container read its setting back, and the words are checked."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import idle_deploys as idle  # noqa: E402


class IdleDeploys(unittest.TestCase):
    def test_blocks_alternate_in_pairs_starting_at_the_deployed_value(self):
        """0 1 1 0 0 1 1 0: each setting as often first as second, the deploy's own value first."""
        self.assertEqual([idle.setting(k) for k in range(8)], list("01100110"))

    def test_one_is_an_override_of_both_switched_services_and_zero_is_the_deploy(self):
        """1 recreates server and web with the sysctl at 1; 0 adds no file, so the deployed compose's 0 holds."""
        self.assertIsNone(idle.override("0"))
        self.assertEqual(idle.override("1"), {"services": {
            "server": {"sysctls": {"net.ipv4.tcp_slow_start_after_idle": "1"}},
            "web": {"sysctls": {"net.ipv4.tcp_slow_start_after_idle": "1"}}}})

    def test_a_block_holds_only_when_both_switched_containers_read_its_setting(self):
        """The host stays at 1 and is not part of the check; a container absent or at the other value drops the block."""
        line = idle.log_line(1, 3, "0", {"server": "0", "web": "0", "host": "1"})
        self.assertEqual(line, "1,3,0,server=0 web=0 host=1")
        self.assertTrue(idle.held(line))
        self.assertFalse(idle.held(idle.log_line(1, 3, "0", {"server": "0", "web": "1", "host": "1"})))
        self.assertFalse(idle.held(idle.log_line(1, 3, "1", {"server": "absent", "web": "1", "host": "1"})))

    def test_words(self):
        """block_s, blocks, an optional profile and the series; the serve time fits h3.py's limit."""
        self.assertEqual(idle.parsed(["block_s=300", "blocks=9", "dbts_b1", "usb_cine"]), (300, 9, None, ["dbts_b1", "usb_cine"]))
        self.assertEqual(idle.parsed(["block_s=600", "blocks=4", "profile=loss1-40", "dbts_b1"])[2], "loss1-40")
        for bad in (["blocks=9", "dbts_b1"], ["block_s=300", "blocks=9"], ["block_s=300", "blocks=10", "dbts_b1"],
                    ["block_s=300", "blocks=2", "profile=a;b", "dbts_b1"], ["block_s=300", "blocks=2", "x/y"]):
            with self.assertRaises(ValueError, msg=bad):
                idle.parsed(bad)


if __name__ == "__main__":
    unittest.main()
