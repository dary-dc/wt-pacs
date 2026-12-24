"""Lets server/ build on macOS for this job alone: the Linux-only calls replaced. docs/transport/evidence/safari-session.md §The server on macOS."""
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "server/src"
SWAPS = [
    ("media/frame_store.rs", """    let n = unsafe {
        libc::preadv2(file.as_raw_fd(), &iov, 1, offset as libc::off_t, libc::RWF_NOWAIT)
    };""",
     """    let _ = (file, offset, &iov);
    if true {
        return Err(std::io::Error::from_raw_os_error(libc::ENOSYS));
    }
    let n: isize = -1;"""),
    ("media/frame_store.rs", """        unsafe {
            libc::posix_fadvise(
                self.file.as_raw_fd(),
                offset as libc::off_t,
                len as libc::off_t,
                libc::POSIX_FADV_WILLNEED,
            );
        }""",
     """        let _ = (offset, len);"""),
    ("transport/websocket.rs", """    SockRef::from(&listener).set_tcp_user_timeout(Some(USER_TIMEOUT)).context("TCP_USER_TIMEOUT")?;""",
     """    let _ = USER_TIMEOUT;"""),
    ("transport/websocket.rs", """    SockRef::from(listener).tcp_user_timeout().ok().flatten()""",
     """    let _ = listener;
    None"""),
]

for name, old, new in SWAPS:
    path = SRC / name
    text = path.read_text()
    if text.count(old) != 1:
        sys.exit(f"macos_build: the code to replace is not in {path} once: {old.strip().splitlines()[0]}")
    path.write_text(text.replace(old, new))
print(f"macos_build: {len(SWAPS)} Linux-only calls replaced")
