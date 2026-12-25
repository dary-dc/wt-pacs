//! The product's WebSocket: FoD as text messages, the frames' envelopes as binary messages joined. docs/WIRE.md §The WebSocket mapping

use crate::{tls, Ask, Dial, Seen};
use anyhow::{bail, Context, Result};
use fod::FodMsg;
use futures_util::{SinkExt, StreamExt};
use std::sync::Arc;
use tokio::sync::mpsc::{UnboundedReceiver, UnboundedSender};
use tokio_tungstenite::tungstenite::Message;

pub async fn run(dial: Dial, mut asks: UnboundedReceiver<Ask>, seen: UnboundedSender<Seen>) -> Result<()> {
    let authority = dial.url.strip_prefix("wss://").context("a wss:// URL")?.split('/').next().unwrap_or_default().to_owned();
    let tcp = tokio::net::TcpStream::connect(&authority).await?;
    tcp.set_nodelay(true)?;
    let connector = tokio_rustls::TlsConnector::from(Arc::new(tls(dial.pin, b"http/1.1")));
    let stream = connector.connect("localhost".try_into()?, tcp).await.context("TLS")?;
    let (socket, _) = tokio_tungstenite::client_async(dial.url.as_str(), stream).await.context("upgrade")?;
    seen.send(Seen::Spoke("websocket".into()))?;
    let (mut send, mut receive) = socket.split();
    let (mut envelope, mut head_told) = (Vec::new(), false);
    loop {
        tokio::select! {
            ask = asks.recv() => {
                let Some(ask) = ask else { return Ok(()) };
                let msg = match ask {
                    Ask::Fill { from, to } => FodMsg::StreamFrames { from, to },
                    Ask::Frame(frame) => FodMsg::RequestFrame { frame },
                };
                send.send(Message::text(serde_json::to_string(&msg)?)).await?;
            }
            message = receive.next() => match message.context("the socket closed")?? {
                Message::Binary(bytes) => {
                    envelope.extend_from_slice(&bytes);
                    while envelope.len() >= 8 {
                        let index = u32::from_be_bytes(envelope[4..8].try_into()?);
                        if !head_told {
                            head_told = true;
                            seen.send(Seen::Head(index))?;
                        }
                        let length = 4 + u32::from_be_bytes(envelope[..4].try_into()?) as usize;
                        if envelope.len() < length {
                            break;
                        }
                        let rest = envelope.split_off(length);
                        seen.send(Seen::Whole(index, std::mem::replace(&mut envelope, rest)))?;
                        head_told = false;
                    }
                }
                Message::Text(text) => bail!("the server refused: {text}"),
                _ => {}
            },
        }
    }
}
