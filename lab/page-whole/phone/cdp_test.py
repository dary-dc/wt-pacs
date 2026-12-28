"""cdp.py's refusal, with adb and DevTools faked: python3 -I lab/page-whole/phone/cdp_test.py"""
import io
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv[1:2] = [str(HERE.parents[2])]
import cdp  # noqa: E402


class Cdp(unittest.TestCase):
    def call(self, answering: str, what: str, *args: str):
        """cdp.main with `answering` as the socket's Android-Package; every URL it opens and every page it asks for."""
        opened = []

        def urlopen(url, timeout):
            opened.append(url)
            return io.BytesIO(json.dumps({"Android-Package": answering, "Browser": "Chrome/1"}).encode())
        with mock.patch.object(cdp.subprocess, "run"), mock.patch.object(cdp.urllib.request, "urlopen", urlopen), \
                mock.patch.object(cdp, "page", side_effect=AssertionError("page reached")) as page, mock.patch("sys.stdout", io.StringIO()):
            try:
                got = cdp.main("wtpacs_kit_devtools_remote", "com.chrome.beta", what, *args)
            except SystemExit as e:
                got = e.code
        return got, opened, page.call_count

    def test_every_call_is_refused_when_another_package_answers(self):
        """The owner's stable Chrome on the socket: package, read, view and clear exit 3, no page touched, only /json/version opened."""
        for what, args in (("package", ()), ("read", ("1", "1")), ("view", ()), ("clear", ("http://a",))):
            got, opened, pages = self.call("com.android.chrome", what, *args)
            self.assertEqual((got, pages), (3, 0), what)
            self.assertEqual(opened, [f"http://127.0.0.1:{cdp.PORT}/json/version"], what)

    def test_a_socket_that_never_answers_is_refused(self):
        """Nothing listening on the kit's socket: refused once the wait is over, no page asked."""
        def urlopen(url, timeout):
            raise ConnectionRefusedError
        with mock.patch.object(cdp.subprocess, "run"), mock.patch.object(cdp.urllib.request, "urlopen", urlopen), \
                mock.patch.object(cdp.time, "sleep"), mock.patch.object(cdp.time, "monotonic", side_effect=range(0, 1000, 10)), \
                mock.patch.object(cdp, "page", side_effect=AssertionError("page reached")), mock.patch("sys.stdout", io.StringIO()):
            with self.assertRaises(SystemExit) as e:
                cdp.main("wtpacs_kit_devtools_remote", "com.chrome.beta", "view")
        self.assertEqual(e.exception.code, 3)

    def test_a_browser_that_answers_after_its_start_is_waited_for(self):
        """The socket refuses twice, as a browser just launched does, then answers as the package passed: answered."""
        answers = [ConnectionRefusedError(), ConnectionResetError()]

        def urlopen(url, timeout):
            if answers:
                raise answers.pop(0)
            return io.BytesIO(json.dumps({"Android-Package": "com.chrome.beta", "Browser": "Chrome/1"}).encode())
        with mock.patch.object(cdp.subprocess, "run"), mock.patch.object(cdp.urllib.request, "urlopen", urlopen), \
                mock.patch.object(cdp.time, "sleep"):
            self.assertEqual(cdp.main("s", "com.chrome.beta", "package")["package"], "com.chrome.beta")

    def test_the_package_passed_is_answered(self):
        got, _, _ = self.call("com.chrome.beta", "package")
        self.assertEqual(got, {"package": "com.chrome.beta", "browser": "Chrome/1"})


if __name__ == "__main__":
    unittest.main(argv=sys.argv[:1])
