#!/usr/bin/env python3
"""stdin to stdout with the lab host masked: LAB_HOST_URL whole, its host name and every parent domain, and any global IP address.
Without LAB_HOST_URL only the addresses are masked; a LAB_HOST_URL with no host name is refused. docs/design/net-client-actions.md §4"""
import ipaddress
import os
import re
import sys
from urllib.parse import urlsplit

IPV4 = re.compile(r"(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?!\d|\.\d)")
IPV6 = re.compile(r"(?<![\w:])[0-9A-Fa-f]{0,4}(?::[0-9A-Fa-f]{0,4}){2,7}(?![\w:])")


def names(url):
    """What names the host in `url`, longest first: the URL, the host, and its parent domains down to two labels."""
    host = urlsplit(url).hostname
    if not host:
        raise ValueError("LAB_HOST_URL names no host")
    labels = host.rstrip(".").split(".")
    parents = [] if re.fullmatch(r"[\d.]+|[0-9a-f:]+", host) else [".".join(labels[i:]) for i in range(1, len(labels) - 1)]
    return [url, host, *parents]


def is_global(text):
    try:
        return ipaddress.ip_address(text).is_global
    except ValueError:
        return False


def scrub(line, hidden):
    for name in hidden:
        line = re.sub(re.escape(name), "<host>", line, flags=re.I)
    for form in (IPV4, IPV6):
        line = form.sub(lambda m: "<address>" if is_global(m.group()) else m.group(), line)
    return line


if __name__ == "__main__":
    url = os.environ.get("LAB_HOST_URL", "")
    try:
        hidden = names(url) if url else []
    except ValueError as e:
        sys.exit(f"scrub: {e}; nothing printed")
    for line in sys.stdin:
        sys.stdout.write(scrub(line, hidden))
        sys.stdout.flush()
