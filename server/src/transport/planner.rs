//! What to serve next, decided without I/O. `docs/adr/disk-access.md`.

use anyhow::Result;
use std::collections::VecDeque;

/// Asks the server holds, the frame being served among them. A tile reader takes what fits (`slots − 1`).
pub const ASKS_AHEAD: usize = 8;

/// What the loop consumes. `EndSession`, the peer's goodbye, and `Failed` end it; every other ask but `EndStream` carries frames.
#[derive(Debug)]
pub enum Command {
    Frame(u32),
    Fill { from: u32, to: u32 },
    /// The page's newest list. `docs/WIRE.md` §The list
    List { order: Vec<[u32; 2]> },
    EndStream,
    EndSession,
    Failed(anyhow::Error),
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
    list: Vec<u32>,
    /// Every frame served in this connection, whatever asked it; a list skips these, a `request_frame` does not.
    written: Vec<bool>,
    frames: u32,
    exact_from: Option<u32>,
}

impl Planner {
    pub fn new(frames: u32) -> Self {
        Self {
            in_hand: VecDeque::new(),
            fill: None,
            list: Vec::new(),
            written: vec![false; frames as usize],
            frames,
            exact_from: None,
        }
    }

    /// Entries `n..` are the exact file's: an ask for one keeps the fill, and a fill covers entries under `n` only.
    /// docs/client/evidence/exact-frames-as-further-indexes.md
    pub fn exact_from(self, n: Option<u32>) -> Self {
        Self { exact_from: n, ..self }
    }

    fn is_exact(&self, ask: &Command) -> bool {
        let Command::Frame(f) = ask else { return false };
        self.exact_from.is_some_and(|n| *f >= n) && *f < self.frames
    }

    /// An exact ask counts apart from `ASKS_AHEAD` and is held once per frame, so view asks behind any number of them are read.
    pub fn push(&mut self, ask: Command) {
        let held = self.is_exact(&ask) && self.in_hand.iter().any(|a| matches!((a, &ask), (Command::Frame(f), Command::Frame(g)) if f == g));
        if matches!(ask, Command::List { .. }) {
            self.in_hand.retain(|a| !matches!(a, Command::List { .. }));
        }
        if !held {
            self.in_hand.push_back(ask);
        }
    }

    fn asks_ahead(&self) -> usize {
        self.in_hand.iter().filter(|a| !self.is_exact(a) && !matches!(a, Command::List { .. })).count()
    }

    #[cfg(test)]
    fn in_hand_len(&self) -> usize {
        self.in_hand.len()
    }

    /// `poll` yields asks that arrived since the last step; a fill checks it between frames. Without `exact_room`,
    /// exact asks stay in hand, in their order, and the rest are served past them.
    pub fn next(&mut self, exact_room: bool, poll: impl FnMut() -> Option<Command>) -> Result<Step> {
        let step = self.decide(exact_room, poll)?;
        if let Step::Serve { frame, .. } = step {
            self.written[frame as usize] = true;
        }
        Ok(step)
    }

    fn decide(&mut self, exact_room: bool, mut poll: impl FnMut() -> Option<Command>) -> Result<Step> {
        while self.asks_ahead() < ASKS_AHEAD {
            let Some(ask) = poll() else { break };
            self.push(ask);
        }
        loop {
            let Some(at) = self.in_hand.iter().position(|a| exact_room || !self.is_exact(a)) else {
                return Ok(self.fill_step().or_else(|| self.list_step()).unwrap_or(Step::Wait));
            };
            let ask = self.in_hand.remove(at).expect("found");
            if !self.is_exact(&ask) {
                self.fill = None;
            }
            match ask {
                Command::EndSession => return Ok(Step::End),
                Command::Failed(err) => return Err(err),
                Command::EndStream => continue,
                Command::Fill { from, to } => match fill_range(from, to, self.exact_from.unwrap_or(self.frames)) {
                    Ok((frame, to)) => {
                        self.list.clear();
                        self.fill = Some(Fill::new(frame, to));
                    }
                    Err(reason) => return Ok(Step::Refuse { frame: from, reason }),
                },
                Command::List { order } => match list_frames(&order, self.frames) {
                    Ok(list) => self.list = list,
                    Err((frame, reason)) => return Ok(Step::Refuse { frame, reason }),
                },
                Command::Frame(frame) => {
                    if let Err(reason) = frame_in_range(frame, self.frames) {
                        return Ok(Step::Refuse { frame, reason });
                    }
                    let names = self
                        .in_hand
                        .iter()
                        .skip(at)
                        .take_while(|a| matches!(a, Command::Frame(_) | Command::EndStream))
                        .filter(|a| exact_room || !self.is_exact(a))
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

    /// The newest list's first frame not yet written, naming the one after it.
    fn list_step(&self) -> Option<Step> {
        let mut unwritten = self.list.iter().copied().filter(|&f| !self.written[f as usize]);
        let frame = unwritten.next()?;
        Some(Step::Serve { frame, next: Next::Fill { after: unwritten.next(), first: false } })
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
}

pub fn frame_in_range(frame: u32, frames: u32) -> Result<(), String> {
    if frame < frames {
        Ok(())
    } else {
        Err(format!("frame index {frame} out of range ({frames})"))
    }
}

/// A list's frames in its order, each once; a list longer than the series or naming a frame past it is refused whole.
pub fn list_frames(order: &[[u32; 2]], frames: u32) -> Result<Vec<u32>, (u32, String)> {
    let mut length = 0u64;
    for &[a, b] in order {
        frame_in_range(a.max(b), frames).map_err(|reason| (a.max(b), reason))?;
        length += u64::from(a.abs_diff(b)) + 1;
    }
    if length > u64::from(frames) {
        return Err((order[0][0], format!("list of {length} frames longer than the series ({frames})")));
    }
    let mut seen = vec![false; frames as usize];
    let mut list = Vec::with_capacity(length as usize);
    for &[a, b] in order {
        for k in 0..=a.abs_diff(b) {
            let f = if a <= b { a + k } else { a - k };
            if !std::mem::replace(&mut seen[f as usize], true) {
                list.push(f);
            }
        }
    }
    Ok(list)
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

    fn tiles(names: &[u32]) -> Next {
        Next::Tiles(names.to_vec())
    }

    /// A list's ranges run either way, in its order, each frame once; past the series or longer than it, refused whole.
    #[test]
    fn a_list_is_its_ranges_in_order_once_and_refused_whole_past_the_series() {
        assert_eq!(list_frames(&[[4, 6], [3, 1], [5, 5]], 10), Ok(vec![4, 5, 6, 3, 2, 1]));
        assert_eq!(list_frames(&[[8, 10]], 10), Err((10, "frame index 10 out of range (10)".into())));
        assert_eq!(list_frames(&[[2, 9], [3, 0]], 10), Err((2, "list of 12 frames longer than the series (10)".into())));
    }

    /// A list replaces the opening fill and is served in its order, passing every frame already written.
    #[test]
    fn a_list_replaces_the_fill_and_passes_what_was_written() {
        let mut plan = Planner::new(10);
        plan.push(Command::Fill { from: 0, to: 9 });
        assert_eq!(frames_of(&served_n(&mut plan, 2)), vec![0, 1]);
        plan.push(Command::List { order: vec![[3, 0]] });
        assert_eq!(frames_of(&served(&mut plan)), vec![3, 2]);
        plan.push(Command::List { order: vec![[1, 1], [5, 4]] });
        assert_eq!(frames_of(&served(&mut plan)), vec![5, 4]);
    }

    /// A frame asked by name is served once more though written, whatever the list says, and the list does not write it a third time.
    #[test]
    fn a_frame_asked_by_name_comes_once_whatever_the_list_says() {
        for listed in [false, true] {
            let mut plan = Planner::new(10);
            plan.push(Command::List { order: vec![[0, 2]] });
            assert_eq!(frames_of(&served(&mut plan)), vec![0, 1, 2]);
            plan.push(Command::Frame(1));
            plan.push(Command::List { order: if listed { vec![[1, 1], [3, 3]] } else { vec![[3, 3]] } });
            assert_eq!(frames_of(&served(&mut plan)), vec![1, 3], "listed {listed}");
        }
    }

    fn served_n(plan: &mut Planner, n: usize) -> Vec<(u32, Next)> {
        (0..n)
            .map(|_| match plan.next(true, || None).unwrap() {
                Step::Serve { frame, next } => (frame, next),
                other => panic!("{other:?}"),
            })
            .collect()
    }

    /// Two `RequestFrame`s in hand: the first is served with the second as upcoming.
    #[test]
    fn pipelined_asks_supply_the_upcoming_frames() {
        let mut plan = Planner::new(10);
        for frame in [4, 5, 6] {
            plan.push(Command::Frame(frame));
        }
        assert_eq!(plan.next(true, || None).unwrap(), Step::Serve { frame: 4, next: tiles(&[5, 6]) });
    }

    /// Each ask served names the asks still behind it, and the next one served names one fewer.
    #[test]
    fn each_served_ask_names_the_asks_still_behind_it() {
        let mut plan = Planner::new(10);
        for frame in [1, 4, 5] {
            plan.push(Command::Frame(frame));
        }
        assert_eq!(plan.next(true, || None).unwrap(), Step::Serve { frame: 1, next: tiles(&[4, 5]) });
        assert_eq!(plan.next(true, || None).unwrap(), Step::Serve { frame: 4, next: tiles(&[5]) });
    }

    /// A fill recites `from..=to` inclusive, each frame naming the next, and only its first
    /// frame says so, for `fills=`.
    #[test]
    fn a_fill_recites_from_to_inclusive_in_order() {
        let mut plan = Planner::new(8);
        plan.push(Command::Fill { from: 3, to: 7 });
        let mut served = Vec::new();
        loop {
            match plan.next(true, || None).unwrap() {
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
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Serve { frame: 3, .. }));
        let mut arrived = Some(Command::EndStream);
        assert!(matches!(plan.next(true, || arrived.take()).unwrap(), Step::Wait));
    }

    /// A data request found mid-fill ends the fill and is then served.
    #[test]
    fn a_data_request_during_a_fill_ends_it_and_is_served_next() {
        let mut plan = Planner::new(10);
        plan.push(Command::Fill { from: 0, to: 5 });
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::Frame(9));
        assert_eq!(plan.next(true, || arrived.take()).unwrap(), Step::Serve { frame: 9, next: tiles(&[]) });
    }

    /// `EndSession` mid-fill: nothing more is served.
    #[test]
    fn end_session_during_a_fill_ends_the_session() {
        let mut plan = Planner::new(6);
        plan.push(Command::Fill { from: 0, to: 5 });
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::EndSession);
        assert!(matches!(plan.next(true, || arrived.take()).unwrap(), Step::End));
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Wait));
    }

    /// `from > to`, or `to` past the series: `refuse` with `from`, no frame served.
    #[test]
    fn a_bad_range_is_refused_with_from() {
        for (from, to) in [(7, 3), (0, 9)] {
            let mut p = Planner::new(4);
            p.push(Command::Fill { from, to });
            match p.next(true, || None).unwrap() {
                Step::Refuse { frame, .. } => assert_eq!(frame, from),
                other => panic!("served {other:?}"),
            }
            assert!(matches!(p.next(true, || None).unwrap(), Step::Wait));
        }
    }

    /// An empty series refuses a fill from 0 with `from` 0.
    #[test]
    fn an_empty_series_is_refused_with_from() {
        let mut plan = Planner::new(0);
        plan.push(Command::Fill { from: 0, to: 0 });
        match plan.next(true, || None).unwrap() {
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
            plan.next(true, || None).unwrap(),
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
        assert_eq!(plan.next(true, || None).unwrap(), Step::Serve { frame: 1, next: tiles(&[2]) });
    }

    /// A fill is counted by its first frame once, and a fill stopped before its first frame never.
    #[test]
    fn a_fill_counts_once_and_a_cancelled_fill_not_at_all() {
        let firsts = |asks: Vec<Command>| {
            let mut plan = Planner::new(10);
            asks.into_iter().for_each(|a| plan.push(a));
            let mut firsts = 0;
            while let Step::Serve { next, .. } = plan.next(true, || None).unwrap() {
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
            let _ = plan.next(true, &mut poll).unwrap();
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
            plan.next(true, || None).unwrap(),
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
            plan.next(true, || None).unwrap(),
            Step::Serve { frame: 5, next: tiles(&[]) },
            "a fill is queued, so 9 is not the next frame to read"
        );
    }

    /// Every frame served until the planner waits, with what each named next.
    fn served(plan: &mut Planner) -> Vec<(u32, Next)> {
        let mut out = Vec::new();
        while let Step::Serve { frame, next } = plan.next(true, || None).unwrap() {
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
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Refuse { frame: 2, .. }), "a fill reaching an exact entry was served");
    }

    /// Under `exact_from`, an ask for an exact frame mid-fill is served next and the fill resumes; a view ask still ends it.
    #[test]
    fn under_exact_from_an_exact_ask_keeps_the_fill_and_a_view_ask_ends_it() {
        let mut plan = Planner::new(8).exact_from(Some(4));
        plan.push(Command::Fill { from: 0, to: 3 });
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::Frame(6));
        assert!(matches!(plan.next(true, || arrived.take()).unwrap(), Step::Serve { frame: 6, .. }));
        assert_eq!(frames_of(&served(&mut plan)), vec![1, 2, 3]);

        plan.push(Command::Fill { from: 0, to: 3 });
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::Frame(2));
        assert!(matches!(plan.next(true, || arrived.take()).unwrap(), Step::Serve { frame: 2, .. }));
        assert!(served(&mut plan).is_empty(), "a view ask no longer ended the fill");
    }

    /// Without exact room, a view ask behind any number of exact asks is served past them, naming none of them to read
    /// ahead; each exact frame is held once, and once room returns the exact asks are served in their order.
    #[test]
    fn without_exact_room_view_asks_pass_exact_asks_held_in_order() {
        let mut plan = Planner::new(16).exact_from(Some(8));
        let mut arriving = (0..64).map(|i| Command::Frame(8 + (i * 3) % 8)).chain([Command::Frame(1)]);
        assert_eq!(plan.next(false, || arriving.next()).unwrap(), Step::Serve { frame: 1, next: tiles(&[]) });
        assert_eq!(plan.next(false, || None).unwrap(), Step::Wait);
        assert_eq!(frames_of(&served(&mut plan)), vec![8, 11, 14, 9, 12, 15, 10, 13]);

        for frame in [1, 9, 2] {
            plan.push(Command::Frame(frame));
        }
        assert_eq!(plan.next(false, || None).unwrap(), Step::Serve { frame: 1, next: tiles(&[2]) });
    }

    /// Asks out of range past `exact_from`, made while there is no exact room, count toward `ASKS_AHEAD`: the asks read
    /// ahead stay bounded however many such asks arrive.
    #[test]
    fn without_exact_room_out_of_range_asks_are_not_held_without_bound() {
        let mut plan = Planner::new(16).exact_from(Some(8));
        let mut arriving = (0..10_000u32).map(|i| Command::Frame(16 + i));
        for _ in 0..100 {
            let _ = plan.next(false, || arriving.next());
        }
        assert!(plan.in_hand_len() <= ASKS_AHEAD + 8, "{} asks held", plan.in_hand_len());
    }

    /// An ask out of range past `exact_from` is refused while exact asks wait for room, not held behind them.
    #[test]
    fn without_exact_room_an_out_of_range_ask_is_refused_past_held_exact_asks() {
        let mut plan = Planner::new(16).exact_from(Some(8));
        for frame in [8, 9, 16] {
            plan.push(Command::Frame(frame));
        }
        assert!(matches!(plan.next(false, || None).unwrap(), Step::Refuse { frame: 16, .. }), "the out-of-range ask was held");
        assert_eq!(plan.next(false, || None).unwrap(), Step::Wait);
        assert_eq!(plan.in_hand_len(), 2);
    }

    /// The boundary of `exact_from`: an ask for entry `n`, the first exact one, keeps the fill; entry `n - 1` ends it.
    #[test]
    fn the_first_exact_entry_keeps_the_fill_and_the_last_view_entry_ends_it() {
        let mut plan = Planner::new(8).exact_from(Some(4));
        plan.push(Command::Fill { from: 0, to: 3 });
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::Frame(4));
        assert!(matches!(plan.next(true, || arrived.take()).unwrap(), Step::Serve { frame: 4, .. }));
        assert_eq!(frames_of(&served(&mut plan)), vec![1, 2, 3], "the first exact entry ended the fill");

        plan.push(Command::Fill { from: 0, to: 2 });
        assert!(matches!(plan.next(true, || None).unwrap(), Step::Serve { frame: 0, .. }));
        let mut arrived = Some(Command::Frame(3));
        assert!(matches!(plan.next(true, || arrived.take()).unwrap(), Step::Serve { frame: 3, .. }));
        assert!(served(&mut plan).is_empty(), "the last view entry kept the fill");
    }

    /// An `Err` in hand makes `next` return it.
    #[test]
    fn a_reader_error_is_the_session_error() {
        let mut plan = Planner::new(2);
        plan.push(Command::Failed(anyhow::anyhow!("control broke")));
        assert!(plan.next(true, || None).is_err(), "reader error was swallowed");
    }
}

#[cfg(test)]
mod overload_probe {
    use super::*;

    /// Twenty lists waiting when the loop decides (a serve slower than their gaps): which list does the next write come from?
    #[test]
    fn twenty_lists_waiting() {
        let mut plan = Planner::new(100);
        let mut waiting: std::collections::VecDeque<Command> =
            (0..20u32).map(|k| Command::List { order: vec![[k * 5, k * 5 + 4]] }).collect();
        let mut served = Vec::new();
        for _ in 0..3 {
            if let Step::Serve { frame, .. } = plan.next(true, || waiting.pop_front()).unwrap() {
                served.push(frame);
            }
        }
        println!("PROBE served {served:?}; the newest list starts at 95; {} lists still unread", waiting.len());
    }
}

#[cfg(test)]
mod overload_cost {
    use super::*;

    /// The server's work for one list, decoded and expanded, timed on this container.
    #[test]
    #[ignore]
    fn one_list_costs() {
        let body = br#"{"op":"want","order":[[24,34],[23,20],[600,610],[1200,1190],[1999,1999]]}"#;
        let n = 200_000;
        let t = std::time::Instant::now();
        let mut total = 0usize;
        for _ in 0..n {
            let msg = fod::decode_fod_body(body).unwrap();
            if let fod::FodMsg::Want { order } = msg {
                total += list_frames(&order, 2000).unwrap().len();
            }
        }
        println!("PROBE {:.2} us a list ({} frames each, series 2000)", t.elapsed().as_secs_f64() * 1e6 / n as f64, total / n);
    }
}
