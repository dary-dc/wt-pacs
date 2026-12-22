"""Lets server/ build on macOS for this job alone: the two Linux-only calls replaced. docs/transport/evidence/safari-session.md §The server on macOS."""
import sys
from pathlib import Path

PATH = Path(__file__).resolve().parents[2] / "server/src/media/frame_store.rs"
SWAPS = [
    ("""    let n = unsafe {
        libc::preadv2(file.as_raw_fd(), &iov, 1, offset as libc::off_t, libc::RWF_NOWAIT)
    };""",
     """    let _ = (file, offset, &iov);
    if true {
        return Err(std::io::Error::from_raw_os_error(libc::ENOSYS));
    }
    let n: isize = -1;"""),
    ("""        unsafe {
            libc::posix_fadvise(
                self.file.as_raw_fd(),
                offset as libc::off_t,
                len as libc::off_t,
                libc::POSIX_FADV_WILLNEED,
            );
        }""",
     """        let _ = (offset, len);"""),
]

text = PATH.read_text()
for old, new in SWAPS:
    if text.count(old) != 1:
        sys.exit(f"macos_build: the code to replace is not in {PATH} once: {old.splitlines()[1].strip()}")
    text = text.replace(old, new)
PATH.write_text(text)
print(f"macos_build: {len(SWAPS)} Linux-only calls replaced in {PATH.name}")
