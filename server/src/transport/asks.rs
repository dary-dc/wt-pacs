//! The session's asks, reader to loop: a channel of `ASKS_AHEAD`, and beside it, once that is full, the newest list.

use crate::transport::planner::{Command, ASKS_AHEAD};
use std::sync::{Arc, Mutex};
use tokio::sync::mpsc::{self, error::TrySendError};

/// Holds a list only while every message in the channel is older than it.
type NewestList = Arc<Mutex<Option<Command>>>;

pub fn channel() -> (AskSender, AskReceiver) {
    let (tx, rx) = mpsc::channel(ASKS_AHEAD);
    let list = NewestList::default();
    (AskSender { tx, list: Arc::clone(&list) }, AskReceiver { rx, list })
}

pub struct AskSender {
    tx: mpsc::Sender<Command>,
    list: NewestList,
}

#[derive(Debug)]
pub struct Closed;

impl AskSender {
    /// A list never waits: it replaces the one beside a full channel. Any other ask waits for room, behind that list.
    pub async fn send(&self, ask: Command) -> Result<(), Closed> {
        if self.tx.is_closed() {
            return Err(Closed);
        }
        if matches!(ask, Command::List { .. }) {
            let mut beside = self.list.lock().unwrap();
            match beside.is_some() {
                true => *beside = Some(ask),
                false => match self.tx.try_send(ask) {
                    Err(TrySendError::Full(ask)) => *beside = Some(ask),
                    Err(TrySendError::Closed(_)) => return Err(Closed),
                    Ok(()) => {}
                },
            }
            return Ok(());
        }
        let permit = self.tx.reserve().await.map_err(|_| Closed)?;
        let list = {
            let mut beside = self.list.lock().unwrap();
            match beside.take() {
                Some(list) => list,
                None => {
                    permit.send(ask);
                    return Ok(());
                }
            }
        };
        permit.send(list);
        self.tx.send(ask).await.map_err(|_| Closed)
    }

    /// A test's asks queued before the loop runs, as `mpsc::Sender::try_send`.
    #[cfg(test)]
    pub fn try_send(&self, ask: Command) -> Result<(), TrySendError<Command>> {
        self.tx.try_send(ask)
    }
}

pub struct AskReceiver {
    rx: mpsc::Receiver<Command>,
    list: NewestList,
}

impl AskReceiver {
    pub fn try_recv(&mut self) -> Option<Command> {
        let mut beside = self.list.lock().unwrap();
        self.rx.try_recv().ok().or_else(|| beside.take())
    }

    /// Cancel-safe, as `mpsc::Receiver::recv`.
    pub async fn recv(&mut self) -> Option<Command> {
        if let Some(ask) = self.try_recv() {
            return Some(ask);
        }
        match self.rx.recv().await {
            None => self.list.lock().unwrap().take(),
            ask => ask,
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn name(ask: &Command) -> String {
        match ask {
            Command::Frame(f) => format!("frame {f}"),
            Command::List { order } => format!("list {}", order[0][0]),
            other => format!("{other:?}"),
        }
    }

    /// With the channel full, lists replace one another beside it, and an ask read after them still comes after the newest.
    #[tokio::test]
    async fn an_ask_after_lists_comes_after_the_newest() {
        let (tx, mut rx) = channel();
        for f in 0..ASKS_AHEAD as u32 {
            tx.send(Command::Frame(f)).await.unwrap();
        }
        for k in 1..=3 {
            tx.send(Command::List { order: vec![[k, k]] }).await.unwrap();
        }
        let sender = tokio::spawn(async move { tx.send(Command::Fill { from: 0, to: 1 }).await.unwrap() });
        let mut seen = Vec::new();
        while let Some(ask) = rx.recv().await {
            seen.push(name(&ask));
            tokio::task::yield_now().await;
        }
        sender.await.unwrap();
        let mut want: Vec<String> = (0..ASKS_AHEAD).map(|f| format!("frame {f}")).collect();
        want.extend(["list 3".to_string(), "Fill { from: 0, to: 1 }".to_string()]);
        assert_eq!(seen, want);
    }
}
