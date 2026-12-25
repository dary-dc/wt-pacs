#!/usr/bin/env python3
import unittest

import run


class Rows(unittest.TestCase):
    def test_the_switch_clients_dashes_and_the_apps_empty_columns_read_as_none(self):
        self.assertEqual(run.row_of("12\tdial\t-\t-\tconn=0"), [12, "dial", None, None, "conn=0"])
        self.assertEqual(run.row_of("5\tlast_byte\t3\t100\t-"), [5, "last_byte", 3, 100, ""])
        self.assertEqual(run.row_of("7\tnetwork\t\t\tlost=102"), [7, "network", None, None, "lost=102"])

    def test_a_header_or_a_stray_line_is_not_a_row(self):
        self.assertIsNone(run.row_of("t_us\tevent\tframe\tbytes\tnote"))
        self.assertIsNone(run.row_of("error: something"))


if __name__ == "__main__":
    unittest.main()
