"""deploy/compose.yml as docker compose resolves it, alone and with compose.host.yml, the pair's profile on."""
import json
import subprocess
import unittest
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent


def services(*files: str) -> dict:
    args = [a for f in files for a in ("-f", str(DEPLOY / f))]
    out = subprocess.run(["docker", "compose", *args, "--profile", "pair", "config", "--format", "json"],
                         check=True, capture_output=True, text=True).stdout
    return json.loads(out)["services"]


class EveryServerServesTheWebSocket(unittest.TestCase):
    def check(self, *files: str) -> None:
        servers = {n: s for n, s in services(*files).items() if s.get("image") == "wt-pacs-server"}
        self.assertEqual(set(servers), {"server", "exact"})
        for name, s in servers.items():
            with self.subTest(service=name):
                self.assertIn("--websocket", s.get("command") or [])

    def test_published(self):
        """With compose.yml alone, `server` and `exact` each start with `--websocket`, so `?client=ws` on an
        optimal-quality pair finds a listener for its exact frames behind the published TCP 4434."""
        self.check("compose.yml")

    def test_host_network(self):
        """With compose.host.yml too, both servers still start with `--websocket`."""
        self.check("compose.yml", "compose.host.yml")

    def test_exact_publishes_its_tcp(self):
        """`exact` publishes TCP 4434, the port its WebSocket is dialled on when its transport file names no `ws_url`, onto
        4433, the container port the server binds when started with no `--port`."""
        ports = {(p.get("published"), p.get("target"), p.get("protocol")) for p in services("compose.yml")["exact"]["ports"]}
        self.assertIn(("4434", 4433, "tcp"), ports)


if __name__ == "__main__":
    unittest.main()
