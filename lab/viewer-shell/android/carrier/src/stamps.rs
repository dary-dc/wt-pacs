//! When each hop of an asked frame's way through the carrier happened, the page's clock: docs/native/evidence/carrier-ask-wait.md.
use std::sync::atomic::{AtomicU64, AtomicUsize, Ordering::Relaxed};
use std::time::{SystemTime, UNIX_EPOCH};

/// The hops' numbers, the shell's among them (`Stamps.kt`): 1 its `onMessage`, 7 `Native.next` returned, 8 its post.
pub const SENT: u8 = 2;
pub const HEARD: u8 = 3;
pub const WRITTEN: u8 = 4;
pub const FIRST_BYTE: u8 = 5;
pub const WHOLE: u8 = 6;

const KEPT: usize = 4096;
static KEPT_STAMPS: [AtomicU64; KEPT] = [const { AtomicU64::new(0) }; KEPT];
static COUNT: AtomicUsize = AtomicUsize::new(0);

/// Microseconds since the Unix epoch: the clock `performance.timeOrigin` counts from.
pub fn micros() -> u64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map_or(0, |d| d.as_micros() as u64)
}

pub fn put(hop: u8) {
    let i = COUNT.fetch_add(1, Relaxed) % KEPT;
    KEPT_STAMPS[i].store((hop as u64) << 56 | micros(), Relaxed);
}

/// The latest stamps, oldest first, as `[hop, micros]`.
pub fn latest() -> Vec<(u8, u64)> {
    let n = COUNT.load(Relaxed);
    (n.saturating_sub(KEPT)..n)
        .map(|i| KEPT_STAMPS[i % KEPT].load(Relaxed))
        .map(|s| ((s >> 56) as u8, s & ((1 << 56) - 1)))
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Stamps come back oldest first with their hop and a time that does not go back, and only the latest are kept.
    #[test]
    fn the_latest_stamps_come_back_in_order() {
        put(250);
        put(251);
        let got = latest();
        let at = |hop| got.iter().rposition(|&(h, _)| h == hop).unwrap();
        assert!(at(250) < at(251));
        assert!(got[at(250)].1 <= got[at(251)].1);
        assert!(
            got[at(251)].1 > 1_700_000_000_000_000,
            "microseconds since the epoch"
        );
        for _ in 0..=KEPT {
            put(252);
        }
        let got = latest();
        assert_eq!(got.len(), KEPT);
        assert!(!got.iter().any(|&(h, _)| h == 250), "the oldest has gone");
    }
}
