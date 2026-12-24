"""The release's Linux-only calls replaced for a macOS build: its own lab/safari-session/macos_build.py, then the
WebSocket listener's TCP_USER_TIMEOUT, which macOS lacks. docs/client/evidence/safari-draws-the-release.md §2"""
import subprocess
import sys
from pathlib import Path

RELEASE = Path(sys.argv[1]).resolve()
PATH = RELEASE / "server/src/transport/websocket.rs"
SWAPS = [
    ("""    SockRef::from(&listener).set_tcp_user_timeout(Some(USER_TIMEOUT)).context("TCP_USER_TIMEOUT")?;""",
     """    let _ = USER_TIMEOUT;"""),
    ("""    SockRef::from(listener).tcp_user_timeout().ok().flatten()""",
     """    let _ = listener;
    None"""),
]

subprocess.run([sys.executable, RELEASE / "lab/safari-session/macos_build.py"], check=True)
text = PATH.read_text()
for old, new in SWAPS:
    if text.count(old) != 1:
        sys.exit(f"macos_build: the code to replace is not in {PATH} once: {old.strip()}")
    text = text.replace(old, new)
PATH.write_text(text)
print(f"macos_build: {len(SWAPS)} more Linux-only calls replaced in {PATH.name}")
