//! A reader at a pace, `ahead` frames asked before it reaches them; each frame's due time follows its schedule, so a
//! late ask does not move it. `docs/native/evidence/first-version.md` §5.

use std::time::{Duration, Instant};

pub struct Reader {
    pace: Duration,
    ahead: u32,
    origin: Instant,
    from: u32,
    jumped: bool,
    next: u32,
    last: u32,
}

impl Reader {
    /// `ahead` is at least 1.
    pub fn new(origin: Instant, pace: Duration, ahead: u32, (first, last): (u32, u32)) -> Self {
        Self { pace, ahead: ahead.max(1), origin, from: first, jumped: false, next: first, last }
    }

    /// The first `ahead` frames are asked at the origin, then one each pace.
    fn ask_at(&self, frame: u32) -> Instant {
        self.origin + self.pace * frame.saturating_sub(self.from + self.ahead - 1)
    }

    pub fn due(&self, frame: u32) -> Instant {
        if self.jumped && frame == self.from {
            return self.origin;
        }
        self.ask_at(frame) + self.pace * self.ahead
    }

    pub fn done(&self) -> bool {
        self.next > self.last
    }

    /// When the next ask falls; `None` once every frame is asked.
    pub fn next_ask(&self) -> Option<Instant> {
        (!self.done()).then(|| self.ask_at(self.next))
    }

    /// Every frame whose ask has come by `now`, in order: more than one when the loop was held.
    pub fn take(&mut self, now: Instant) -> Vec<u32> {
        let mut frames = Vec::new();
        while self.next_ask().is_some_and(|at| at <= now) {
            frames.push(self.next);
            self.next += 1;
        }
        frames
    }

    /// The reader leaves its place for `to`, which is due at once; the pace starts again from there.
    pub fn jump(&mut self, now: Instant, to: u32) {
        (self.origin, self.from, self.next, self.jumped) = (now, to, to, true);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const P: Duration = Duration::from_millis(100);

    /// One ahead: frame i is asked at i paces and due one pace after its ask.
    #[test]
    fn one_ahead_asks_each_frame_a_pace_before_it_is_due() {
        let t0 = Instant::now();
        let mut r = Reader::new(t0, P, 1, (0, 3));
        assert_eq!(r.take(t0), [0]);
        assert_eq!(r.next_ask(), Some(t0 + P));
        assert_eq!(r.take(t0 + P), [1]);
        assert_eq!(r.due(0), t0 + P);
        assert_eq!(r.due(3), t0 + 4 * P);
    }

    /// Four ahead: the first four are asked at once and due four paces later; the fifth is asked a pace on.
    #[test]
    fn four_ahead_asks_four_at_once() {
        let t0 = Instant::now();
        let mut r = Reader::new(t0, P, 4, (0, 9));
        assert_eq!(r.take(t0), [0, 1, 2, 3]);
        assert_eq!(r.next_ask(), Some(t0 + P));
        assert_eq!(r.due(3), t0 + 4 * P);
        assert_eq!(r.due(4), t0 + 5 * P);
    }

    /// A loop held past three asks takes them together, and their due times stay on the schedule.
    #[test]
    fn a_held_loop_catches_up_without_moving_due_times() {
        let t0 = Instant::now();
        let mut r = Reader::new(t0, P, 1, (0, 9));
        r.take(t0);
        assert_eq!(r.take(t0 + 3 * P + P / 2), [1, 2, 3]);
        assert_eq!(r.due(2), t0 + 3 * P);
    }

    /// A jump's frame is due at the jump, the frames after it on a pace from there, and the last frame ends it.
    #[test]
    fn a_jump_is_due_at_once_and_restarts_the_pace() {
        let t0 = Instant::now();
        let mut r = Reader::new(t0, P, 1, (0, 41));
        r.take(t0 + 2 * P);
        let at = t0 + 2 * P + P / 3;
        r.jump(at, 40);
        assert_eq!(r.take(at), [40]);
        assert_eq!(r.due(40), at);
        assert_eq!(r.due(41), at + 2 * P);
        assert_eq!(r.take(at + P), [41]);
        assert!(r.done() && r.next_ask().is_none());
    }
}
