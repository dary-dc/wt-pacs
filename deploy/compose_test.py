"""deploy/compose.yml as docker compose resolves it, alone and with compose.host.yml, every profile on."""
import json
import subprocess
import unittest
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent


def services(*files: str) -> dict:
    args = [a for f in files for a in ("-f", str(DEPLOY / f))]
    out = subprocess.run(["docker", "compose", *args, "--profile", "*", "config", "--format", "json"],
                         check=True, capture_output=True, text=True).stdout
    return json.loads(out)["services"]


class TheOneServerServesTheWebSocket(unittest.TestCase):
    def check(self, *files: str) -> None:
        servers = {n: s for n, s in services(*files).items() if s.get("image") == "wt-pacs-server"}
        self.assertEqual(set(servers), {"server"})
        self.assertIn("--websocket", servers["server"].get("command") or [])

    def test_published(self):
        """With compose.yml alone, the one server service, `server`, starts with `--websocket`; a pair is served by it
        under EVERY_SERIES, so no second server exists."""
        self.check("compose.yml")

    def test_host_network(self):
        """With compose.host.yml too, it is still the one server, and it still starts with `--websocket`."""
        self.check("compose.yml", "compose.host.yml")


if __name__ == "__main__":
    unittest.main()
