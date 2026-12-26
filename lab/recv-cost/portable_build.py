"""Lets series-server and pack-series build on macOS or Windows for this job alone: the Linux-only calls replaced, the
send path untouched. docs/native/evidence/computer-receive-cost.md §3 (Server).

    python3 lab/recv-cost/portable_build.py darwin|win32
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Windows has no `pread`: `seek_read` with an offset is its positioned read.
WINDOWS_FILE_EXT = """trait FileExt {
    fn read_at(&self, buf: &mut [u8], offset: u64) -> std::io::Result<usize>;
    fn read_exact_at(&self, mut buf: &mut [u8], mut offset: u64) -> std::io::Result<()> {
        while !buf.is_empty() {
            match self.read_at(buf, offset)? {
                0 => return Err(std::io::ErrorKind::UnexpectedEof.into()),
                n => {
                    buf = &mut buf[n..];
                    offset += n as u64;
                }
            }
        }
        Ok(())
    }
}
impl FileExt for std::fs::File {
    fn read_at(&self, buf: &mut [u8], offset: u64) -> std::io::Result<usize> {
        std::os::windows::fs::FileExt::seek_read(self, buf, offset)
    }
}"""

BOTH = [
    ("server/src/media/frame_store.rs", """    let iov = libc::iovec {
        iov_base: buf.as_mut_ptr() as *mut libc::c_void,
        iov_len: buf.len(),
    };
    // SAFETY: `iov` describes `buf`, live and exclusively borrowed for the call.
    let n = unsafe {
        libc::preadv2(file.as_raw_fd(), &iov, 1, offset as libc::off_t, libc::RWF_NOWAIT)
    };
    if n < 0 {
        return Err(std::io::Error::last_os_error());
    }
    Ok(n as usize)""", """    file.read_at(buf, offset)"""),
    ("server/src/media/frame_store.rs", """        unsafe {
            libc::posix_fadvise(
                self.file.as_raw_fd(),
                offset as libc::off_t,
                len as libc::off_t,
                libc::POSIX_FADV_WILLNEED,
            );
        }""", """        let _ = (offset, len);"""),
    ("server/src/transport/websocket.rs",
     """    SockRef::from(&listener).set_tcp_user_timeout(Some(USER_TIMEOUT)).context("TCP_USER_TIMEOUT")?;""",
     """    let _ = USER_TIMEOUT;"""),
]

# Rust's Command finds System32's WSL `bash` before PATH's; Git's takes a drive letter only as a POSIX path.
GIT_BASH = r'std::process::Command::new(r"C:\Program Files\Git\bin\bash.exe")'
WINDOWS = [
    *[(f"patched/{crate}/build.rs", 'std::process::Command::new("bash")', GIT_BASH)
      for crate in ("quinn-proto", "quinn", "wtransport")],
    ("scripts/patch_crate.sh", '  *) OUT="$2"', '  *) OUT="$(cygpath -u "$2")"'),
    ("server/src/media/frame_store.rs", """use std::os::unix::fs::FileExt;
use std::os::unix::io::AsRawFd;""", WINDOWS_FILE_EXT),
    ("server/src/media/frame_store.rs", """    let wrote = file.write_at(&[0u8; 4096], 0);""",
     """    let wrote = std::os::windows::fs::FileExt::seek_write(&file, &[0u8; 4096], 0);"""),
    ("common/series-bundle/src/format.rs", """use std::os::unix::fs::FileExt;""", WINDOWS_FILE_EXT),
    ("common/series-bundle/src/writer.rs", """        File::open(dir)
            .and_then(|d| d.sync_all())
            .with_context(|| format!("fsync {}", dir.display()))""", """        let _ = dir;
        Ok(())"""),
    ("server/src/media/series_tree.rs", """use std::os::unix::fs::MetadataExt;
""", ""),
    ("server/src/media/series_tree.rs", """    Ok((meta.dev(), meta.ino()))""", """    let _ = meta;
    Ok((0, 0))"""),
    ("server/src/main.rs", """    use tokio::signal::unix::{signal, SignalKind};
    let mut term = match signal(SignalKind::terminate()) {
        Ok(stream) => stream,
        Err(err) => {
            tracing::warn!(%err, "SIGTERM handler unavailable; SIGINT only");
            let _ = tokio::signal::ctrl_c().await;
            return;
        }
    };
    tokio::select! {
        _ = tokio::signal::ctrl_c() => {}
        _ = term.recv() => {}
    }""", """    let _ = tokio::signal::ctrl_c().await;"""),
]

if sys.argv[1:] not in (["darwin"], ["win32"]):
    sys.exit(__doc__)
swaps = BOTH + (WINDOWS if sys.argv[1] == "win32" else [])
for name, old, new in swaps:
    path = ROOT / name
    text = path.read_text()
    if text.count(old) != 1:
        sys.exit(f"portable_build: the code to replace is not in {name} once: {old.strip().splitlines()[0]}")
    path.write_text(text.replace(old, new))
print(f"portable_build: {len(swaps)} Linux-only calls replaced for {sys.argv[1]}")
