//! The `tcp` case: a TCP connection across the same cut, for comparison with QUIC's move: README.md.
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant, SystemTime};

use anyhow::Result;
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::{TcpListener, TcpStream};

use crate::{EVERY, NO_MOVE_BY, SERVER};

const CLIENT_RUNS_FOR: Duration = Duration::from_secs(12);
// Seconds: a number the client wrote before the cut may still arrive just after the cut's time was taken.
const NOTHING_READ_AFTER_THE_CUT: f64 = 0.1;

#[derive(Clone, Copy)]
struct ReadSoFar {
    next: u32,
    last_at: SystemTime,
    in_order: bool,
}

/// Accepts one connection, sends a number each 10 ms and reads the client's for 10 s; passes when it accepted no
/// other connection and read nothing from the client after `run.sh`'s cut.
pub async fn server() -> Result<()> {
    let listener = TcpListener::bind(SERVER).await?;
    std::fs::write("cert.der", b"tcp: no certificate")?;
    let (stream, from) = listener.accept().await?;
    let start = Instant::now();
    let more = tokio::spawn(async move {
        let mut accepted = 0;
        while listener.accept().await.is_ok() {
            accepted += 1;
        }
        accepted
    });
    let (mut read, mut write) = stream.into_split();
    let read_so_far = Arc::new(Mutex::new(ReadSoFar { next: 0, last_at: SystemTime::now(), in_order: true }));
    let reading = tokio::spawn({
        let read_so_far = read_so_far.clone();
        async move {
            let mut number = [0; 4];
            while read.read_exact(&mut number).await.is_ok() {
                let mut so_far = read_so_far.lock().unwrap();
                so_far.in_order &= u32::from_be_bytes(number) == so_far.next;
                so_far.next += 1;
                so_far.last_at = SystemTime::now();
            }
        }
    });
    let mut ticks = tokio::time::interval(EVERY);
    let mut sent = 0u32;
    while start.elapsed() < NO_MOVE_BY {
        ticks.tick().await;
        if write.write_all(&sent.to_be_bytes()).await.is_err() {
            break;
        }
        sent += 1;
    }
    reading.abort();
    let ReadSoFar { next, last_at, in_order } = *read_so_far.lock().unwrap();
    more.abort();
    let accepted = 1 + more.await.unwrap_or(0);
    let cut = std::fs::read_to_string("cut")?.trim().parse::<f64>()?;
    let read_after_the_cut = last_at.duration_since(SystemTime::UNIX_EPOCH)?.as_secs_f64() - cut;
    let pass = accepted == 1 && in_order && read_after_the_cut < NOTHING_READ_AFTER_THE_CUT;
    println!(
        "Tcp               {} | connections accepted: {accepted}, from {from}, client's 0..{next} in order: {in_order}, \
         the last read {:.0} ms after the cut",
        if pass { "pass" } else { "FAIL" },
        read_after_the_cut * 1e3
    );
    if !pass {
        std::process::exit(1);
    }
    Ok(())
}

/// Connects from whatever source the route picks, sends a number each 10 ms and reads the server's, for 12 s.
pub async fn client() -> Result<()> {
    let stream = TcpStream::connect(SERVER).await?;
    println!("connected from {}", stream.local_addr()?);
    let (mut read, mut write) = stream.into_split();
    tokio::spawn(async move {
        let mut number = [0; 4];
        while read.read_exact(&mut number).await.is_ok() {}
    });
    let mut ticks = tokio::time::interval(EVERY);
    let start = Instant::now();
    let mut sent = 0u32;
    while start.elapsed() < CLIENT_RUNS_FOR {
        ticks.tick().await;
        match write.write_all(&sent.to_be_bytes()).await {
            Ok(()) => sent += 1,
            Err(e) => {
                println!("write failed after {sent} numbers: {e}");
                break;
            }
        }
    }
    println!("wrote 0..{sent}");
    Ok(())
}
