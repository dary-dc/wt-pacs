//! Streams a `.sbnd` bundle to disk one frame at a time.

use crate::format::{check_frame_len, HEADER_SIZE, INDEX_ENTRY_SIZE, MAGIC, VERSION};
use anyhow::{bail, Context, Result};
use std::fs::File;
use std::io::{BufWriter, Write};
use std::path::{Path, PathBuf};

/// Writes `NAME.partial` and, in `finish`, makes it durable and renames it over `NAME`; dropped unfinished, it
/// removes the partial. Durability as the receiver's: `docs/disk-layout/README.md` §The writer.
pub struct BundleWriter {
    out: BufWriter<File>,
    lengths: Vec<u32>,
    written: usize,
    partial: PathBuf,
    path: PathBuf,
    finished: bool,
}

impl BundleWriter {
    pub fn create(path: &Path, metadata: &[u8], frame_lengths: &[u32]) -> Result<Self> {
        let frame_count = frame_lengths.len() as u32;
        let metadata_len = metadata.len() as u32;
        let index_bytes = frame_lengths.len() * INDEX_ENTRY_SIZE;
        let data_base = HEADER_SIZE + index_bytes + metadata.len();
        for (i, &length) in frame_lengths.iter().enumerate() {
            check_frame_len(i, length)?;
        }

        if let Some(parent) = path.parent() {
            std::fs::create_dir_all(parent).context("create bundle parent dir")?;
        }
        let mut partial = path.as_os_str().to_owned();
        partial.push(".partial");
        let partial = PathBuf::from(partial);
        let file =
            File::create(&partial).with_context(|| format!("create {}", partial.display()))?;
        let mut writer = Self {
            out: BufWriter::new(file),
            lengths: frame_lengths.to_vec(),
            written: 0,
            partial,
            path: path.to_path_buf(),
            finished: false,
        };
        let out = &mut writer.out;

        out.write_all(MAGIC)?;
        out.write_all(&VERSION.to_le_bytes())?;
        out.write_all(&metadata_len.to_le_bytes())?;
        out.write_all(&frame_count.to_le_bytes())?;

        let mut offset = data_base as u64;
        for &length in frame_lengths {
            out.write_all(&offset.to_le_bytes())?;
            out.write_all(&length.to_le_bytes())?;
            offset += u64::from(length);
        }

        out.write_all(metadata)?;
        Ok(writer)
    }

    pub fn write_frame(&mut self, bytes: &[u8]) -> Result<()> {
        let expected = *self
            .lengths
            .get(self.written)
            .with_context(|| format!("frame {} is past the declared count", self.written))?;
        if bytes.len() as u32 != expected {
            bail!(
                "frame {} length changed after the index was written: declared {expected}, got {}",
                self.written,
                bytes.len()
            );
        }
        self.out.write_all(bytes)?;
        self.written += 1;
        Ok(())
    }

    pub fn finish(mut self) -> Result<()> {
        if self.written != self.lengths.len() {
            bail!(
                "bundle incomplete: {} of {} frames written",
                self.written,
                self.lengths.len()
            );
        }
        self.out.flush().context("flush bundle")?;
        self.out
            .get_ref()
            .sync_all()
            .with_context(|| format!("fsync {}", self.partial.display()))?;
        std::fs::rename(&self.partial, &self.path).with_context(|| {
            format!(
                "rename {} to {}",
                self.partial.display(),
                self.path.display()
            )
        })?;
        self.finished = true;
        let dir = match self.path.parent() {
            Some(dir) if !dir.as_os_str().is_empty() => dir,
            _ => Path::new("."),
        };
        File::open(dir)
            .and_then(|d| d.sync_all())
            .with_context(|| format!("fsync {}", dir.display()))
    }
}

impl Drop for BundleWriter {
    fn drop(&mut self) {
        if !self.finished {
            let _ = std::fs::remove_file(&self.partial);
        }
    }
}

pub fn write_bundle(path: &Path, metadata: &[u8], frames: &[&[u8]]) -> Result<()> {
    let lengths: Vec<u32> = frames.iter().map(|f| f.len() as u32).collect();
    let mut writer = BundleWriter::create(path, metadata, &lengths)?;
    for frame in frames {
        writer.write_frame(frame)?;
    }
    writer.finish()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::format::bundle;

    /// The writer lays a bundle out byte for byte as the format does: header, index of offset
    /// then length, metadata, frames.
    #[test]
    fn the_writer_lays_out_the_format_byte_for_byte() -> Result<()> {
        let meta = br#"{"frameCount":3}"#;
        let frames: [&[u8]; 3] = [b"aaa", b"bbbb", b"cc"];
        let path = std::env::temp_dir().join(format!("sbnd-writer-{}.sbnd", std::process::id()));
        write_bundle(&path, meta, &frames)?;
        let written = std::fs::read(&path)?;
        let _ = std::fs::remove_file(&path);
        assert_eq!(written, bundle(&frames, meta));
        Ok(())
    }

    /// A series with a frame no client would read is refused before anything is written.
    #[test]
    fn the_writer_refuses_an_oversized_frame_naming_it() {
        let path =
            std::env::temp_dir().join(format!("sbnd-writer-big-{}.sbnd", std::process::id()));
        let too_big = frame_envelope::MAX_CODESTREAM_LEN as u32 + 1;
        let err = BundleWriter::create(&path, b"{}", &[3, too_big])
            .err()
            .expect("accepted");
        assert!(
            format!("{err:#}").contains("frame 1 "),
            "the refusal does not name the frame: {err:#}"
        );
        assert!(!path.exists(), "the refused series was written anyway");
    }

    /// A frame of another length than its index entry, and a bundle finished short of its
    /// count, are refused: the index was written first and cannot be corrected.
    #[test]
    fn the_writer_refuses_what_its_index_did_not_declare() -> Result<()> {
        let path = std::env::temp_dir().join(format!("sbnd-refuse-{}.sbnd", std::process::id()));
        let mut writer = BundleWriter::create(&path, b"{}", &[3, 4])?;
        let longer = writer.write_frame(b"aaaa");
        writer.write_frame(b"aaa")?;
        let short = writer.finish();
        let _ = std::fs::remove_file(&path);
        assert!(
            longer.is_err(),
            "a 4-byte frame where 3 were declared was written"
        );
        assert!(short.unwrap_err().to_string().contains("1 of 2"));
        Ok(())
    }

    /// A pack that fails midway leaves nothing at its name and no partial; one that finishes
    /// leaves the bundle at its name and no partial.
    #[test]
    fn only_a_finished_pack_is_published_and_no_partial_is_left() -> Result<()> {
        let dir = std::env::temp_dir().join(format!("sbnd-partial-{}", std::process::id()));
        let path = dir.join("s.sbnd");
        let partial = dir.join("s.sbnd.partial");

        let mut writer = BundleWriter::create(&path, b"{}", &[3, 4])?;
        writer.write_frame(b"aaa")?;
        assert!(
            writer.write_frame(b"bbb").is_err(),
            "a 3-byte frame where 4 were declared was written"
        );
        drop(writer);
        let failed = (path.exists(), partial.exists());

        write_bundle(&path, b"{}", &[b"aaa", b"bbbb"])?;
        let finished = (path.exists(), partial.exists());
        let _ = std::fs::remove_dir_all(&dir);

        assert_eq!(
            failed,
            (false, false),
            "a failed pack left (bundle, partial)"
        );
        assert_eq!(
            finished,
            (true, false),
            "a finished pack left (bundle, partial)"
        );
        Ok(())
    }

    /// A finished bundle is on the device, not in dirty pages: once its clean pages are
    /// dropped, reading it back reads every byte from the device. (`DONTNEED` keeps dirty pages.)
    #[test]
    fn a_finished_bundle_is_on_the_device() -> Result<()> {
        use std::io::Read;
        use std::os::fd::AsRawFd;
        let exe = std::env::current_exe()?;
        let dir = exe
            .parent()
            .unwrap()
            .join(format!("sbnd-durable-{}", std::process::id()));
        let path = dir.join("s.sbnd");
        let frame = vec![7u8; 1 << 20];
        write_bundle(&path, b"{}", &[&frame, &frame, &frame, &frame])?;

        let mut file = File::open(&path)?;
        // SAFETY: the descriptor is open for the call's duration; the call reads no memory of ours.
        assert_eq!(
            unsafe { libc::posix_fadvise(file.as_raw_fd(), 0, 0, libc::POSIX_FADV_DONTNEED) },
            0
        );
        let before = device_reads();
        let mut bytes = Vec::new();
        file.read_to_end(&mut bytes)?;
        let read = device_reads() - before;
        let _ = std::fs::remove_dir_all(&dir);

        assert!(
            read >= bytes.len() as u64,
            "{read} of {} bytes came from the device",
            bytes.len()
        );
        Ok(())
    }

    fn device_reads() -> u64 {
        let io = std::fs::read_to_string("/proc/thread-self/io").expect("/proc/thread-self/io");
        let line = io.lines().find(|l| l.starts_with("read_bytes:")).unwrap();
        line[11..].trim().parse().unwrap()
    }
}
