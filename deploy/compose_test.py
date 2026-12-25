"""deploy/compose.yml as docker compose resolves it, alone, with compose.host.yml and with compose.web-host.yml, every profile on."""
import json
import os
import subprocess
import unittest
from pathlib import Path

DEPLOY = Path(__file__).resolve().parent


def services(*files: str, env: dict | None = None) -> dict:
    args = [a for f in files for a in ("-f", str(DEPLOY / f))]
    out = subprocess.run(["docker", "compose", *args, "--profile", "*", "config", "--format", "json"],
                         check=True, capture_output=True, text=True, env={**os.environ, **(env or {})}).stdout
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



class TheServerKeepsTheVisitReports(unittest.TestCase):
    def test_the_server_mounts_the_reports_and_web_does_not(self):
        """In either mode the `visit-reports` volume is mounted in `server` at `/reports`, with `VISIT_REPORTS` 1 unless
        set, and in no other service: nginx keeps no report."""
        for files in (("compose.yml",), ("compose.yml", "compose.host.yml")):
            with self.subTest(files=files):
                found = services(*files)
                mounts = {n: {v["target"] for v in s.get("volumes", []) if v.get("source") == "visit-reports"} for n, s in found.items()}
                self.assertEqual(mounts, {"server": {"/reports"}, "web": set()})
                self.assertEqual(found["server"]["environment"]["VISIT_REPORTS"], "1")
                self.assertNotIn("VISIT_REPORTS", found["web"]["environment"])

    def test_web_on_the_hosts_network(self):
        """compose.web-host.yml puts web on the host's network, publishing nothing, its tunnel to the server's own address
        and 443 bound on it; the server's transport file then names the WebSocket on 443, where nginx's `/id/` is."""
        found = services("compose.yml", "compose.host.yml", "compose.web-host.yml", env={"DOMAIN": "pacs.example", "PUBLISH_ADDR": "192.0.2.7"})
        web = found["web"]
        self.assertEqual(web.get("network_mode"), "host")
        self.assertFalse(web.get("ports"))
        self.assertEqual((web["environment"]["WS_UPSTREAM"], web["environment"]["TLS_ADDR"]), ("192.0.2.7:4433", "192.0.2.7"))
        self.assertEqual(found["server"]["environment"]["WS_URL"], "wss://pacs.example/")

class OnlyATunnelledServerTakesTheReaderFromItsProxy(unittest.TestCase):
    def check(self, *files: str, env: dict | None = None) -> None:
        resolved = services(*files, env=env)
        tunnelled = (resolved["web"].get("environment", {}).get("WS_UPSTREAM") or "").split(":")[0]
        for name, s in resolved.items():
            if s.get("image") != "wt-pacs-server":
                continue
            with self.subTest(service=name):
                reached_directly = any(p.get("protocol") == "tcp" for p in s.get("ports", [])) or s.get("network_mode") == "host"
                behind = "--websocket-behind-proxy" in (s.get("command") or [])
                self.assertEqual(behind, name == tunnelled and not reached_directly)

    def test_published(self):
        """With compose.yml alone, `server`, whose WebSocket and visit reports nginx's tunnel alone reaches, takes each
        reader's address from nginx."""
        self.check("compose.yml")

    def test_host_network(self):
        """With compose.host.yml too, no server takes its reader from a proxy: each WebSocket is dialled directly."""
        self.check("compose.yml", "compose.host.yml")

    def test_web_on_the_hosts_network(self):
        """With compose.web-host.yml, the server's TCP 4433 is on the host's address, which a reader can dial, so it takes
        no reader from a proxy: every tunnelled reader counts as nginx's one address, a limit deploy/README.md names."""
        self.check("compose.yml", "compose.host.yml", "compose.web-host.yml", env={"DOMAIN": "pacs.example", "PUBLISH_ADDR": "192.0.2.7"})

if __name__ == "__main__":
    unittest.main()
