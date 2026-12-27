//! What to serve next, decided without I/O. `docs/adr/disk-access.md`.

use crate::transport::open_frames::OpenFrames;
use anyhow::Result;
use std::collections::VecDeque;

/// Asks the server holds, the frame being served among them. A tile reader takes what fits (`slots − 1`).
pub const ASKS_AHEAD: usize = 8;

/// What the loop consumes. `EndSession`, the peer's goodbye, and `Failed` end it; every other ask but `EndStream` carries frames.
#[derive(Debug)]
pub enum Command {
    Frame(u32),
    Fill { from: u32, to: u32 },
    EndStream,
    EndSession,
    Failed(anyhow::Error),
    /// The page's list: inclusive ranges walked in order, replacing the last. `docs/WIRE.md` §The list
    Want(Vec<[u32; 2]>),
}

/// The next thing to do. Decided without I/O, so it is tested with a `Vec`.
#[derive(Debug, PartialEq, Eq)]
pub enum Step {
    /// `frame` and every name in `next` are in range.
    Serve { frame: u32, next: Next },
    /// The only source of refusal text.
    Refuse { frame: u32, reason: String },
    Wait,
    End,
}

/// What follows the served frame, which also picks its reader. `docs/adr/disk-access.md`.
#[derive(Clone, Debug, PartialEq, Eq)]
pub enum Next {
    /// A fill reads one frame ahead; `first` is its first frame, for `fills=`.
    Fill { after: Option<u32>, first: bool },
    /// The frames asked for behind this one, in ask order; the reader takes what fits.
    Tiles(Vec<u32>),
    /// A list's frame: the session's `want`th list (from 1), at `place` in its order, `names` the walk after it.
    Walk { names: Vec<u32>, want: u32, place: u32 },
}

struct Fill {
    frame: u32,
    to: u32,
    first: bool,
}

impl Fill {
    fn new(frame: u32, to: u32) -> Self {
        Self { frame, to, first: true }
    }

    fn unserved_from(&self, from: u32) -> Option<u32> {
        (from <= self.to).then_some(from)
    }
}

pub struct Planner {
    in_hand: VecDeque<Command>,
    fill: Option<Fill>,
    frames: u32,
    exact_from: Option<u32>,
    /// The list's ranges not yet walked; the front one's first end is the next frame.
    walk: VecDeque<[u32; 2]>,
    wants: u32,
    place: u32,
    open: OpenFrames,
    #[cfg(feature = "lab-levers")]
    bounded: bool,
}

impl Planner {
    pub fn new(frames: u32) -> Self {
        Self {
            in_hand: VecDeque::new(),
            fill: None,
            frames,
            exact_from: None,
            walk: VecDeque::new(),
            wants: 0,
            place: 0,
            open: OpenFrames::default(),
            #[cfg(feature = "lab-levers")]
            bounded: false,
        }
    }

    /// The walk passes over the frames `open` holds, as the link keeps them.
    pub fn skipping(self, open: OpenFrames) -> Self {
        Self { open, ..self }
    }

    /// Whether the page has sent a list: from then on a frame is begun only under the bound. `docs/WIRE.md` §The list
    pub fn listed(&self) -> bool {
        #[cfg(feature = "lab-levers")]
        if self.bounded {
            return true;
        }
        self.wants > 0
    }

    /// Lab only: under the bound from the start, a page's asks included. server/README.md §Lab only
    #[cfg(feature = "lab-levers")]
    pub fn bounded(self) -> Self {
        Self { bounded: true, ..self }
    }

    /// Entries `n..` are the exact file's: an ask for one keeps the fill, and a fill covers entries under `n` only.
    /// docs/client/evidence/exact-frames-as-further-indexes.md
    pub fn exact_from(self, n: Option<u32>) -> Self {
        Self { exact_from: n, ..self }
    }

    fn keeps_the_fill(&self, ask: &Command) -> bool {
        let Command::Frame(f) = ask else { return false };
        self.exact_from.is_some_and(|n| *f >= n)
    }

    pub fn push(&mut self, ask: Command) {
        self.in_hand.push_back(ask);
    }

    #[cfg(test)]
    fn in_hand_len(&self) -> usize {
        self.in_hand.len()
    }

    /// `poll` yields asks that arrived since the last step; a fill checks it between frames.
    pub fn next(&mut self, mut poll: impl FnMut() -> Option<Command>) -> Result<Step> {
        while self.in_hand.len() < ASKS_AHEAD {
            let Some(ask) = poll() else { break };
            self.in_hand.push_back(ask);
        }
        loop {
            if self.in_hand.is_empty() {
                if let Some(step) = self.fill_step() {
                    return Ok(step);
                }
                if let Some(step) = self.walk_step() {
                    return Ok(step);
                }
            }
            let Some(ask) = self.in_hand.pop_front() else { return Ok(Step::Wait) };
            if !self.keeps_the_fill(&ask) {
                self.fill = None;
            }
            match ask {
                Command::EndSession => return Ok(Step::End),
                Command::Failed(err) => return Err(err),
                Command::EndStream => continue,
                Command::Want(order) => {
                    self.open.forget_delivered();
                    self.wants = self.wants.saturating_add(1);
                    self.place = 0;
                    self.walk = order.into();
                }
                Command::Fill { from, to } => match fill_range(from, to, self.exact_from.unwrap_or(self.frames)) {
                    Ok((frame, to)) => self.fill = Some(Fill::new(frame, to)),
                    Err(reason) => return Ok(Step::Refuse { frame: from, reason }),
                },
                Command::Frame(frame) => {
                    if let Err(reason) = frame_in_range(frame, self.frames) {
                        return Ok(Step::Refuse { frame, reason });
                    }
                    let names = self
                        .in_hand
                        .iter()
                        .take_while(|a| matches!(a, Command::Frame(_) | Command::EndStream))
                        .filter_map(|a| match a {
                            Command::Frame(f) => frame_in_range(*f, self.frames).is_ok().then_some(*f),
                            _ => None,
                        })
                        .collect();
                    return Ok(Step::Serve { frame, next: Next::Tiles(names) });
                }
            }
        }
    }

    /// The fill's next frame no ask has served, naming the one after it; `None` once none is left.
    fn fill_step(&mut self) -> Option<Step> {
        let fill = self.fill.as_mut()?;
        let Some(frame) = fill.unserved_from(fill.frame) else {
            self.fill = None;
            return None;
        };
        let after = fill.unserved_from(frame + 1);
        let first = std::mem::replace(&mut fill.first, false);
        match after {
            Some(after) => fill.frame = after,
            None => self.fill = None,
        }
        Some(Step::Serve { frame, next: Next::Fill { after, first } })
    }

    /// The walk's next frame, naming those after it; a range reaching past the series is refused whole.
    fn walk_step(&mut self) -> Option<Step> {
        loop {
            let [from, to] = self.walk.pop_front()?;
            if from.max(to) >= self.frames {
                let reason = format!("want {from}..={to} outside the series ({})", self.frames);
                return Some(Step::Refuse { frame: from.max(to), reason });
            }
            if from != to {
                self.walk.push_front([if from < to { from + 1 } else { from - 1 }, to]);
            }
            let place = self.place;
            self.place = self.place.saturating_add(1);
            if self.open.contains(from) || self.open.delivered(from) {
                continue;
            }
            let names = self.walk.iter().flat_map(|&[a, b]| range(a, b)).filter(|&f| !self.open.contains(f) && !self.open.delivered(f)).take(ASKS_AHEAD - 1).collect();
            return Some(Step::Serve { frame: from, next: Next::Walk { names, want: self.wants, place } });
        }
    }
}

fn range(a: u32, b: u32) -> Box<dyn Iterator<Item = u32>> {
    if a <= b { Box::new(a..=b) } else { Box::new((b..=a).rev()) }
}

pub fn frame_in_range(frame: u32, frames: u32) -> Result<(), String> {
    if frame < frames {
        Ok(())
    } else {
        Err(format!("frame index {frame} out of range ({frames})"))
    }
}

pub fn fill_range(from: u32, to: u32, frames: u32) -> Result<(u32, u32), String> {
    let last = frames.saturating_sub(1);
    if frames == 0 {
        Err("series is empty".into())
    } else if from > to || to >= frames {
        Err(format!("StreamFrames {from}..={to} outside 0..={last}"))
    } else {
        Ok((from, to))
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::Duration;

    fn tiles(names: &[u32]) -> Next {
        Next::Tiles(names.to_vec())
    }

    fn walk(names: &[u32], want: u32, place: u32) -> Next {
        Next::Walk { names: names.to_vec(), want, place }
    }

    /// The frames a planner serves until it waits, refusals as `None`.
    fn walked(plan: &mut Planner) -> Vec<Option<u32>> {
        let mut out = Vec::new();
        loop {
            match plan.next(|| None).unwrap() {
                Step::Serve { frame, .. } => out.push(Some(frame)),
                Step::Refuse { .. } => out.push(None),
                _ => return out,
            }
        }
    }

    /// A want's ranges are walked in order, a descending one downward, each frame naming those after it.
    #[test]
    fn a_want_walks_its_ranges_in_order() {
        let mut plan = Planner::new(10);
        plan.push(Command::Want(vec![[4, 4], [6, 5], [7, 8]]));
        assert_eq!(plan.next(|| None).unwrap(), Step::Serve { frame: 4, next: walk(&[6, 5, 7, 8], 1, 0) });
        assert_eq!(walked(&mut plan), [6, 5, 7, 8].map(Some));
    }

    /// Each walked frame carries its list's number and its place in that list's order, a frame passed over keeping its
    /// place, so a later list ranks above an earlier one; a frame the walk will pass over is not read ahead. Mutants:
    /// the place not reset at a list; a passed-over frame not counted; a delivered frame named ahead.
    #[test]
    fn a_walked_frame_carries_its_lists_number_and_its_place_in_it() {
        let open = OpenFrames::default();
        let mut plan = Planner::new(10).skipping(open.clone());
        plan.push(Command::Want(vec![[0, 3]]));
        assert_eq!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, next: walk(&[1, 2, 3], 1, 0) });
        assert_eq!(plan.next(|| None).unwrap(), Step::Serve { frame: 1, next: walk(&[2, 3], 1, 1) });
        open.start(7);
        open.start(9);
        open.deliver(9, Duration::from_secs(60));
        plan.push(Command::Want(vec![[7, 9]]));
        assert_eq!(plan.next(|| None).unwrap(), Step::Serve { frame: 8, next: walk(&[], 2, 1) });
    }

    /// A want replaces the last walk, and a frame it names again is served again when no stream of it is open or
    /// delivered: the planner alone knows of none.
    #[test]
    fn a_want_replaces_the_last_and_serves_again_what_it_names() {
        let mut plan = Planner::new(10);
        plan.push(Command::Want(vec![[0, 5]]));
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 1, .. }));
        plan.push(Command::Want(vec![[1, 2]]));
        assert_eq!(walked(&mut plan), [1, 2].map(Some));
    }

    /// A want naming a frame still open passes over it, in its place and among the names after it,
    /// and serves it again once it has closed.
    #[test]
    fn a_want_passes_over_an_open_frame_until_it_closes() {
        let open = OpenFrames::default();
        let mut plan = Planner::new(10).skipping(open.clone());
        open.start(1);
        open.start(4);
        plan.push(Command::Want(vec![[0, 5]]));
        assert_eq!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, next: walk(&[2, 3, 5], 1, 0) });
        assert_eq!(walked(&mut plan), [2, 3, 5].map(Some));
        open.deliver(1, Duration::ZERO);
        plan.push(Command::Want(vec![[4, 4], [1, 1]]));
        assert_eq!(walked(&mut plan), [Some(1)]);
    }

    /// A frame acknowledged whole after the want came, before the walk reaches it, is not served again under that want,
    /// nor under one arriving within a round trip of the delivery, which may have left the page before the frame landed;
    /// one the page stopped is served, and so is one a later want names. Mutants: delivery not kept (frame 2 served
    /// twice); deliveries forgotten at once at a want (frame 2 served again).
    #[test]
    fn a_frame_delivered_is_not_served_again_by_a_want_that_crossed_it() {
        let open = OpenFrames::default();
        let mut plan = Planner::new(10).skipping(open.clone());
        open.start(2);
        open.start(3);
        plan.push(Command::Want(vec![[0, 4]]));
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        open.deliver(2, Duration::from_secs(60));
        open.stop(3);
        assert_eq!(walked(&mut plan), [1, 3, 4].map(Some));
        plan.push(Command::Want(vec![[2, 2]]));
        assert_eq!(walked(&mut plan), []);
        open.start(5);
        open.deliver(5, Duration::ZERO);
        plan.push(Command::Want(vec![[5, 5]]));
        assert_eq!(walked(&mut plan), [Some(5)]);
    }

    /// A frame a want named and the next want drops is never served, if the walk had not reached it.
    #[test]
    fn a_frame_dropped_before_its_start_is_never_served() {
        let mut plan = Planner::new(10);
        plan.push(Command::Want(vec![[0, 5]]));
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        plan.push(Command::Want(vec![[9, 8]]));
        assert_eq!(walked(&mut plan), [9, 8].map(Some));
    }

    /// An ask during a walk is served first and the walk goes on behind it.
    #[test]
    fn an_ask_during_a_walk_goes_first_and_the_walk_goes_on() {
        let mut plan = Planner::new(10);
        plan.push(Command::Want(vec![[0, 3]]));
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        plan.push(Command::Frame(9));
        assert_eq!(walked(&mut plan), [9, 1, 2, 3].map(Some));
    }

    /// A want ends a running fill, and only a want marks the session listed, which puts its begins under the bound.
    /// Mutant: `listed` set by any ask (the second assertion fails).
    #[test]
    fn a_want_ends_a_running_fill() {
        let mut plan = Planner::new(10);
        plan.push(Command::Fill { from: 0, to: 9 });
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        plan.push(Command::Frame(7));
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 7, .. }));
        assert!(!plan.listed());
        plan.push(Command::Fill { from: 0, to: 9 });
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        plan.push(Command::Want(vec![[5, 5]]));
        assert_eq!(walked(&mut plan), [Some(5)]);
        assert!(plan.listed());
    }

    /// A range reaching past the series is refused whole, once, and the walk goes on.
    #[test]
    fn a_range_past_the_series_is_refused_whole_and_the_walk_goes_on() {
        let mut plan = Planner::new(10);
        plan.push(Command::Want(vec![[8, 4_000_000_000], [2, 3]]));
        assert_eq!(walked(&mut plan), [None, Some(2), Some(3)]);
    }

    /// Two `RequestFrame`s in hand: the first is served with the second as upcoming.
    #[test]
    fn pipelined_asks_supply_the_upcoming_frames() {
        let mut plan = Planner::new(10);
        for frame in [4, 5, 6] {
            plan.push(Command::Frame(frame));
        }
        assert_eq!(plan.next(|| None).unwrap(), Step::Serve { frame: 4, next: tiles(&[5, 6]) });
    }

    /// Each ask served names the asks still behind it, and the next one served names one fewer.
    #[test]
    fn each_served_ask_names_the_asks_still_behind_it() {
        let mut plan = Planner::new(10);
        for frame in [1, 4, 5] {
            plan.push(Command::Frame(frame));
        }
        assert_eq!(plan.next(|| None).unwrap(), Step::Serve { frame: 1, next: tiles(&[4, 5]) });
        assert_eq!(plan.next(|| None).unwrap(), Step::Serve { frame: 4, next: tiles(&[5]) });
    }

    /// A fill recites `from..=to` inclusive, each frame naming the next, and only its first
    /// frame says so, for `fills=`.
    #[test]
    fn a_fill_recites_from_to_inclusive_in_order() {
        let mut plan = Planner::new(8);
        plan.push(Command::Fill { from: 3, to: 7 });
        let mut served = Vec::new();
        loop {
            match plan.next(|| None).unwrap() {
                Step::Serve { frame, next: Next::Fill { after, first } } => served.push((frame, after, first)),
                Step::Wait => break,
                other => panic!("{other:?}"),
            }
        }
        assert_eq!(
            served,
            vec![
                (3, Some(4), true),
                (4, Some(5), false),
                (5, Some(6), false),
                (6, Some(7), false),
                (7, None, false),
            ]
        );
    }

    /// `EndStream` found between two frames of a fill stops it; the session goes on.
    #[test]
    fn end_stream_stops_a_fill_before_the_next_frame() {
        let mut plan = Planner::new(10);
        plan.push(Command::Fill { from: 3, to: 7 });
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 3, .. }));
        let mut arrived = Some(Command::EndStream);
        assert!(matches!(plan.next(|| arrived.take()).unwrap(), Step::Wait));
    }

    /// A data request found mid-fill ends the fill and is then served.
    #[test]
    fn a_data_request_during_a_fill_ends_it_and_is_served_next() {
        let mut plan = Planner::new(10);
        plan.push(Command::Fill { from: 0, to: 5 });
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::Frame(9));
        assert_eq!(plan.next(|| arrived.take()).unwrap(), Step::Serve { frame: 9, next: tiles(&[]) });
    }

    /// `EndSession` mid-fill: nothing more is served.
    #[test]
    fn end_session_during_a_fill_ends_the_session() {
        let mut plan = Planner::new(6);
        plan.push(Command::Fill { from: 0, to: 5 });
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::EndSession);
        assert!(matches!(plan.next(|| arrived.take()).unwrap(), Step::End));
        assert!(matches!(plan.next(|| None).unwrap(), Step::Wait));
    }

    /// `from > to`, or `to` past the series: `refuse` with `from`, no frame served.
    #[test]
    fn a_bad_range_is_refused_with_from() {
        for (from, to) in [(7, 3), (0, 9)] {
            let mut p = Planner::new(4);
            p.push(Command::Fill { from, to });
            match p.next(|| None).unwrap() {
                Step::Refuse { frame, .. } => assert_eq!(frame, from),
                other => panic!("served {other:?}"),
            }
            assert!(matches!(p.next(|| None).unwrap(), Step::Wait));
        }
    }

    /// An empty series refuses a fill from 0 with `from` 0.
    #[test]
    fn an_empty_series_is_refused_with_from() {
        let mut plan = Planner::new(0);
        plan.push(Command::Fill { from: 0, to: 0 });
        match plan.next(|| None).unwrap() {
            Step::Refuse { frame, reason } => {
                assert_eq!(frame, 0);
                assert!(reason.contains("empty"), "empty series refused as {reason}");
            }
            other => panic!("{other:?}"),
        }
    }

    /// A frame past the series is refused by the planner, before any reader or stream is touched.
    #[test]
    fn a_frame_out_of_range_is_refused_by_the_planner() {
        let mut plan = Planner::new(4);
        plan.push(Command::Frame(99));
        assert_eq!(
            plan.next(|| None).unwrap(),
            Step::Refuse { frame: 99, reason: "frame index 99 out of range (4)".into() }
        );
    }

    /// A name past the series behind the served frame is skipped, and the names after it kept.
    #[test]
    fn an_out_of_range_name_is_skipped_not_a_stop() {
        let mut plan = Planner::new(4);
        for frame in [1, 99, 2] {
            plan.push(Command::Frame(frame));
        }
        assert_eq!(plan.next(|| None).unwrap(), Step::Serve { frame: 1, next: tiles(&[2]) });
    }

    /// A fill is counted by its first frame once, and a fill stopped before its first frame never.
    #[test]
    fn a_fill_counts_once_and_a_cancelled_fill_not_at_all() {
        let firsts = |asks: Vec<Command>| {
            let mut plan = Planner::new(10);
            asks.into_iter().for_each(|a| plan.push(a));
            let mut firsts = 0;
            while let Step::Serve { next, .. } = plan.next(|| None).unwrap() {
                firsts += u32::from(matches!(next, Next::Fill { first: true, .. }));
            }
            firsts
        };
        assert_eq!(firsts(vec![Command::Fill { from: 2, to: 5 }]), 1);
        assert_eq!(firsts(vec![Command::Fill { from: 0, to: 9 }, Command::EndStream]), 0);
    }

    /// Both refusal texts are the ones `docs/WIRE.md` §FoD messages documents, word for word.
    #[test]
    fn the_refusal_texts_are_the_documented_ones() {
        assert_eq!(frame_in_range(9, 4), Err("frame index 9 out of range (4)".into()));
        assert_eq!(fill_range(2, 9, 4), Err("StreamFrames 2..=9 outside 0..=3".into()));
        assert_eq!(fill_range(0, 0, 0), Err("series is empty".into()));
    }

    /// A flood of asks holds at most `ASKS_AHEAD`, the frame being served among them; the rest stay in `poll`.
    #[test]
    fn the_loop_holds_no_more_than_asks_ahead() {
        let mut plan = Planner::new(1000);
        let mut offered = 0u32;
        let mut poll = || {
            if offered >= 800 {
                return None;
            }
            offered += 1;
            Some(Command::Frame(offered - 1))
        };
        for _ in 0..100 {
            let _ = plan.next(&mut poll).unwrap();
            assert!(
                plan.in_hand_len() < ASKS_AHEAD,
                "in_hand grew to {} past ASKS_AHEAD {ASKS_AHEAD}",
                plan.in_hand_len()
            );
        }
    }

    /// An end_stream between two asks ends neither, so the frame behind it is still read ahead.
    #[test]
    fn upcoming_reads_past_an_end_stream() {
        let mut plan = Planner::new(10);
        plan.push(Command::Frame(2));
        plan.push(Command::EndStream);
        plan.push(Command::Frame(4));
        assert_eq!(
            plan.next(|| None).unwrap(),
            Step::Serve { frame: 2, next: tiles(&[4]) },
            "an end_stream ends no ask, so 4 is still read ahead"
        );
    }

    /// A queued `Fill` is next; a frame behind it is not named as upcoming.
    #[test]
    fn upcoming_stops_at_the_first_ask_that_is_not_a_frame() {
        let mut plan = Planner::new(10);
        plan.push(Command::Frame(5));
        plan.push(Command::Fill { from: 7, to: 9 });
        plan.push(Command::Frame(9));
        assert_eq!(
            plan.next(|| None).unwrap(),
            Step::Serve { frame: 5, next: tiles(&[]) },
            "a fill is queued, so 9 is not the next frame to read"
        );
    }

    /// Every frame served until the planner waits, with what each named next.
    fn served(plan: &mut Planner) -> Vec<(u32, Next)> {
        let mut out = Vec::new();
        while let Step::Serve { frame, next } = plan.next(|| None).unwrap() {
            out.push((frame, next));
        }
        out
    }

    fn frames_of(steps: &[(u32, Next)]) -> Vec<u32> {
        steps.iter().map(|(f, _)| *f).collect()
    }

    /// Under `exact_from`, a fill covers the view's entries only: one reaching an exact entry is refused.
    #[test]
    fn under_exact_from_a_fill_reaching_an_exact_entry_is_refused() {
        let mut plan = Planner::new(8).exact_from(Some(4));
        plan.push(Command::Fill { from: 0, to: 3 });
        assert_eq!(frames_of(&served(&mut plan)), vec![0, 1, 2, 3]);
        plan.push(Command::Fill { from: 2, to: 4 });
        assert!(matches!(plan.next(|| None).unwrap(), Step::Refuse { frame: 2, .. }), "a fill reaching an exact entry was served");
    }

    /// Under `exact_from`, an ask for an exact frame mid-fill is served next and the fill resumes; a view ask still ends it.
    #[test]
    fn under_exact_from_an_exact_ask_keeps_the_fill_and_a_view_ask_ends_it() {
        let mut plan = Planner::new(8).exact_from(Some(4));
        plan.push(Command::Fill { from: 0, to: 3 });
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::Frame(6));
        assert!(matches!(plan.next(|| arrived.take()).unwrap(), Step::Serve { frame: 6, .. }));
        assert_eq!(frames_of(&served(&mut plan)), vec![1, 2, 3]);

        plan.push(Command::Fill { from: 0, to: 3 });
        assert!(matches!(plan.next(|| None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::Frame(2));
        assert!(matches!(plan.next(|| arrived.take()).unwrap(), Step::Serve { frame: 2, .. }));
        assert!(served(&mut plan).is_empty(), "a view ask no longer ended the fill");
    }

    /// An `Err` in hand makes `next` return it.
    #[test]
    fn a_reader_error_is_the_session_error() {
        let mut plan = Planner::new(2);
        plan.push(Command::Failed(anyhow::anyhow!("control broke")));
        assert!(plan.next(|| None).is_err(), "reader error was swallowed");
    }
}
