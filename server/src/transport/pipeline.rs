//! Per-frame story: read → write, or refuse. Written once as a trait default; implementors
//! override steps, never the story. `docs/adr/telemetry-server-pipeline.md`.

use crate::media::frame_store::{FrameSpan, FrameStore};
use crate::media::read_path::{FillReader, ReadMode, ReadStats, TileReader, TILE_SLOTS};
use crate::transport::link::Link;
use anyhow::Result;
use bytes::Bytes;
use std::sync::Arc;
use tracing::info;

#[cfg(feature = "telemetry")]
use crate::record::tap::Tap;
#[cfg(feature = "telemetry")]
use frame_envelope::INDEX_LEN;

/// Implementors override **steps**, never [`serve`](Self::serve).
pub(crate) trait FramePipeline: Send {
    fn store(&self) -> &Arc<FrameStore>;

    /// `frame` and `after`, the list's next frame not written, are in range: the newest list refused anything else.
    async fn serve(&mut self, frame: u32, after: Option<u32>) -> Result<()> {
        let body = self.read(frame, after).await?;
        self.write(frame, body).await
    }

    /// The frame's bytes, with `after`'s read started underneath.
    async fn read(&mut self, frame: u32, after: Option<u32>) -> Result<Bytes>;

    async fn write(&mut self, frame: u32, body: Bytes) -> Result<()>;

    async fn refuse(&mut self, frame: u32, reason: String) -> Result<()>;

    /// However the session ended. `Link::finish`.
    async fn finish(&mut self);

    /// `Link::room`.
    fn room(&mut self) -> bool {
        true
    }

    /// Polled, as the QUIC library tells nothing when its send buffer drains.
    async fn room_opened(&mut self) {
        while !self.room() {
            tokio::time::sleep(std::time::Duration::from_millis(1)).await;
        }
    }
}

pub(crate) struct ProductPipeline {
    store: Arc<FrameStore>,
    exact: Option<ExactFile>,
    link: Link,
    /// Built on the first frame, so a session that serves none pays for no reader. `docs/adr/disk-access.md`.
    fill: Option<FillReader>,
    mode: ReadMode,
    #[cfg(feature = "lab-frame-cache")]
    lab_session: u64,
}

/// The exact series' own file, read through a reader of its own. `docs/client/evidence/exact-frames-as-further-indexes.md` §E from two files
struct ExactFile {
    store: Arc<FrameStore>,
    reader: Option<TileReader>,
}

impl ProductPipeline {
    pub(crate) fn new(store: Arc<FrameStore>, link: Link, mode: ReadMode) -> Self {
        Self {
            store,
            exact: None,
            link,
            fill: None,
            mode,
            #[cfg(feature = "lab-frame-cache")]
            lab_session: crate::media::lab_frame_cache::session(),
        }
    }

    pub(crate) fn with_exact(mut self, exact: Option<Arc<FrameStore>>) -> Self {
        self.exact = exact.map(|store| ExactFile { store, reader: None });
        self
    }

    /// The exact file's frame count `M`, asked as entries `N..N + M` after the view's `N`; `None` without one.
    pub(crate) fn exact_frames(&self) -> Option<u32> {
        self.exact.as_ref().map(|exact| exact.store.frame_count())
    }
}

/// The span the read path starts on: `after`, if it is an entry `from..` of `store`, through its index.
fn ahead(store: &FrameStore, from: u32, after: Option<u32>) -> Option<FrameSpan> {
    after.and_then(|f| f.checked_sub(from)).filter(|&i| i < store.frame_count()).map(|i| store.frame_span(i))
}

impl FramePipeline for ProductPipeline {
    fn store(&self) -> &Arc<FrameStore> {
        &self.store
    }

    #[cfg(feature = "lab-frame-cache")]
    async fn read(&mut self, frame: u32, after: Option<u32>) -> Result<Bytes> {
        use crate::media::lab_frame_cache as cache;
        if frame >= self.store.frame_count() {
            return self.read_store(frame, after).await;
        }
        if let Some(bytes) = cache::get(frame) {
            return Ok(bytes);
        }
        let len = self.store.frame_span(frame).len as usize;
        if !cache::claim_fill(frame, len, self.lab_session) {
            return self.read_store(frame, after).await;
        }
        let read = self.read_store(frame, after).await;
        match &read {
            Ok(bytes) => cache::admit(frame, bytes.clone()),
            Err(_) => cache::abandon_fill(frame),
        }
        read
    }

    #[cfg(not(feature = "lab-frame-cache"))]
    async fn read(&mut self, frame: u32, after: Option<u32>) -> Result<Bytes> {
        self.read_store(frame, after).await
    }

    async fn write(&mut self, frame: u32, body: Bytes) -> Result<()> {
        self.link.send_frame(frame, body).await
    }

    async fn refuse(&mut self, frame: u32, reason: String) -> Result<()> {
        self.link.refuse(frame, reason).await
    }

    async fn finish(&mut self) {
        self.link.finish().await;
    }

    fn room(&mut self) -> bool {
        self.link.room()
    }

}

impl ProductPipeline {
    async fn read_store(&mut self, frame: u32, after: Option<u32>) -> Result<Bytes> {
        let Self { store, exact, fill, mode: read_mode, .. } = self;
        let n = store.frame_count();
        if let Some(ExactFile { store, reader }) = exact.as_mut().filter(|_| frame >= n) {
            let ahead: Vec<FrameSpan> = ahead(store, n, after).into_iter().collect();
            let reader = reader.get_or_insert_with(|| TileReader::new(*read_mode, Arc::clone(store), TILE_SLOTS));
            return reader.read(store.frame_span(frame - n), &ahead).await;
        }
        let span = store.frame_span(frame);
        fill.get_or_insert_with(|| FillReader::new(Arc::clone(store))).read(span, ahead(store, 0, after)).await
    }
}

impl Drop for ProductPipeline {
    /// In `Drop` because a session ends several ways, and a miss rate only some of them
    /// report is worse than none. `docs/adr/disk-access.md` §Reporting.
    fn drop(&mut self) {
        let fill = self.fill.as_ref().map(FillReader::stats).unwrap_or_default();
        let exact = self.exact.as_ref().and_then(|e| e.reader.as_ref());
        let tile = exact.map(TileReader::stats).unwrap_or_default();
        let (hits, misses) = (fill.hits + tile.hits, fill.misses + tile.misses);
        let Some(miss_rate) = ReadStats { hits, misses, ..Default::default() }.miss_rate() else {
            return;
        };
        info!(
            hits,
            misses,
            miss_rate,
            fill_hits = fill.hits,
            fill_misses = fill.misses,
            tile_hits = tile.hits,
            tile_misses = tile.misses,
            named = tile.peak_named.max(fill.peak_named),
            in_flight = tile.peak_in_flight.max(fill.peak_in_flight),
            ring = exact.is_some_and(TileReader::ring_built),
            "session reads"
        );
    }
}

/// Stamps at method entry, delegates, emits. Generic so it cannot reach product fields.
#[cfg(feature = "telemetry")]
pub(crate) struct RecordedPipeline<P> {
    inner: P,
    tap: Tap,
}

#[cfg(feature = "telemetry")]
impl<P: FramePipeline> RecordedPipeline<P> {
    pub(crate) fn new(inner: P, tap: Tap) -> Self {
        Self { inner, tap }
    }
}

#[cfg(feature = "telemetry")]
impl<P: FramePipeline> FramePipeline for RecordedPipeline<P> {
    fn store(&self) -> &Arc<FrameStore> {
        self.inner.store()
    }

    async fn read(&mut self, frame: u32, after: Option<u32>) -> Result<Bytes> {
        self.tap.begin_frame(frame);
        let read = self.inner.read(frame, after).await;
        match &read {
            Ok(_) => self.tap.boundary_read_done(),
            Err(_) => self.tap.emit_failed(),
        }
        read
    }

    async fn write(&mut self, frame: u32, body: Bytes) -> Result<()> {
        let envelope_len = INDEX_LEN + body.len();
        let written = self.inner.write(frame, body).await;
        match &written {
            Ok(()) => self.tap.emit_sent(envelope_len),
            Err(_) => self.tap.emit_failed(),
        }
        written
    }

    async fn refuse(&mut self, frame: u32, reason: String) -> Result<()> {
        self.tap.emit_refused(frame);
        self.inner.refuse(frame, reason).await
    }

    async fn finish(&mut self) {
        self.inner.finish().await;
    }

    fn room(&mut self) -> bool {
        self.inner.room()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A series of `frames` frames, each a different length, so a span cannot match by luck.
    fn series(path: &std::path::Path, frames: u32) {
        let bodies: Vec<Vec<u8>> = (0..frames).map(|i| vec![i as u8; 4 + i as usize]).collect();
        let refs: Vec<&[u8]> = bodies.iter().map(|b| b.as_slice()).collect();
        series_bundle::write_bundle(
            path,
            format!("{{\"frameCount\":{frames}}}").as_bytes(),
            &refs,
        )
        .expect("write series");
    }

    /// Serves nothing from disk: `read` hands back an empty frame, and `write` takes
    /// `write_delay`, so a test can tell the stages apart.
    struct StubPipeline {
        store: Arc<FrameStore>,
        write_delay: std::time::Duration,
    }

    impl FramePipeline for StubPipeline {
        fn store(&self) -> &Arc<FrameStore> {
            &self.store
        }

        async fn read(&mut self, _frame: u32, _after: Option<u32>) -> Result<Bytes> {
            Ok(Bytes::new())
        }

        async fn write(&mut self, _frame: u32, _body: Bytes) -> Result<()> {
            if !self.write_delay.is_zero() {
                tokio::time::sleep(self.write_delay).await;
            }
            Ok(())
        }

        async fn refuse(&mut self, _frame: u32, _reason: String) -> Result<()> {
            Ok(())
        }

        async fn finish(&mut self) {}
    }

    fn recorder(tag: &str, frames: u32) -> (std::path::PathBuf, StubPipeline) {
        let path = std::env::temp_dir().join(format!("wtpacs-{tag}-{}.sbnd", std::process::id()));
        series(&path, frames);
        let store = Arc::new(FrameStore::open(&path).expect("open store"));
        (path, StubPipeline { store, write_delay: std::time::Duration::ZERO })
    }

    /// **The seam.** The list's next frame becomes the span the read path starts on. Nothing on the wire and no other
    /// test can see that line, so this one owns it. `docs/adr/disk-access.md`.
    #[test]
    fn the_next_frame_reaches_the_read_path_as_its_span() {
        let (path, rec) = recorder("seam", 4);
        let store = &rec.store;
        assert_eq!(ahead(store, 0, Some(3)), Some(store.frame_span(3)), "the list's next frame was lost");
        assert_eq!(ahead(store, 0, None), None);
        assert_eq!(ahead(store, 2, Some(3)), Some(store.frame_span(1)), "an exact entry is not its file's frame");
        assert_eq!(ahead(store, 0, Some(4)), None, "an entry past the store reached its index");
        let _ = std::fs::remove_file(&path);
    }

    /// A frame slow on the wire shows as `write_us`, not `read_us`: the split a slow frame's
    /// row exists to make. `docs/adr/telemetry-server-pipeline.md`.
    #[cfg(feature = "telemetry")]
    #[test]
    fn a_slow_write_lands_in_write_us_not_read_us() {
        use crate::record::tap::{Live, Record};
        let (path, mut rec) = recorder("slow-write", 2);
        rec.write_delay = std::time::Duration::from_millis(20);
        let (tx, rows) = std::sync::mpsc::sync_channel(64);
        let mut recorded = RecordedPipeline::new(rec, Tap::new(1, Some(tx), &Live::default()));
        let rt = tokio::runtime::Builder::new_current_thread().enable_all().build().expect("rt");
        rt.block_on(recorded.serve(0, None)).expect("serve");
        drop(recorded);
        let row = rows
            .try_iter()
            .flatten()
            .find_map(|r| match r {
                Record::Frame(f) => Some(f),
                Record::Session(_) => None,
            })
            .expect("a frame row");
        let (read, write) = (row.read_us.expect("read"), row.write_us.expect("write"));
        assert!(write >= 20_000, "the slow write is missing from write_us: {row:?}");
        assert!(read < 20_000, "the slow write landed in read_us: {row:?}");
        let _ = std::fs::remove_file(&path);
    }

    /// **A refusal is its own row.** A list naming a frame outside the series is refused before any frame opens; the row
    /// carries the refused frame, not the last one served, and every row opened is closed. `docs/adr/telemetry-server-pipeline.md`.
    #[cfg(feature = "telemetry")]
    #[test]
    fn a_refused_list_records_a_row_of_its_own() {
        use crate::record::tap::{Live, Record};
        use crate::transport::newest_list::{place, Arrival};
        let (path, rec) = recorder("refused-row", 4);
        let (tx, rows) = std::sync::mpsc::sync_channel(64);
        let mut recorded = RecordedPipeline::new(rec, Tap::new(1, Some(tx), &Live::default()));
        let (arriving, newest) = place(recorded.store().frame_count());
        let rt = tokio::runtime::Builder::new_current_thread().enable_time().start_paused(true).build().expect("rt");
        rt.block_on(async {
            arriving.arrive(Arrival::List { order: vec![[1, 1]], resend: vec![] });
            let later = async move {
                for order in [[2, 9], [99, 99]] {
                    tokio::time::sleep(std::time::Duration::from_millis(10)).await;
                    arriving.arrive(Arrival::List { order: vec![order], resend: vec![] });
                }
                tokio::time::sleep(std::time::Duration::from_millis(10)).await;
            };
            let (served, ()) = tokio::join!(crate::transport::server::drive(&mut recorded, &newest), later);
            served.expect("drive");
        });
        drop(recorded);

        let records: Vec<Record> = rows.try_iter().flatten().collect();
        let frames: Vec<(u32, u8)> = records
            .iter()
            .filter_map(|r| match r {
                Record::Frame(f) => Some((f.frame_index, f.write_outcome)),
                Record::Session(_) => None,
            })
            .collect();
        assert_eq!(frames, vec![(1, 0), (9, 2), (99, 2)], "a refusal's row is not its own");
        let Some(Record::Session(session)) = records.last() else { panic!("no session row") };
        assert_eq!(
            (session.rows_opened, session.rows_closed),
            (3, 3),
            "rows opened and rows closed disagree"
        );
        let _ = std::fs::remove_file(&path);
    }

    /// **One index per series, never per session** — nothing in the type system prevents a
    /// session opening its own store, so this pins the shape it actually gets.
    /// `docs/adr/disk-access.md` §Invariants.
    #[test]
    fn sessions_share_one_store_rather_than_opening_their_own() {
        let path = std::env::temp_dir().join(format!("wtpacs-share-{}.sbnd", std::process::id()));
        series(&path, 1);
        let store = Arc::new(FrameStore::open(&path).expect("open store"));

        let sessions = 8;
        let pipelines: Vec<ProductPipeline> = (0..sessions)
            .map(|_| ProductPipeline::new(Arc::clone(&store), Link::Detached, ReadMode::Auto))
            .collect();

        for (n, pipeline) in pipelines.iter().enumerate() {
            assert!(
                Arc::ptr_eq(pipeline.store(), &store),
                "session {n} is reading through a store of its own"
            );
        }
        assert_eq!(
            Arc::strong_count(&store),
            sessions + 1,
            "one clone per session and the original, and nothing else"
        );
        let _ = std::fs::remove_file(&path);
    }
}
