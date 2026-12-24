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



class OnlyATunnelledServerTakesTheReaderFromItsProxy(unittest.TestCase):
    def check(self, *files: str) -> None:
        resolved = services(*files)
        tunnelled = (resolved["web"].get("environment", {}).get("WS_UPSTREAM") or "").split(":")[0]
        for name, s in resolved.items():
            if s.get("image") != "wt-pacs-server":
                continue
            with self.subTest(service=name):
                reached_directly = any(p.get("protocol") == "tcp" for p in s.get("ports", [])) or s.get("network_mode") == "host"
                behind = "--websocket-behind-proxy" in (s.get("command") or [])
                self.assertEqual(behind, name == tunnelled and not reached_directly)

    def test_published(self):
        """With compose.yml alone, `server`, whose WebSocket nginx's tunnel alone reaches, takes each reader's address
        from nginx; `exact`, whose TCP 4434 is published, does not, or a reader could name any address it liked."""
        self.check("compose.yml")

    def test_host_network(self):
        """With compose.host.yml too, no server takes its reader from a proxy: each WebSocket is dialled directly."""
        self.check("compose.yml", "compose.host.yml")

if __name__ == "__main__":
    unittest.main()
