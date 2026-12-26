//! Per-frame story: read → write, or refuse. Written once as a trait default; implementors
//! override steps, never the story. `docs/adr/telemetry-server-pipeline.md`.

use crate::media::frame_store::{FrameSpan, FrameStore};
use crate::media::read_path::{FillReader, ReadMode, ReadStats, TileReader, TILE_SLOTS};
use crate::transport::link::Link;
use crate::transport::planner::Next;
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

    /// `frame` and `next` come from the planner, which has already refused anything out of range.
    async fn serve(&mut self, frame: u32, next: &Next) -> Result<()> {
        let body = self.read(frame, next).await?;
        self.write(frame, body, matches!(next, Next::Tiles(_))).await
    }

    /// The frame's bytes, by the reader `next` names, with `next`'s reads started underneath.
    async fn read(&mut self, frame: u32, next: &Next) -> Result<Bytes>;

    /// `ask` is a frame asked by name, not one a fill recites.
    async fn write(&mut self, frame: u32, body: Bytes, ask: bool) -> Result<()>;

    async fn refuse(&mut self, frame: u32, reason: String) -> Result<()>;

    /// However the session ended. `Link::finish`.
    async fn finish(&mut self);

    /// Lab only: how long before the next frame may be begun; `None` now. `Link::begin_after`.
    #[cfg(feature = "lab-levers")]
    fn begin_after(&self) -> Option<std::time::Duration> {
        None
    }
}

pub(crate) struct ProductPipeline {
    store: Arc<FrameStore>,
    exact: Option<ExactFile>,
    link: Link,
    /// Built on the first frame of its kind, so a session pays for neither reader it
    /// does not use. `docs/adr/disk-access.md`.
    fill: Option<FillReader>,
    tile: Option<TileReader>,
    mode: ReadMode,
    #[cfg(feature = "lab-levers")]
    advise_past_slots: bool,
    fills: u64,
    #[cfg(feature = "lab-frame-cache")]
    lab_session: u64,
    #[cfg(feature = "lab-levers")]
    written: Written,
}

/// Lab only: what the session handed to the transport, and of it what it had handed before. docs/transport/evidence/want-on-the-wire.md
#[cfg(feature = "lab-levers")]
#[derive(Default)]
struct Written {
    seen: std::collections::HashSet<u32>,
    frames: u64,
    bytes: u64,
    frames_twice: u64,
    bytes_twice: u64,
    /// The frames the reader was named to start ahead, at most `TILE_SLOTS − 1` a read: an upper bound on what it read.
    ahead: std::collections::HashMap<u32, u32>,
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
            tile: None,
            mode,
            #[cfg(feature = "lab-levers")]
            advise_past_slots: false,
            fills: 0,
            #[cfg(feature = "lab-frame-cache")]
            lab_session: crate::media::lab_frame_cache::session(),
            #[cfg(feature = "lab-levers")]
            written: Written::default(),
        }
    }

    /// Lab only: `Link::open_frames`.
    #[cfg(feature = "lab-levers")]
    pub(crate) fn open_frames(&self) -> Option<crate::transport::lab_levers::OpenFrames> {
        self.link.open_frames()
    }

    #[cfg(feature = "lab-levers")]
    pub(crate) fn want_ranks(&self) -> Option<crate::transport::lab_levers::WantRanks> {
        self.link.want_ranks()
    }

    /// Lab arm T1, `--advise-tile-names`. docs/adr/disk-access.md §9
    #[cfg(feature = "lab-levers")]
    pub(crate) fn advising_past_slots(mut self, on: bool) -> Self {
        self.advise_past_slots = on;
        self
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

/// The spans the read path starts on: the planner's names that are entries `from..` of `store`, through its index.
fn ahead(store: &FrameStore, from: u32, next: &Next) -> Vec<FrameSpan> {
    let span = |f: &u32| f.checked_sub(from).filter(|&i| i < store.frame_count()).map(|i| store.frame_span(i));
    match next {
        Next::Fill { after, .. } => after.iter().filter_map(span).collect(),
        Next::Tiles(names) => names.iter().filter_map(span).collect(),
    }
}

impl FramePipeline for ProductPipeline {
    fn store(&self) -> &Arc<FrameStore> {
        &self.store
    }

    #[cfg(feature = "lab-frame-cache")]
    async fn read(&mut self, frame: u32, next: &Next) -> Result<Bytes> {
        use crate::media::lab_frame_cache as cache;
        if frame >= self.store.frame_count() {
            return self.read_store(frame, next).await;
        }
        if let Some(bytes) = cache::get(frame) {
            return Ok(bytes);
        }
        let len = self.store.frame_span(frame).len as usize;
        if !cache::claim_fill(frame, len, self.lab_session) {
            return self.read_store(frame, next).await;
        }
        let read = self.read_store(frame, next).await;
        match &read {
            Ok(bytes) => cache::admit(frame, bytes.clone()),
            Err(_) => cache::abandon_fill(frame),
        }
        read
    }

    #[cfg(not(feature = "lab-frame-cache"))]
    async fn read(&mut self, frame: u32, next: &Next) -> Result<Bytes> {
        self.read_store(frame, next).await
    }

    async fn write(&mut self, frame: u32, body: Bytes, ask: bool) -> Result<()> {
        #[cfg(feature = "lab-levers")]
        {
            let w = &mut self.written;
            let bytes = body.len() as u64;
            (w.frames, w.bytes) = (w.frames + 1, w.bytes + bytes);
            if !w.seen.insert(frame) {
                (w.frames_twice, w.bytes_twice) = (w.frames_twice + 1, w.bytes_twice + bytes);
            }
        }
        self.link.send_frame(frame, body, ask).await
    }

    async fn refuse(&mut self, frame: u32, reason: String) -> Result<()> {
        self.link.refuse(frame, reason).await
    }

    async fn finish(&mut self) {
        self.link.finish().await;
    }

    #[cfg(feature = "lab-levers")]
    fn begin_after(&self) -> Option<std::time::Duration> {
        self.link.begin_after()
    }
}

impl ProductPipeline {
    async fn read_store(&mut self, frame: u32, next: &Next) -> Result<Bytes> {
        #[cfg(feature = "lab-levers")]
        let advise_past_slots = self.advise_past_slots;
        #[cfg(feature = "lab-levers")]
        self.note_ahead(next);
        let Self { store, exact, fill, tile, mode: read_mode, fills, .. } = self;
        let n = store.frame_count();
        if let Some(ExactFile { store, reader }) = exact.as_mut().filter(|_| frame >= n) {
            let ahead = ahead(store, n, next);
            let reader = reader.get_or_insert_with(|| TileReader::new(*read_mode, Arc::clone(store), TILE_SLOTS));
            return reader.read(store.frame_span(frame - n), &ahead).await;
        }
        let span = store.frame_span(frame);
        let ahead = ahead(store, 0, next);
        match next {
            Next::Fill { first, .. } => {
                *fills += u64::from(*first);
                fill.get_or_insert_with(|| FillReader::new(Arc::clone(store)))
                    .read(span, ahead.first().copied())
                    .await
            }
            Next::Tiles(_) => {
                tile.get_or_insert_with(|| {
                    let reader = TileReader::new(*read_mode, Arc::clone(store), TILE_SLOTS);
                    #[cfg(feature = "lab-levers")]
                    let reader = if advise_past_slots { reader.advising_past_slots() } else { reader };
                    reader
                })
                .read(span, &ahead)
                .await
            }
        }
    }
}

#[cfg(feature = "lab-levers")]
impl ProductPipeline {
    fn note_ahead(&mut self, next: &Next) {
        let names: &[u32] = match next {
            Next::Fill { after, .. } => after.as_slice(),
            Next::Tiles(names) => &names[..names.len().min(TILE_SLOTS - 1)],
        };
        let n = self.store.frame_count();
        for &f in names.iter().filter(|&&f| f < n) {
            self.written.ahead.insert(f, self.store.frame_span(f).len);
        }
    }
}

impl Drop for ProductPipeline {
    /// In `Drop` because a session ends several ways, and a miss rate only some of them
    /// report is worse than none. `docs/adr/disk-access.md` §Reporting.
    fn drop(&mut self) {
        #[cfg(feature = "lab-levers")]
        {
            let w = &self.written;
            let ahead_unwritten: u64 = w.ahead.iter().filter(|(f, _)| !w.seen.contains(f)).map(|(_, &len)| u64::from(len)).sum();
            info!(frames = w.frames, bytes = w.bytes, frames_twice = w.frames_twice, bytes_twice = w.bytes_twice, ahead_unwritten, "session written");
        }
        let fill = self.fill.as_ref().map(FillReader::stats).unwrap_or_default();
        let tile = self
            .tile
            .as_ref()
            .map(TileReader::stats)
            .unwrap_or_default();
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
            ring = self.tile.as_ref().is_some_and(TileReader::ring_built),
            fills = self.fills,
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

    async fn read(&mut self, frame: u32, next: &Next) -> Result<Bytes> {
        self.tap.begin_frame(frame);
        let read = self.inner.read(frame, next).await;
        match &read {
            Ok(_) => self.tap.boundary_read_done(),
            Err(_) => self.tap.emit_failed(),
        }
        read
    }

    async fn write(&mut self, frame: u32, body: Bytes, ask: bool) -> Result<()> {
        let envelope_len = INDEX_LEN + body.len();
        let written = self.inner.write(frame, body, ask).await;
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

    #[cfg(feature = "lab-levers")]
    fn begin_after(&self) -> Option<std::time::Duration> {
        self.inner.begin_after()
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

        async fn read(&mut self, _frame: u32, _next: &Next) -> Result<Bytes> {
            Ok(Bytes::new())
        }

        async fn write(&mut self, _frame: u32, _body: Bytes, _ask: bool) -> Result<()> {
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

    /// **The seam.** The planner's frame indexes become the spans the read path starts on, a
    /// fill's one frame ahead included. Nothing on the wire and no other test can see that
    /// line, so this one owns it. `docs/adr/disk-access.md`.
    #[test]
    fn every_named_frame_reaches_the_read_path_as_its_span() {
        let (path, rec) = recorder("seam", 4);
        let store = &rec.store;
        let want: Vec<FrameSpan> = [1u32, 2, 3].iter().map(|&f| store.frame_span(f)).collect();
        assert_eq!(ahead(store, 0, &Next::Tiles(vec![1, 2, 3])), want, "the planner's names did not reach the read path");
        let fill = Next::Fill { after: Some(3), first: true };
        assert_eq!(ahead(store, 0, &fill), vec![store.frame_span(3)], "a fill's next frame was lost");
        assert_eq!(ahead(store, 0, &Next::Fill { after: None, first: false }), vec![]);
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
        rt.block_on(recorded.serve(0, &Next::Tiles(vec![]))).expect("serve");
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

    /// **A refusal is its own row.** The planner refuses a `stream_frames` range and a frame
    /// outside the series before any frame opens; each row carries the refused frame, not the
    /// last one served, and every row opened is closed. `docs/adr/telemetry-server-pipeline.md`.
    #[cfg(feature = "telemetry")]
    #[test]
    fn a_refused_range_records_a_row_of_its_own() {
        use crate::record::tap::{Live, Record};
        use crate::transport::planner::{Command, ASKS_AHEAD};
        let (path, rec) = recorder("refused-row", 4);
        let (tx, rows) = std::sync::mpsc::sync_channel(64);
        let mut recorded = RecordedPipeline::new(rec, Tap::new(1, Some(tx), &Live::default()));
        let (asks_tx, mut asks) = tokio::sync::mpsc::channel(ASKS_AHEAD);
        asks_tx.try_send(Command::Frame(1)).expect("queue ask");
        asks_tx.try_send(Command::Fill { from: 6, to: 9 }).expect("queue fill");
        asks_tx.try_send(Command::Frame(99)).expect("queue ask");
        drop(asks_tx);
        let plan = crate::transport::planner::Planner::new(recorded.store().frame_count());
        let rt = tokio::runtime::Builder::new_current_thread().build().expect("rt");
        rt.block_on(crate::transport::server::drive(&mut recorded, &mut asks, plan)).expect("drive");
        drop(recorded);

        let records: Vec<Record> = rows.try_iter().flatten().collect();
        let frames: Vec<(u32, u8)> = records
            .iter()
            .filter_map(|r| match r {
                Record::Frame(f) => Some((f.frame_index, f.write_outcome)),
                Record::Session(_) => None,
            })
            .collect();
        assert_eq!(frames, vec![(1, 0), (6, 2), (99, 2)], "a refusal's row is not its own");
        let Some(Record::Session(session)) = records.last() else { panic!("no session row") };
        assert_eq!(
            (session.rows_opened, session.rows_closed),
            (3, 3),
            "rows opened and rows closed disagree"
        );
        let _ = std::fs::remove_file(&path);
    }

    /// `--advise-tile-names` reaches the tile reader: past its slots the planner's names are
    /// advised with the flag and not without it. Row 259.
    #[cfg(feature = "lab-levers")]
    #[test]
    fn the_tile_advice_flag_reaches_the_tile_reader() {
        let path = std::env::temp_dir().join(format!("wtpacs-advise-names-{}.sbnd", std::process::id()));
        series(&path, 8);
        let store = Arc::new(FrameStore::open(&path).expect("open store"));
        let rt = tokio::runtime::Builder::new_current_thread().enable_all().build().expect("rt");
        let past: Vec<(u64, u64)> = (TILE_SLOTS as u32..8)
            .map(|f| store.frame_span(f))
            .map(|s| (s.offset, u64::from(s.len)))
            .collect();
        for (flag, want) in [(false, vec![]), (true, past)] {
            let mut pipeline = ProductPipeline::new(Arc::clone(&store), Link::Detached, ReadMode::Auto).advising_past_slots(flag);
            rt.block_on(pipeline.read(0, &Next::Tiles((1..8).collect()))).expect("read");
            assert_eq!(store.take_advice(), want, "advise_tile_names={flag}");
        }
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
