//! Our raw QUIC: the FoD control stream and one server uni a frame, on ALPN `wt-pacs/1`. docs/WIRE.md §The raw QUIC mapping

use crate::{tls, Ask, Dial, Seen, CONNECTION_WINDOW, STREAM_WINDOW};
use anyhow::{bail, Context, Result};
use fod::{encode_fod_msg, FodMsg};
use std::sync::{Arc, Mutex};
use tokio::task::JoinHandle;
use tokio::sync::mpsc::{UnboundedReceiver, UnboundedSender};
use wtransport::quinn;

pub fn endpoint(alpn: &[u8], pin: [u8; 32]) -> Result<(quinn::Endpoint, quinn::ClientConfig)> {
    let mut transport = quinn::TransportConfig::default();
    transport.stream_receive_window(STREAM_WINDOW.into());
    transport.receive_window(CONNECTION_WINDOW.into());
    let mut config = quinn::ClientConfig::new(Arc::new(quinn::crypto::rustls::QuicClientConfig::try_from(tls(pin, alpn))?));
    config.transport_config(Arc::new(transport));
    Ok((quinn::Endpoint::client("0.0.0.0:0".parse()?)?, config))
}

pub async fn connect(dial: &Dial, alpn: &[u8]) -> Result<(quinn::Endpoint, quinn::Connection)> {
    let authority = dial.url.strip_prefix("https://").context("an https:// URL")?.split('/').next().unwrap_or_default();
    let addr = tokio::net::lookup_host(authority).await?.next().context("no address")?;
    let (endpoint, config) = endpoint(alpn, dial.pin)?;
    let connection = endpoint.connect_with(config, addr, "localhost")?.await.context("handshake")?;
    Ok((endpoint, connection))
}

pub fn alpn_of(connection: &quinn::Connection) -> String {
    let data = connection.handshake_data().and_then(|d| d.downcast::<quinn::crypto::rustls::HandshakeData>().ok());
    data.and_then(|d| d.protocol).map(|p| String::from_utf8_lossy(&p).into_owned()).unwrap_or_default()
}

/// `stop_fill` (`quic-stop`): an ask stops every media stream open before it, and any but the asked frame's opened until
/// the next fill, so what the fill had written is not sent.
pub async fn run(dial: Dial, mut asks: UnboundedReceiver<Ask>, seen: UnboundedSender<Seen>, stop_fill: bool) -> Result<()> {
    let (_endpoint, connection) = connect(&dial, b"wt-pacs/1").await?;
    let readers: Arc<Mutex<Vec<JoinHandle<()>>>> = Arc::default();
    let stopping: Arc<Mutex<Option<u32>>> = Arc::default();
    seen.send(Seen::Spoke(alpn_of(&connection)))?;
    let (mut control, mut refusals) = connection.open_bi().await?;
    tokio::spawn({
        let seen = seen.clone();
        let connection = connection.clone();
        let readers = readers.clone();
        let stopping = stopping.clone();
        async move {
            while let Ok(mut uni) = connection.accept_uni().await {
                let (seen, stopping) = (seen.clone(), stopping.clone());
                let mut readers = readers.lock().unwrap();
                readers.retain(|r| !r.is_finished());
                readers.push(tokio::spawn(async move {
                    let mut head = [0u8; 8];
                    while uni.read_exact(&mut head).await.is_ok() {
                        let index = u32::from_be_bytes(head[4..].try_into().unwrap());
                        if stopping.lock().unwrap().is_some_and(|asked| asked != index) {
                            return;
                        }
                        let _ = seen.send(Seen::Head(index));
                        let mut envelope = head.to_vec();
                        envelope.resize(4 + u32::from_be_bytes(head[..4].try_into().unwrap()) as usize, 0);
                        if uni.read_exact(&mut envelope[8..]).await.is_err() {
                            return;
                        }
                        let _ = seen.send(Seen::Whole(index, envelope));
                    }
                }));
            }
        }
    });
    let mut refused = [0u8; 1];
    loop {
        tokio::select! {
            ask = asks.recv() => {
                let Some(ask) = ask else { return Ok(()) };
                let msg = match ask {
                    Ask::Fill { from, to } => FodMsg::StreamFrames { from, to },
                    Ask::Frame(frame) => FodMsg::RequestFrame { frame },
                };
                let mut stopped = Vec::new();
                if stop_fill {
                    *stopping.lock().unwrap() = match msg {
                        FodMsg::RequestFrame { frame } => {
                            stopped = std::mem::take(&mut *readers.lock().unwrap());
                            Some(frame)
                        }
                        _ => None,
                    };
                }
                control.write_all(&encode_fod_msg(&msg)?).await?;
                // A reader dropped mid-stream drops its quinn RecvStream, which sends STOP_SENDING.
                stopped.iter().for_each(JoinHandle::abort);
            }
            n = refusals.read(&mut refused) => bail!("the server wrote on the control stream ({n:?}): a refusal"),
        }
    }
}
