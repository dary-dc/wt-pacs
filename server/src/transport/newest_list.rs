//! The one place for the session's newest list, reader to loop, and the frames written on this connection.
//! `docs/WIRE.md` §The list

use anyhow::Result;
use std::sync::{Arc, Mutex};
use tokio::sync::Notify;

/// What the reader hands the loop. Nothing waits: a list replaces the one in the place.
#[derive(Debug)]
pub enum Arrival {
    List { order: Vec<[u32; 2]>, forget: Vec<u32> },
    Goodbye,
    Failed(anyhow::Error),
}

#[derive(Debug, PartialEq, Eq)]
pub enum Step {
    /// `frame` is marked written; `after` is the list's next frame not written, for the read path to start.
    Serve { frame: u32, after: Option<u32> },
    /// The only source of refusal text.
    Refuse { frame: u32, reason: String },
    Wait,
    End,
}

struct Place {
    list: Vec<u32>,
    /// Indexed by entry, for the connection's life; only a list's `forget` clears a bit.
    written: Vec<bool>,
    refusal: Option<(u32, String)>,
    ended: bool,
    failed: Option<anyhow::Error>,
}

struct Shared {
    place: Mutex<Place>,
    arrived: Notify,
}

pub fn place(frames: u32) -> (Arriving, NewestList) {
    let place = Place { list: Vec::new(), written: vec![false; frames as usize], refusal: None, ended: false, failed: None };
    let shared = Arc::new(Shared { place: Mutex::new(place), arrived: Notify::new() });
    (Arriving(Arc::clone(&shared)), NewestList(shared))
}

pub struct Arriving(Arc<Shared>);

impl Arriving {
    /// `forget` is applied here, as the list arrives, never when the loop reads it: a later list may replace this one first.
    pub fn arrive(&self, arrival: Arrival) {
        let mut place = self.0.place.lock().unwrap();
        let frames = place.written.len() as u32;
        match arrival {
            Arrival::List { order, forget } => match list_frames(&order, &forget, frames) {
                Ok(list) => {
                    for f in forget {
                        place.written[f as usize] = false;
                    }
                    place.list = list;
                }
                Err(refusal) => place.refusal = Some(refusal),
            },
            Arrival::Goodbye => place.ended = true,
            Arrival::Failed(err) => place.failed = Some(err),
        }
        drop(place);
        self.0.arrived.notify_one();
    }
}

/// A reader that stops, however it stops, ends the session.
impl Drop for Arriving {
    fn drop(&mut self) {
        self.0.place.lock().unwrap().ended = true;
        self.0.arrived.notify_one();
    }
}

pub struct NewestList(Arc<Shared>);

impl NewestList {
    /// With `room`, the newest list's first frame not written, marked; without, only an end or a refusal.
    pub fn step(&self, room: bool) -> Result<Step> {
        let mut place = self.0.place.lock().unwrap();
        if let Some(err) = place.failed.take() {
            return Err(err);
        }
        if place.ended {
            return Ok(Step::End);
        }
        if let Some((frame, reason)) = place.refusal.take() {
            return Ok(Step::Refuse { frame, reason });
        }
        if !room {
            return Ok(Step::Wait);
        }
        let Place { list, written, .. } = &mut *place;
        let mut unwritten = list.iter().copied().filter(|&f| !written[f as usize]);
        let Some(frame) = unwritten.next() else { return Ok(Step::Wait) };
        let after = unwritten.next();
        written[frame as usize] = true;
        Ok(Step::Serve { frame, after })
    }

    /// Returns once something arrived since the last call; what arrived is read by `step`.
    pub async fn arrival(&self) {
        self.0.arrived.notified().await
    }
}

pub fn frame_in_range(frame: u32, frames: u32) -> Result<(), String> {
    if frame < frames {
        Ok(())
    } else {
        Err(format!("frame index {frame} out of range ({frames})"))
    }
}

/// A list's frames in its order, each once; a list longer than the series, or naming a frame past it in its order or its
/// `forget`, is refused whole.
pub fn list_frames(order: &[[u32; 2]], forget: &[u32], frames: u32) -> Result<Vec<u32>, (u32, String)> {
    let mut length = 0u64;
    for &[a, b] in order {
        frame_in_range(a.max(b), frames).map_err(|reason| (a.max(b), reason))?;
        length += u64::from(a.abs_diff(b)) + 1;
    }
    for &f in forget {
        frame_in_range(f, frames).map_err(|reason| (f, reason))?;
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

#[cfg(test)]
mod tests {
    use super::*;

    fn list(order: &[[u32; 2]]) -> Arrival {
        Arrival::List { order: order.to_vec(), forget: vec![] }
    }

    fn forgetting(order: &[[u32; 2]], forget: &[u32]) -> Arrival {
        Arrival::List { order: order.to_vec(), forget: forget.to_vec() }
    }

    /// Every frame the loop would write now, in order, as if each were written at once.
    fn drain(newest: &NewestList) -> Vec<u32> {
        std::iter::from_fn(|| match newest.step(true).unwrap() {
            Step::Serve { frame, .. } => Some(frame),
            _ => None,
        })
        .collect()
    }

    fn write_one(newest: &NewestList) -> u32 {
        match newest.step(true).unwrap() {
            Step::Serve { frame, .. } => frame,
            other => panic!("nothing written: {other:?}"),
        }
    }

    #[test]
    fn a_list_is_its_ranges_in_order_once_and_refused_whole_past_the_series() {
        assert_eq!(list_frames(&[[3, 5], [2, 0], [4, 6]], &[], 10).unwrap(), [3, 4, 5, 2, 1, 0, 6]);
        assert_eq!(list_frames(&[[0, 1], [10, 10]], &[], 10).unwrap_err().0, 10);
        assert_eq!(list_frames(&[[0, 1]], &[12], 10).unwrap_err(), (12, "frame index 12 out of range (10)".into()));
        assert!(list_frames(&[[0, 9], [0, 9]], &[], 10).unwrap_err().1.contains("longer than the series"));
    }

    /// The loop writes the newest list's first frame not written, naming the one after it for the read path.
    #[test]
    fn the_loop_writes_the_first_frame_not_written_and_names_the_next() {
        let (arriving, newest) = place(10);
        arriving.arrive(list(&[[4, 6]]));
        assert_eq!(newest.step(true).unwrap(), Step::Serve { frame: 4, after: Some(5) });
        arriving.arrive(list(&[[2, 2], [5, 5]]));
        assert_eq!(newest.step(true).unwrap(), Step::Serve { frame: 2, after: Some(5) });
        assert_eq!(newest.step(true).unwrap(), Step::Serve { frame: 5, after: None });
        assert_eq!(newest.step(true).unwrap(), Step::Wait);
    }

    /// Only the newest of several lists that arrive before the loop reads is acted on; the older ones leave nothing.
    #[test]
    fn of_lists_arrived_together_only_the_newest_is_served() {
        let (arriving, newest) = place(10);
        for k in 1..=3 {
            arriving.arrive(list(&[[k, k]]));
        }
        assert_eq!(drain(&newest), [3]);
    }

    /// Without room nothing is written, but an end or a refusal is still read.
    #[test]
    fn without_room_nothing_is_written() {
        let (arriving, newest) = place(10);
        arriving.arrive(list(&[[0, 3]]));
        assert_eq!(newest.step(false).unwrap(), Step::Wait);
        arriving.arrive(list(&[[0, 12]]));
        assert!(matches!(newest.step(false).unwrap(), Step::Refuse { frame: 12, .. }));
        assert_eq!(newest.step(true).unwrap(), Step::Serve { frame: 0, after: Some(1) });
    }

    /// A bad list is refused whole and the list before it stays.
    #[test]
    fn a_bad_list_is_refused_and_the_last_good_one_stays() {
        let (arriving, newest) = place(10);
        arriving.arrive(list(&[[0, 1]]));
        arriving.arrive(list(&[[3, 3], [10, 10]]));
        assert_eq!(newest.step(true).unwrap(), Step::Refuse { frame: 10, reason: "frame index 10 out of range (10)".into() });
        assert_eq!(drain(&newest), [0, 1]);
    }

    /// Away and back while on its way (LIST-NEVER-TWICE §2): a frame written, left out by a list and named again, is not
    /// written twice.
    #[test]
    fn a_frame_left_out_and_named_again_is_not_written_twice() {
        let (arriving, newest) = place(10);
        arriving.arrive(list(&[[0, 1]]));
        assert_eq!(write_one(&newest), 0);
        arriving.arrive(list(&[[5, 5]]));
        arriving.arrive(list(&[[0, 1]]));
        assert_eq!(drain(&newest), [1]);
    }

    /// Landed, then lost: a frame the page had and names in `forget` is written again, in its place in the order.
    #[test]
    fn a_frame_named_in_forget_is_written_again_in_its_place() {
        let (arriving, newest) = place(10);
        arriving.arrive(list(&[[0, 2]]));
        assert_eq!(drain(&newest), [0, 1, 2]);
        arriving.arrive(forgetting(&[[3, 3], [1, 1]], &[1]));
        assert_eq!(drain(&newest), [3, 1]);
    }

    /// `forget` holds though a newer list replaces its own before the loop reads: it is applied as the list arrives.
    #[test]
    fn forget_holds_when_its_list_is_replaced_before_the_loop_reads() {
        let (arriving, newest) = place(10);
        arriving.arrive(list(&[[0, 0]]));
        assert_eq!(write_one(&newest), 0);
        arriving.arrive(forgetting(&[[0, 1]], &[0]));
        arriving.arrive(list(&[[0, 2]]));
        assert_eq!(drain(&newest), [0, 1, 2]);
    }

    /// `forget` clears a frame once: a later list naming the frame again, without `forget`, does not write it a third time.
    #[test]
    fn forget_clears_a_frame_once() {
        let (arriving, newest) = place(10);
        arriving.arrive(list(&[[0, 0]]));
        assert_eq!(write_one(&newest), 0);
        arriving.arrive(forgetting(&[[0, 0]], &[0]));
        assert_eq!(write_one(&newest), 0);
        arriving.arrive(list(&[[4, 4]]));
        arriving.arrive(list(&[[0, 0]]));
        assert_eq!(drain(&newest), Vec::<u32>::new());
    }

    /// A new connection is a new place: it has written nothing, so its first list is served whole.
    #[test]
    fn a_new_place_has_written_nothing() {
        let (arriving, newest) = place(4);
        arriving.arrive(list(&[[0, 3]]));
        assert_eq!(drain(&newest), [0, 1, 2, 3]);
        let (arriving, newest) = place(4);
        arriving.arrive(list(&[[0, 3]]));
        assert_eq!(drain(&newest), [0, 1, 2, 3]);
    }

    /// A goodbye ends the session, and so does a reader that stops without one; a failure is returned.
    #[test]
    fn a_goodbye_a_stopped_reader_and_a_failure_end_the_session() {
        let (arriving, newest) = place(4);
        arriving.arrive(list(&[[0, 3]]));
        arriving.arrive(Arrival::Goodbye);
        assert_eq!(newest.step(true).unwrap(), Step::End);
        let (arriving, newest) = place(4);
        drop(arriving);
        assert_eq!(newest.step(true).unwrap(), Step::End);
        let (arriving, newest) = place(4);
        arriving.arrive(Arrival::Failed(anyhow::anyhow!("bad message")));
        assert!(newest.step(true).is_err());
    }

    /// An arrival wakes the loop even if it came before the loop waited.
    #[tokio::test]
    async fn an_arrival_before_the_wait_still_wakes_it() {
        let (arriving, newest) = place(4);
        arriving.arrive(list(&[[0, 0]]));
        tokio::time::timeout(std::time::Duration::from_secs(1), newest.arrival()).await.expect("the arrival was missed");
    }
}
