import unittest

import radio

DUMP = """Statistics since last charge:
  Time on battery: 2m 0s 3ms (100.0%) realtime
  Screen on: 2m 0s 1ms (100.0%) 0x
  Mobile radio active: 41s 200ms (34.3%) 6x
  Mobile network: 12.0KB received, 3.0KB sent (packets 20 received, 18 sent)
  Wifi Rx: 1s 2ms (0.8%)
  Wake lock com.example.private:sync realtime
  u0a12:
    Wi-Fi network: 9.0KB received, 1.0KB sent (packets 9 received, 3 sent)
    Wake lock com.example.other realtime
  u0a245:
    Mobile network: 7.0KB received, 2.0KB sent (packets 8 received, 7 sent)
    Wi-Fi network: 0B received, 0B sent (packets 0 received, 0 sent)
    Wake lock *alarm* realtime
  1000:
    Mobile network: 1.0KB received, 1.0KB sent (packets 1 received, 1 sent)
"""


class Radio(unittest.TestCase):
    def test_keeps_the_devices_radio_lines_and_the_apps_own_and_nothing_of_any_other_app(self):
        """The device's radio and network lines before any uid heading, and those under the app's heading alone: no
        other uid's lines and no wake lock or package name, which would name the phone's other apps."""
        got = radio.radio(DUMP, 10245)
        self.assertEqual(got["heading"], "u0a245")
        self.assertEqual(got["device"], ["Time on battery: 2m 0s 3ms (100.0%) realtime", "Screen on: 2m 0s 1ms (100.0%) 0x",
                                         "Mobile radio active: 41s 200ms (34.3%) 6x",
                                         "Mobile network: 12.0KB received, 3.0KB sent (packets 20 received, 18 sent)",
                                         "Wifi Rx: 1s 2ms (0.8%)"])
        self.assertEqual(got["app"], ["Mobile network: 7.0KB received, 2.0KB sent (packets 8 received, 7 sent)",
                                      "Wi-Fi network: 0B received, 0B sent (packets 0 received, 0 sent)"])
        self.assertNotIn("example", repr(got))

    def test_an_app_that_used_no_radio_has_no_lines_of_its_own(self):
        """An app whose uid the dump does not list gets no lines, not another uid's."""
        self.assertEqual(radio.radio(DUMP, 10999)["app"], [])


if __name__ == "__main__":
    unittest.main()
