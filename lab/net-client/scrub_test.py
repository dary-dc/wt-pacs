#!/usr/bin/env python3
"""lab/net-client/scrub.py and check.sh's pipe: no line the check prints, on stdout or stderr, names the lab host."""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import scrub  # noqa: E402

URL = "https://Lab.Example-Owner.net:8443/?series=ct"


def test_the_host_in_a_navigation_error_is_masked_whatever_its_case_and_the_secret_whole():
    hidden = scrub.names(URL)
    line = "page.goto: net::ERR_CONNECTION_REFUSED at https://lab.example-owner.net:8443/?series=ct&check=1 (LAB.EXAMPLE-OWNER.NET)"
    out = scrub.scrub(line, hidden)
    assert "example-owner" not in out.lower(), out
    assert out == "page.goto: net::ERR_CONNECTION_REFUSED at <host>&check=1 (<host>)", out
    assert scrub.scrub(f"url={URL}", hidden) == "url=<host>"


def test_a_parent_domain_is_masked_as_a_wildcard_certificate_would_name_it():
    assert scrub.scrub("certificate for *.example-owner.net", scrub.names(URL)) == "certificate for *.<host>"


def test_a_host_given_by_address_is_masked_and_private_and_loopback_addresses_are_kept():
    hidden = scrub.names("https://203.0.113.7/")
    line = "203.0.113.7 via 10.1.0.4, 192.168.1.2 and 127.0.0.1"
    assert scrub.scrub(line, hidden) == "<host> via 10.1.0.4, 192.168.1.2 and 127.0.0.1"


def test_any_global_address_is_masked_with_no_url_given_as_the_reader_runs_it():
    line = "resolved to 8.8.4.4 and 2606:4700:4700::1111 at 16:19:13, kernel=7.0.0-1018-aws rmem_max=4194304"
    assert scrub.scrub(line, []) == "resolved to <address> and <address> at 16:19:13, kernel=7.0.0-1018-aws rmem_max=4194304"


def test_an_address_ending_a_sentence_is_masked_and_a_dotted_version_is_not():
    line = "Failed to connect to 8.8.4.4. Retrying 8.8.4.4.:443; chromium 8.8.4.4.120"
    assert scrub.scrub(line, []) == "Failed to connect to <address>. Retrying <address>.:443; chromium 8.8.4.4.120"


def test_the_check_lines_that_name_no_host_pass_unchanged():
    for line in ["udp53=ok", "tcp_connect_ms=41.2 40.9 - 41.0 41.3", "round=0 arm=ts hosted, client ts: 3/3 received, fill 812 ms"]:
        assert scrub.scrub(line, scrub.names(URL)) == line


def test_a_url_with_no_host_name_is_refused_rather_than_printed_unmasked():
    r = subprocess.run([sys.executable, HERE / "scrub.py"], input="lab.example-owner.net\n", capture_output=True, text=True,
                       env={**os.environ, "LAB_HOST_URL": "lab.example-owner.net"})
    assert r.returncode != 0 and r.stdout == "", (r.returncode, r.stdout)


def test_check_sh_scrubs_stderr_and_fails_when_the_check_fails():
    """Stubs stand in for the network and the browser: the check prints the URL on stderr and exits 1."""
    with tempfile.TemporaryDirectory() as bin_dir:
        stubs = {
            "dig": "echo 140.82.112.3",
            "curl": "printf '0.004 0.045'",
            "npm": "echo /nowhere",
            "node": 'echo "page.goto: net::ERR_TIMED_OUT at $LAB_HOST_URL" >&2; exit 1',
        }
        for name, body in stubs.items():
            p = Path(bin_dir, name)
            p.write_text(f"#!/bin/sh\n{body}\n")
            p.chmod(0o755)
        env = {**os.environ, "PATH": f"{bin_dir}:{os.environ['PATH']}", "LAB_HOST_URL": URL}
        r = subprocess.run(["bash", HERE / "check.sh"], capture_output=True, text=True, env=env)
    assert r.returncode != 0, "a failed check must fail the job"
    assert "example-owner" not in (r.stdout + r.stderr).lower(), r.stdout + r.stderr
    assert "page.goto: net::ERR_TIMED_OUT at <host>" in r.stdout, r.stdout
    assert "tcp_connect_ms=41.0 41.0 41.0 41.0 41.0" in r.stdout, r.stdout


def test_check_sh_without_a_url_ends_green_with_no_host():
    env = {k: v for k, v in os.environ.items() if k != "LAB_HOST_URL"}
    r = subprocess.run(["bash", HERE / "check.sh"], capture_output=True, text=True, env=env)
    assert r.returncode == 0 and r.stdout.splitlines()[-1] == "no host", (r.returncode, r.stdout, r.stderr)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
