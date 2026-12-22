//! Server-side SBND reader. Why `pread` and not a memory mapping: `docs/adr/disk-access.md`.

use anyhow::{Context, Result};
use std::fs::File;
use std::os::unix::fs::FileExt;
use std::os::unix::io::AsRawFd;
use std::path::Path;
use series_bundle::read_layout;

#[cfg(test)]
use std::sync::atomic::{AtomicUsize, Ordering};
#[cfg(test)]
use std::sync::Mutex;

/// 64 KiB, a size tests make frames span several of. `docs/adr/disk-access.md`.
#[cfg(test)]
pub(crate) const TEST_CHUNK: usize = 64 * 1024;

/// Where a frame's codestream lives.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct FrameSpan {
    pub offset: u64,
    pub len: u32,
}

/// **Open once per series, never per session.** `docs/adr/disk-access.md` §Invariants.
pub struct FrameStore {
    file: File,
    index: Vec<(u64, u32)>,
    nowait: bool,
    /// Every probe returns nothing while `nowait` stays as probed, so a ring is still built.
    miss_every_probe: bool,
    /// Test-only ceiling on one `read_at_nowait`, for forcing a partial hit.
    #[cfg(test)]
    nowait_cap: Option<usize>,
    #[cfg(test)]
    pool_starts: AtomicUsize,
    #[cfg(test)]
    advised: Mutex<Vec<(u64, u64)>>,
    #[cfg(test)]
    failing_reads: AtomicUsize,
}

impl FrameStore {
    pub fn open(series_path: &Path) -> Result<Self> {
        let file = File::open(series_path)
            .with_context(|| format!("open series bundle {}", series_path.display()))?;
        let layout = read_layout(&file)
            .with_context(|| format!("read layout of {}", series_path.display()))?;
        Ok(Self::with_index(file, layout.index, layout.data_base as u64))
    }

    /// A series whose table another container's parser read: `lab/container-bench`.
    /// Every entry must lie inside `file`; nothing here checks it.
    pub fn with_index(file: File, index: Vec<(u64, u32)>, probe_at: u64) -> Self {
        Self {
            nowait: probe_nowait(&file, probe_at),
            miss_every_probe: false,
            file,
            index,
            #[cfg(test)]
            nowait_cap: None,
            #[cfg(test)]
            pool_starts: AtomicUsize::new(0),
            #[cfg(test)]
            advised: Mutex::new(Vec::new()),
            #[cfg(test)]
            failing_reads: AtomicUsize::new(0),
        }
    }

    /// Where this is false every read reports a miss, cached or not, so a caller that
    /// branches on a miss must gate on it — `docs/adr/disk-access.md` §The trap.
    pub fn nowait_supported(&self) -> bool {
        self.nowait
    }

    #[cfg(feature = "uring")]
    pub fn file(&self) -> &File {
        &self.file
    }

    pub fn frame_count(&self) -> u32 {
        self.index.len() as u32
    }

    /// Panics past `frame_count()`: the planner refuses out of range before anything reads.
    pub fn frame_span(&self, index: u32) -> FrameSpan {
        let (offset, len) = self.index[index as usize];
        FrameSpan { offset, len }
    }

    /// Never waits, which is what makes it safe on the executor. A short return means the
    /// rest must be read where blocking is allowed; `0` also means the flag was refused.
    pub fn read_at_nowait(&self, buf: &mut [u8], offset: u64) -> Result<usize> {
        if !self.nowait || self.miss_every_probe {
            return Ok(0);
        }
        #[cfg(test)]
        let buf = {
            let end = self.nowait_cap.unwrap_or(buf.len()).min(buf.len());
            &mut buf[..end]
        };
        let mut done = 0usize;
        while done < buf.len() {
            match preadv2_nowait(&self.file, &mut buf[done..], offset + done as u64) {
                Ok(0) => return Ok(done), // end of file, or nothing more available without waiting
                Ok(n) => done += n,
                Err(err) => {
                    return match err.raw_os_error() {
                        Some(libc::EAGAIN) => Ok(done),
                        Some(libc::EOPNOTSUPP) | Some(libc::ENOSYS) | Some(libc::EINVAL)
                            if done == 0 =>
                        {
                            Ok(0)
                        }
                        _ => Err(err).context("preadv2 RWF_NOWAIT"),
                    };
                }
            }
        }
        Ok(done)
    }

    /// Advisory: ask the kernel to bring `len` bytes from `offset` into the page cache. It
    /// copies nothing and never fails a read, so the result is not checked.
    pub fn advise_ahead(&self, offset: u64, len: u64) {
        #[cfg(test)]
        self.advised.lock().unwrap().push((offset, len));
        // SAFETY: `posix_fadvise` reads no user memory; a bad range is an errno, not UB.
        unsafe {
            libc::posix_fadvise(
                self.file.as_raw_fd(),
                offset as libc::off_t,
                len as libc::off_t,
                libc::POSIX_FADV_WILLNEED,
            );
        }
    }

    /// Call from a blocking pool, never the executor.
    pub fn read_at_blocking(&self, buf: &mut [u8], offset: u64) -> Result<()> {
        #[cfg(test)]
        {
            let fail = |n: usize| n.checked_sub(1);
            if self.failing_reads.fetch_update(Ordering::SeqCst, Ordering::SeqCst, fail).is_ok() {
                anyhow::bail!("read {} bytes at {offset}: failed by the test lever", buf.len());
            }
        }
        self.file
            .read_exact_at(buf, offset)
            .with_context(|| format!("read {} bytes at {offset}", buf.len()))
    }

    /// Force a partial hit: real bytes at the front, a shortfall behind them.
    #[cfg(test)]
    pub(crate) fn force_short_reads(&mut self, cap: usize) {
        self.nowait_cap = Some(cap);
    }

    /// Fail the next `n` blocking reads, as a device error does.
    #[cfg(test)]
    pub(crate) fn fail_blocking_reads(&self, n: usize) {
        self.failing_reads.store(n, Ordering::SeqCst);
    }

    /// Force a miss, as a filesystem refusing the flag does. Eviction is not a lever a test or
    /// a lab run can rely on — CLAUDE.md#measurement. Reachable in a build for `--force-pool-reads`.
    pub fn force_pool_reads(&mut self) {
        self.nowait = false;
    }

    /// Force a miss as `force_pool_reads` does, but a tile miss still takes the ring where one is
    /// allowed, so ring and pool arms both read every frame cold. `docs/disk-access/evidence/asked-frame-readers.md`.
    pub fn force_misses(&mut self) {
        self.miss_every_probe = true;
    }

    #[cfg(test)]
    pub(crate) fn account_pool_start(&self) {
        self.pool_starts.fetch_add(1, Ordering::SeqCst);
    }

    #[cfg(test)]
    pub(crate) fn pool_starts(&self) -> usize {
        self.pool_starts.load(Ordering::SeqCst)
    }

    #[cfg(test)]
    pub(crate) fn reset_pool_starts(&self) {
        self.pool_starts.store(0, Ordering::SeqCst);
    }

    #[cfg(test)]
    pub(crate) fn take_advice(&self) -> Vec<(u64, u64)> {
        std::mem::take(&mut *self.advised.lock().unwrap())
    }
}

/// `EAGAIN` counts as support — the flag working on a cold byte. Anything unexpected reads
/// as no fast path, so the serving loop takes the conservative route.
fn probe_nowait(file: &File, offset: u64) -> bool {
    match preadv2_nowait(file, &mut [0u8; 1], offset) {
        Ok(_) => true,
        Err(err) => err.raw_os_error() == Some(libc::EAGAIN),
    }
}

fn preadv2_nowait(file: &File, buf: &mut [u8], offset: u64) -> std::io::Result<usize> {
    let iov = libc::iovec {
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
    Ok(n as usize)
}

/// The same probe `FrameStore::open` runs, so `tools/check-fastpath` cannot answer
/// differently from the server. `path` may be a **directory** — support is a property of the
/// mount — in which case a probe file is created inside it and removed.
pub fn nowait_supported_at(path: &Path) -> Result<bool> {
    let meta = std::fs::metadata(path).with_context(|| format!("stat {}", path.display()))?;
    if !meta.is_dir() {
        let file = File::open(path).with_context(|| format!("open {}", path.display()))?;
        return Ok(probe_nowait(&file, 0));
    }
    let probe = path.join(format!(".wtpacs-fastpath-probe.{}", std::process::id()));
    let file = File::options()
        .read(true)
        .write(true)
        .create_new(true)
        .open(&probe)
        .with_context(|| format!("create probe file in {}", path.display()))?;
    let wrote = file.write_at(&[0u8; 4096], 0);
    let answer = wrote.map(|_| probe_nowait(&file, 0));
    drop(file);
    let _ = std::fs::remove_file(&probe);
    answer.with_context(|| format!("write probe file in {}", path.display()))
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};
    use series_bundle::write_bundle;

    fn scratch(name: &str) -> std::path::PathBuf {
        let stamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0);
        std::env::temp_dir().join(format!("{name}-{stamp}.sbnd"))
    }

    /// Two frames of different lengths — the smallest case that catches a reader computing
    /// offsets by arithmetic instead of through the index.
    #[test]
    fn round_trip_from_writer() -> Result<()> {
        let f0 = b"frame-0";
        let f1 = b"frame-1-longer";
        let path = scratch("frame-store");
        write_bundle(
            &path,
            br#"{"frameCount":2}"#,
            &[f0.as_slice(), f1.as_slice()],
        )?;

        let store = FrameStore::open(&path)?;
        assert_eq!(store.frame_count(), 2);
        for (index, want) in [(0u32, f0.as_slice()), (1, f1.as_slice())] {
            let span = store.frame_span(index);
            let mut buf = vec![0u8; span.len as usize];
            store.read_at_blocking(&mut buf, span.offset)?;
            assert_eq!(buf, want, "frame {index}");
        }
        let _ = std::fs::remove_file(path);
        Ok(())
    }

    /// A series holding a frame no client would read stops the server at startup, naming the
    /// frame. Laid out by hand, since the writer refuses it too; sparse, so nothing is written.
    #[test]
    fn a_study_with_an_oversized_frame_fails_to_open_naming_it() -> Result<()> {
        let too_big = frame_envelope::MAX_CODESTREAM_LEN as u32 + 1;
        let data_base = 16 + 12;
        let mut bytes = b"SBND".to_vec();
        for word in [1u32, 0, 1] {
            bytes.extend_from_slice(&word.to_le_bytes());
        }
        bytes.extend_from_slice(&(data_base as u64).to_le_bytes());
        bytes.extend_from_slice(&too_big.to_le_bytes());
        let path = scratch("frame-store-oversized");
        std::fs::write(&path, &bytes)?;
        File::options().write(true).open(&path)?.set_len(data_base + u64::from(too_big))?;
        let opened = FrameStore::open(&path);
        let _ = std::fs::remove_file(&path);
        let err = format!("{:#}", opened.err().expect("the oversized series opened"));
        assert!(err.contains("frame 0 "), "the refusal does not name the frame: {err}");
        Ok(())
    }

    /// `check-fastpath` is only worth running if it answers what the server will decide, so
    /// this pins the agreement rather than trusting the shared `probe_nowait`.
    #[test]
    fn the_standalone_probe_agrees_with_the_store() -> Result<()> {
        let path = scratch("frame-store-probe-agrees");
        write_bundle(&path, br#"{"frameCount":1}"#, &[b"x".as_slice()])?;
        let store = FrameStore::open(&path)?;

        assert_eq!(
            nowait_supported_at(&path)?,
            store.nowait_supported(),
            "check-fastpath would report a different answer than the server acts on"
        );
        // A directory too: that is how the tool is used, before any series is in place.
        let dir = path.parent().expect("scratch dir");
        assert_eq!(
            nowait_supported_at(dir)?,
            store.nowait_supported(),
            "probing the directory disagrees with probing a file on the same mount"
        );
        let _ = std::fs::remove_file(&path);
        Ok(())
    }

    /// Where the mount serves a warm byte under `RWF_NOWAIT`, the store's probe says yes: a
    /// probe stuck at no passes every other test while sending every read to the pool. The
    /// oracle is its own `preadv2`, not `probe_nowait`, so the two cannot be wrong together.
    #[test]
    fn the_probe_finds_nowait_where_the_mount_has_it() -> Result<()> {
        let path = scratch("frame-store-probe-yes");
        write_bundle(&path, br#"{"frameCount":1}"#, &[b"warm".as_slice()])?;
        let file = File::open(&path)?;
        let mut byte = [0u8; 1];
        let iov = libc::iovec {
            iov_base: byte.as_mut_ptr() as *mut libc::c_void,
            iov_len: 1,
        };
        // SAFETY: `iov` describes a live, exclusively borrowed one-byte buffer.
        let n = unsafe { libc::preadv2(file.as_raw_fd(), &iov, 1, 0, libc::RWF_NOWAIT) };
        let refused = (n < 0).then(std::io::Error::last_os_error);
        let store = FrameStore::open(&path)?;
        let _ = std::fs::remove_file(&path);

        if let Some(err) = refused {
            eprintln!(
                "SKIPPED: the_probe_finds_nowait_where_the_mount_has_it: \
                 a warm RWF_NOWAIT read is refused on this mount ({err})"
            );
            return Ok(());
        }
        assert!(
            store.nowait_supported(),
            "this mount served a warm byte under RWF_NOWAIT, yet the probe says unsupported"
        );
        Ok(())
    }

    /// The serving path is only correct if `read_at_blocking` can complete a short
    /// `read_at_nowait` at the offset it stopped at.
    #[test]
    fn nowait_and_blocking_compose_into_the_whole_frame() -> Result<()> {
        let body: Vec<u8> = (0..200_000u32).map(|i| (i % 251) as u8).collect();
        let path = scratch("frame-store-nowait");
        write_bundle(&path, br#"{"frameCount":1}"#, &[body.as_slice()])?;
        let store = FrameStore::open(&path)?;
        let span = store.frame_span(0);

        let mut out = vec![0u8; span.len as usize];
        let mut pos = 0usize;
        while pos < out.len() {
            let want = TEST_CHUNK.min(out.len() - pos);
            let at = span.offset + pos as u64;
            let got = store.read_at_nowait(&mut out[pos..pos + want], at)?;
            assert!(got <= want, "nowait overran the window: {got} > {want}");
            if got < want {
                store.read_at_blocking(&mut out[pos + got..pos + want], at + got as u64)?;
            }
            pos += want;
        }
        assert_eq!(out, body);
        let _ = std::fs::remove_file(path);
        Ok(())
    }
}
