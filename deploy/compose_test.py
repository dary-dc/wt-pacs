"""deploy/compose.yml as docker compose resolves it, alone, with compose.host.yml and with compose.web-host.yml, the pair's profile on."""
import json
import os
import subprocess
import unittest
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent


def services(*files: str, env: dict | None = None) -> dict:
    args = [a for f in files for a in ("-f", str(DEPLOY / f))]
    out = subprocess.run(["docker", "compose", *args, "--profile", "pair", "config", "--format", "json"],
                         check=True, capture_output=True, text=True, env={**os.environ, **(env or {})}).stdout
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


class TheServerKeepsTheVisitReports(unittest.TestCase):
    def test_the_server_mounts_the_reports_and_web_does_not(self):
        """In either mode the `visit-reports` volume is mounted in `server` at `/reports`, with `VISIT_REPORTS` 1 unless
        set, and in no other service: nginx keeps no report, and the exact server is not asked to keep any."""
        for files in (("compose.yml",), ("compose.yml", "compose.host.yml")):
            with self.subTest(files=files):
                found = services(*files)
                mounts = {n: {v["target"] for v in s.get("volumes", []) if v.get("source") == "visit-reports"} for n, s in found.items()}
                self.assertEqual(mounts, {"server": {"/reports"}, "exact": set(), "web": set()})
                self.assertEqual(found["server"]["environment"]["VISIT_REPORTS"], "1")
                self.assertNotIn("VISIT_REPORTS", found["web"]["environment"])
        exact = services("compose.yml", "compose.host.yml")["exact"]
        self.assertNotEqual(exact["environment"].get("VISIT_REPORTS"), "1")

    def test_web_on_the_hosts_network(self):
        """compose.web-host.yml puts web on the host's network, publishing nothing, its tunnel to the server's own address
        and 443 bound on it; the server's transport file then names the WebSocket on 443, where nginx's `/id/` is."""
        found = services("compose.yml", "compose.host.yml", "compose.web-host.yml", env={"DOMAIN": "pacs.example", "PUBLISH_ADDR": "192.0.2.7"})
        web = found["web"]
        self.assertEqual(web.get("network_mode"), "host")
        self.assertFalse(web.get("ports"))
        self.assertEqual((web["environment"]["WS_UPSTREAM"], web["environment"]["TLS_ADDR"]), ("192.0.2.7:4433", "192.0.2.7"))
        self.assertEqual(found["server"]["environment"]["WS_URL"], "wss://pacs.example/")


if __name__ == "__main__":
    unittest.main()
