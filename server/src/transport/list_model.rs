//! The list's model test: random gestures from a pretend page against the server's own loop, over a pretend link
//! with a clock, every promise of `docs/WIRE.md` §The list checked at each write.

use crate::media::frame_store::FrameStore;
use crate::transport::link::{pieces, Media};
use crate::transport::pipeline::FramePipeline;
use crate::transport::planner::{Command, Next, Planner};
use crate::transport::server::drive;
use crate::transport::tuning::{TransportTuning, PIECE, SHALLOW_SEND_BUFFER};
use anyhow::Result;
use bytes::Bytes;
use std::collections::{BTreeMap, HashSet};
use std::sync::{Arc, Mutex};
use tokio::time::{Duration, Instant};

const FRAMES: u32 = 60;
const WINDOW: u32 = 7;
const L: f64 = SHALLOW_SEND_BUFFER as f64;

/// xorshift64*: the same run for the same seed.
struct Rng(u64);

impl Rng {
    fn below(&mut self, n: u64) -> u64 {
        self.0 ^= self.0 >> 12;
        self.0 ^= self.0 << 25;
        self.0 ^= self.0 >> 27;
        self.0.wrapping_mul(0x2545_F491_4F6C_DD1D) % n
    }
}

/// One chunk quinn holds as written: freed from the send window once acknowledged whole.
struct Queued {
    rank: i32,
    frame: u32,
    left: f64,
    size: f64,
    last_of_frame: bool,
}

/// The pretend link and the page's view of it; times in ms from the start.
struct World {
    start: Instant,
    /// Bytes a ms, and the round trip.
    rate: f64,
    rtt: f64,
    sent_until: f64,
    queue: Vec<Queued>,
    /// quinn's send window, and what it counts: bytes written and not yet acknowledged.
    window: f64,
    under_way: f64,
    acks: Vec<(f64, f64)>,
    empty_since: f64,
    landed: Vec<(f64, u32)>,
    newest: Option<Vec<u32>>,
    /// The list the newest replaced, still the loop's in the instant the newest is on its way.
    replaced: Option<Vec<u32>>,
    /// Since when the newest list may have had a frame to write: its arrival.
    writable_since: f64,
    written: HashSet<u32>,
    /// Asked by name and not yet written: each is written once, whatever the list says.
    asked: HashSet<u32>,
    last_rank: i32,
    writes: u32,
    broken: Vec<String>,
}

impl World {
    fn now(&self) -> f64 {
        self.start.elapsed().as_secs_f64() * 1e3
    }

    fn queued(&self) -> f64 {
        self.queue.iter().map(|q| q.left).sum()
    }

    /// Sends what the link could since the last look, the highest rank first and a rank's chunks in order, as QUIC does;
    /// frees each chunk from the window a round trip after its last byte is sent.
    fn advance(&mut self) {
        let now = self.now();
        while self.sent_until < now {
            let Some(at) = (0..self.queue.len()).max_by_key(|&i| (self.queue[i].rank, std::cmp::Reverse(i))) else {
                self.sent_until = now;
                break;
            };
            let take = self.queue[at].left.min((now - self.sent_until) * self.rate);
            self.queue[at].left -= take;
            self.sent_until += take / self.rate;
            if self.queue[at].left <= 0.0 {
                let sent = self.queue.remove(at);
                self.acks.push((self.sent_until + self.rtt, sent.size));
                if sent.last_of_frame {
                    self.landed.push((self.sent_until + self.rtt / 2.0, sent.frame));
                }
                if self.queue.is_empty() {
                    self.empty_since = self.sent_until;
                }
            }
        }
        let freed: f64 = self.acks.iter().filter(|&&(t, _)| t <= now).map(|&(_, b)| b).sum();
        self.acks.retain(|&(t, _)| t > now);
        self.under_way -= freed;
    }

    /// Takes what of a chunk the window has room for, as quinn's `write_limit` does, and checks the window after the write
    /// and the link while the rest waits.
    fn write_chunk(&mut self, frame: u32, rank: i32, left: &mut f64, last_of_frame: bool) {
        self.advance();
        let take = left.min(self.window - self.under_way);
        if take > 0.0 {
            *left -= take;
            self.under_way += take;
            self.queue.push(Queued { rank, frame, left: take, size: take, last_of_frame: last_of_frame && *left == 0.0 });
            if self.under_way > self.window {
                self.broken.push(format!("{:.0} ms: {frame} put {:.0} bytes under way, over the window", self.now(), self.under_way));
            }
        } else if self.queue.is_empty() && self.now() - self.empty_since > 2.0 {
            let idle = self.now() - self.empty_since;
            self.broken.push(format!("{:.0} ms: the link sat idle {idle:.1} ms with {frame} waiting on the window", self.now()));
        }
    }

    /// Promises 1 to 4 and first written, first sent, checked as the loop hands over `frame`; a frame asked by name is
    /// checked only to be written once for its ask.
    fn check_write(&mut self, frame: u32, rank: i32, ask: bool, shallow: bool) {
        self.advance();
        let now = self.now();
        if ask {
            if !self.asked.remove(&frame) {
                self.broken.push(format!("{now:.0} ms: {frame} written as an ask nobody made"));
            }
            self.written.insert(frame);
            self.writes += 1;
            return;
        }
        if let Some(list) = &self.newest {
            let first_of = |list: &[u32]| list.iter().copied().find(|f| !self.written.contains(f));
            let first = first_of(list);
            let in_flight = now == self.writable_since && self.replaced.as_deref().map(first_of) == Some(Some(frame));
            if first != Some(frame) && !in_flight {
                self.broken.push(format!("{now:.0} ms: wrote {frame}, the newest list's first unwritten is {first:?}"));
            }
            let idle = now - self.empty_since.max(self.writable_since);
            if self.queue.is_empty() && idle > 2.0 {
                self.broken.push(format!("{now:.0} ms: the link sat idle {idle:.1} ms with {frame} to write"));
            }
        }
        if rank >= self.last_rank {
            self.broken.push(format!("{now:.0} ms: {frame} ranks {rank}, not under the last written's {}", self.last_rank));
        }
        if !self.written.insert(frame) {
            self.broken.push(format!("{now:.0} ms: {frame} written twice by lists"));
        }
        if shallow && self.queued() >= L {
            self.broken.push(format!("{now:.0} ms: {frame} written over {:.0} bytes not yet sent", self.queued()));
        }
        self.last_rank = rank;
        self.writes += 1;
    }
}

struct PretendLink {
    store: Arc<FrameStore>,
    world: Arc<Mutex<World>>,
    media: Media,
    shallow: bool,
    /// The visit's smallest frame; each is up to a fifth larger.
    frame_size: usize,
}

/// The frame sizes the list's model rows ran, 50 kB to 4.8 MB.
const FRAME_SIZES: [usize; 4] = [50_000, 250_000, 2_100_000, 4_800_000];

impl FramePipeline for PretendLink {
    fn store(&self) -> &Arc<FrameStore> {
        &self.store
    }

    async fn read(&mut self, frame: u32, _next: &Next) -> Result<Bytes> {
        Ok(Bytes::from(vec![0; self.frame_size + (frame as usize * 7_919) % (self.frame_size / 5)]))
    }

    async fn write(&mut self, frame: u32, body: Bytes, ask: bool) -> Result<()> {
        let rank = self.media.rank(frame, ask);
        self.world.lock().unwrap().check_write(frame, rank, ask, self.shallow);
        let chunks = pieces(Bytes::new(), &body, self.shallow);
        let count = chunks.len();
        for (i, chunk) in chunks.into_iter().enumerate().skip(1) {
            let mut left = chunk.len() as f64;
            while left > 0.0 {
                self.world.lock().unwrap().write_chunk(frame, rank, &mut left, i + 1 == count);
                if left > 0.0 {
                    tokio::time::sleep(Duration::from_millis(1)).await;
                }
            }
        }
        Ok(())
    }

    async fn refuse(&mut self, frame: u32, reason: String) -> Result<()> {
        panic!("{frame} refused: {reason}");
    }

    async fn finish(&mut self) {}

    fn room(&mut self) -> bool {
        let mut world = self.world.lock().unwrap();
        world.advance();
        !self.shallow || world.queued() < L
    }
}

/// The window around `at` in the page's order: its own frame, then nearer first, ahead weighing a third of behind.
fn window(at: u32) -> Vec<u32> {
    let mut frames: Vec<u32> = (0..FRAMES).collect();
    frames.sort_by_key(|&f| if f >= at { (f - at) * 2 } else { (at - f) * 6 - 1 });
    frames.truncate(WINDOW as usize);
    frames
}

fn ranges(frames: &[u32]) -> Vec<[u32; 2]> {
    let mut out: Vec<[u32; 2]> = Vec::new();
    for &f in frames {
        match out.last_mut() {
            Some(r) if r[1].abs_diff(f) == 1 && (r[0] == r[1] || (r[1] > r[0]) == (f > r[1])) => r[1] = f,
            _ => out.push([f, f]),
        }
    }
    out
}

/// One visit with no store: an opening fill, then `gestures` moves, each sending the whole list and asking by name, once,
/// each frame let go and wanted back.
async fn visit(seed: u64, gestures: u32, frame_size: usize) -> World {
    let mut rng = Rng(seed * 2 + 1);
    let dir = std::env::temp_dir().join(format!("wtpacs-list-model-{}-{seed}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let path = dir.join("s.sbnd");
    let bodies = vec![vec![0u8; 4]; FRAMES as usize];
    let refs: Vec<&[u8]> = bodies.iter().map(Vec::as_slice).collect();
    series_bundle::write_bundle(&path, format!("{{\"frameCount\":{FRAMES}}}").as_bytes(), &refs).unwrap();
    let store = Arc::new(FrameStore::open(&path).unwrap());
    std::fs::remove_dir_all(&dir).ok();
    let send_window = TransportTuning { shallow_send_buffer: true, ..TransportTuning::default() }.send_window().unwrap() as f64;
    let rtt = 10.0 + rng.below(300) as f64;
    let world = Arc::new(Mutex::new(World {
        start: Instant::now(),
        rate: (1_000.0 + rng.below(11_500) as f64).min((send_window - PIECE as f64) / rtt),
        rtt,
        sent_until: 0.0,
        queue: Vec::new(),
        window: send_window,
        under_way: 0.0,
        acks: Vec::new(),
        empty_since: 0.0,
        landed: Vec::new(),
        newest: None,
        replaced: None,
        writable_since: 0.0,
        written: HashSet::new(),
        asked: HashSet::new(),
        last_rank: i32::MAX,
        writes: 0,
        broken: Vec::new(),
    }));
    let link = PretendLink { store, world: Arc::clone(&world), media: Media::default(), shallow: true, frame_size };
    let (tx, mut rx) = crate::transport::asks::channel();
    let server = tokio::spawn(async move {
        let mut link = link;
        drive(&mut link, &mut rx, Planner::new(FRAMES)).await
    });
    tx.send(Command::Fill { from: 0, to: FRAMES - 1 }).await.unwrap();
    let (mut at, mut held, mut received, mut asking) = (0u32, HashSet::new(), HashSet::new(), HashSet::new());
    for _ in 0..gestures {
        tokio::time::sleep(Duration::from_millis(rng.below(150))).await;
        at = match rng.below(20) {
            0..=11 => (at + 1).min(FRAMES - 1),
            12..=14 => at.saturating_sub(1),
            15..=16 => rng.below(u64::from(FRAMES)) as u32,
            _ => (at + 5).min(FRAMES - 1),
        };
        let mut list = Vec::new();
        let mut ask = Vec::new();
        {
            let mut w = world.lock().unwrap();
            w.advance();
            let now = w.now();
            let (landed, coming): (Vec<_>, Vec<_>) = w.landed.drain(..).partition(|&(t, _)| t <= now);
            w.landed = coming;
            for (_, f) in landed {
                held.insert(f);
                received.insert(f);
                asking.remove(&f);
            }
            let wanted = window(at);
            held.retain(|f| wanted.contains(f));
            for f in wanted.into_iter().filter(|f| !held.contains(f)) {
                if !received.contains(&f) {
                    list.push(f);
                } else if asking.insert(f) {
                    ask.push(f);
                    w.asked.insert(f);
                }
            }
        }
        for f in ask {
            tx.send(Command::Frame(f)).await.unwrap();
        }
        {
            let mut w = world.lock().unwrap();
            w.replaced = w.newest.replace(list.clone());
            w.writable_since = w.now();
        }
        tx.send(Command::List { order: ranges(&list) }).await.unwrap();
    }
    tokio::time::sleep(Duration::from_secs(5)).await;
    tx.send(Command::EndSession).await.unwrap();
    server.await.unwrap().unwrap();
    Arc::try_unwrap(world).ok().unwrap().into_inner().unwrap()
}

fn report(world: &World, seed: u64) -> String {
    let first: BTreeMap<_, _> = world.broken.iter().take(3).enumerate().collect();
    format!("seed {seed}, {} writes, {} broken: {first:?}", world.writes, world.broken.len())
}

/// Under the shallow buffer, with frames of 50 kB to 4.8 MB, every list write is the newest list's first unwritten frame,
/// ranked under every earlier list write, onto a link idle no longer than the loop's poll, never twice, never over L;
/// after every chunk written, what is under way is within quinn's send window, counted as quinn counts it, and the link
/// never sits idle while a frame waits on the window, on every link the window fills (rate × round trip + `PIECE` within
/// it); every frame asked by name is written once for its ask, and nothing else is.
#[tokio::test(start_paused = true)]
async fn every_write_keeps_the_four_promises_and_each_ask_by_name_comes_once() {
    for seed in 0..16 {
        let size = FRAME_SIZES[seed as usize % FRAME_SIZES.len()];
        let world = visit(seed, 200, size).await;
        let enough = if size < 1_000_000 { 50 } else { 5 };
        assert!(
            world.broken.is_empty() && world.writes > enough && world.asked.is_empty(),
            "{size} B frames, {}, asked unwritten {:?}",
            report(&world, seed),
            world.asked
        );
    }
}

/// A list's ranges run either way and keep their frames' order.
#[test]
fn ranges_keep_the_order_and_run_either_way() {
    assert_eq!(ranges(&[24, 25, 26, 23, 22, 30]), vec![[24, 26], [23, 22], [30, 30]]);
}
