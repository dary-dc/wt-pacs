//! A session's frames from their first byte written until the page has acknowledged all of the stream, or stopped it;
//! and those acknowledged whole, with when and the round trip then: what the list's walk passes over. `docs/WIRE.md` §The list

use std::collections::{HashMap, HashSet};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

#[derive(Clone, Default)]
pub(crate) struct OpenFrames(Arc<Mutex<Frames>>);

#[derive(Default)]
struct Frames {
    open: HashSet<u32>,
    delivered: HashMap<u32, (Instant, Duration)>,
}

impl OpenFrames {
    pub(crate) fn start(&self, frame: u32) {
        self.0.lock().unwrap().open.insert(frame);
    }

    pub(crate) fn stop(&self, frame: u32) {
        self.0.lock().unwrap().open.remove(&frame);
    }

    pub(crate) fn deliver(&self, frame: u32, rtt: Duration) {
        let mut frames = self.0.lock().unwrap();
        frames.open.remove(&frame);
        frames.delivered.insert(frame, (Instant::now(), rtt));
    }

    pub(crate) fn contains(&self, frame: u32) -> bool {
        self.0.lock().unwrap().open.contains(&frame)
    }

    pub(crate) fn delivered(&self, frame: u32) -> bool {
        self.0.lock().unwrap().delivered.contains_key(&frame)
    }

    /// A list may have left the page before a frame it names landed there, up to a round trip before it arrives here.
    pub(crate) fn forget_delivered(&self) {
        self.0.lock().unwrap().delivered.retain(|_, (at, rtt)| at.elapsed() < *rtt);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A frame is open from its start until delivered or stopped; a delivery is kept for one round trip past the next
    /// list, a stop not at all. Mutant: `<` as `>` in `forget_delivered` (the old delivery kept, the fresh one dropped).
    #[test]
    fn a_delivery_is_remembered_for_one_round_trip() {
        let open = OpenFrames::default();
        open.start(1);
        open.start(2);
        assert!(open.contains(1) && open.contains(2));
        open.stop(1);
        open.deliver(2, Duration::from_secs(60));
        open.start(3);
        open.deliver(3, Duration::ZERO);
        assert!(!open.contains(1) && !open.contains(2) && !open.delivered(1));
        open.forget_delivered();
        assert!(open.delivered(2));
        assert!(!open.delivered(3));
    }
}
