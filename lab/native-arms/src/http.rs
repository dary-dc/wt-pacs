//! The HTTP arms, the fill shape of `lab/htj2k-transports/fetch-session.ts`: a fill is one ranged GET of `series.bin`
//! from its first owed byte to its last frame's end; an ask aborts it and GETs the asked frame's range; the next fill
//! resumes from the first byte not received.

use crate::{quic, tls, Ask, Dial, Ranges, Seen, CONNECTION_WINDOW, STREAM_WINDOW};
use anyhow::{anyhow, bail, Context, Result};
use bytes::{Buf, Bytes};
use std::sync::{Arc, Mutex};
use tokio::sync::mpsc::{self, UnboundedReceiver, UnboundedSender};
use tokio::task::JoinHandle;

#[derive(Clone)]
enum Client {
    H2(h2::client::SendRequest<Bytes>),
    H3(h3::client::SendRequest<h3_quinn::OpenStreams, Bytes>),
}

/// A GET under way: the frame its bytes are in, and that frame's bytes read so far.
struct Read {
    frame: u32,
    to: u32,
    pos: u64,
    bytes: Vec<u8>,
    head_told: bool,
}

impl Read {
    fn new(frame: u32, to: u32, ranges: &Ranges) -> Self {
        Read { frame, to, pos: ranges[frame as usize].0, bytes: Vec::new(), head_told: false }
    }

    fn end(&self, ranges: &Ranges) -> u64 {
        let (offset, length) = ranges[self.to as usize];
        offset + length - 1
    }

    /// Bytes in, every head and envelope they complete told.
    fn take(&mut self, chunk: &[u8], ranges: &Ranges, seen: &UnboundedSender<Seen>) {
        self.bytes.extend_from_slice(chunk);
        self.pos += chunk.len() as u64;
        while self.frame <= self.to {
            if self.bytes.len() >= 8 && !self.head_told {
                self.head_told = true;
                let _ = seen.send(Seen::Head(self.frame));
            }
            let length = ranges[self.frame as usize].1 as usize;
            if self.bytes.len() < length {
                return;
            }
            let rest = self.bytes.split_off(length);
            let _ = seen.send(Seen::Whole(self.frame, std::mem::replace(&mut self.bytes, rest)));
            self.frame += 1;
            self.head_told = false;
        }
    }
}

pub async fn run_h2(dial: Dial, asks: UnboundedReceiver<Ask>, seen: UnboundedSender<Seen>) -> Result<()> {
    let authority = dial.url.strip_prefix("https://").context("an https:// URL")?.split('/').next().unwrap_or_default().to_owned();
    let tcp = tokio::net::TcpStream::connect(&authority).await?;
    tcp.set_nodelay(true)?;
    let connector = tokio_rustls::TlsConnector::from(Arc::new(tls(dial.pin, b"h2")));
    let stream = connector.connect("localhost".try_into()?, tcp).await.context("TLS")?;
    seen.send(Seen::Spoke(String::from_utf8_lossy(stream.get_ref().1.alpn_protocol().unwrap_or_default()).into_owned()))?;
    let (client, connection) = h2::client::Builder::new()
        .initial_window_size(STREAM_WINDOW)
        .initial_connection_window_size(CONNECTION_WINDOW)
        .handshake(stream)
        .await?;
    tokio::spawn(connection);
    serve(Client::H2(client), dial, asks, seen).await
}

pub async fn run_h3(dial: Dial, asks: UnboundedReceiver<Ask>, seen: UnboundedSender<Seen>) -> Result<()> {
    let (_endpoint, connection) = quic::connect(&dial, b"h3").await?;
    seen.send(Seen::Spoke(quic::alpn_of(&connection)))?;
    let (mut driver, client) = h3::client::new(h3_quinn::Connection::new(connection)).await?;
    tokio::spawn(async move { futures_util::future::poll_fn(|cx| driver.poll_close(cx)).await });
    serve(Client::H3(client), dial, asks, seen).await
}

async fn serve(client: Client, dial: Dial, mut asks: UnboundedReceiver<Ask>, seen: UnboundedSender<Seen>) -> Result<()> {
    let (fail, mut failed) = mpsc::unbounded_channel::<anyhow::Error>();
    let mut running: Option<(JoinHandle<()>, Arc<Mutex<Read>>)> = None;
    let mut kept: Option<Read> = None;
    loop {
        tokio::select! {
            ask = asks.recv() => match ask {
                None => return Ok(()),
                Some(Ask::Frame(frame)) => {
                    kept = end_fill(&mut running).or(kept);
                    let read = Arc::new(Mutex::new(Read::new(frame, frame, &dial.ranges)));
                    let _ = spawn(&client, &dial, read, &seen, &fail);
                }
                Some(Ask::Fill { from, to }) => {
                    let read = match end_fill(&mut running).or(kept.take()) {
                        Some(k) if k.frame == from => Read { to, ..k },
                        _ => Read::new(from, to, &dial.ranges),
                    };
                    let read = Arc::new(Mutex::new(read));
                    running = Some((spawn(&client, &dial, read.clone(), &seen, &fail), read));
                }
            },
            e = failed.recv() => return Err(e.unwrap_or_else(|| anyhow!("a GET ended unreported"))),
        }
    }
}

/// What the aborted fill had read of the frame it was in.
fn end_fill(running: &mut Option<(JoinHandle<()>, Arc<Mutex<Read>>)>) -> Option<Read> {
    let (task, read) = running.take()?;
    task.abort();
    let read = read.lock().unwrap();
    Some(Read { frame: read.frame, to: read.to, pos: read.pos, bytes: read.bytes.clone(), head_told: read.head_told })
}

fn spawn(client: &Client, dial: &Dial, read: Arc<Mutex<Read>>, seen: &UnboundedSender<Seen>, fail: &UnboundedSender<anyhow::Error>) -> JoinHandle<()> {
    let (client, url, ranges, seen, fail) = (client.clone(), dial.url.clone(), dial.ranges.clone(), seen.clone(), fail.clone());
    tokio::spawn(async move {
        if let Err(e) = get(client, &url, &ranges, &read, &seen).await {
            let _ = fail.send(e);
        }
    })
}

async fn get(client: Client, url: &str, ranges: &Ranges, read: &Mutex<Read>, seen: &UnboundedSender<Seen>) -> Result<()> {
    let (from, to) = {
        let r = read.lock().unwrap();
        (r.pos, r.end(ranges))
    };
    let range = format!("bytes={from}-{to}");
    let request = http::Request::get(url).header("range", &range).body(())?;
    let take = |chunk: &[u8]| read.lock().unwrap().take(chunk, ranges, seen);
    match client {
        Client::H2(client) => {
            let mut client = client.ready().await?;
            let (response, _) = client.send_request(request, true)?;
            let response = response.await?;
            if response.status() != 206 {
                bail!("GET {range}: HTTP {}", response.status());
            }
            let mut body = response.into_body();
            while let Some(chunk) = body.data().await {
                let chunk = chunk?;
                body.flow_control().release_capacity(chunk.len())?;
                take(&chunk);
            }
        }
        Client::H3(mut client) => {
            let mut stream = client.send_request(request).await?;
            stream.finish().await?;
            let response = stream.recv_response().await?;
            if response.status() != 206 {
                bail!("GET {range}: HTTP {}", response.status());
            }
            while let Some(mut chunk) = stream.recv_data().await? {
                take(&chunk.copy_to_bytes(chunk.remaining()));
            }
        }
    }
    let r = read.lock().unwrap();
    if r.frame <= r.to {
        bail!("GET {range} ended at byte {}", r.pos);
    }
    Ok(())
}
