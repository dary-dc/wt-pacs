//! One QUIC connection kept across a network change without `Endpoint::rebind`: README.md.
use std::net::{IpAddr, Ipv4Addr, SocketAddr};
use std::sync::Arc;
use std::time::{Duration, Instant};

use anyhow::{bail, Context, Result};
use quinn::rustls::pki_types::{CertificateDer, PrivatePkcs8KeyDer};
use quinn::rustls::RootCertStore;
use quinn::{
    ClientConfig, Connection, ConnectionError, Endpoint, ReadExactError, RecvStream, ServerConfig,
    TransportConfig, VarInt,
};

// The addresses run.sh gives the two namespaces.
const SERVER: SocketAddr = SocketAddr::new(IpAddr::V4(Ipv4Addr::new(10, 9, 0, 1)), 4433);
const CLIENT_ON_WIFI: Ipv4Addr = Ipv4Addr::new(10, 1, 0, 2);

const EVERY: Duration = Duration::from_millis(10);
const IDLE_TIMEOUT: Duration = Duration::from_secs(3);
const KEEP_ALIVE: Duration = Duration::from_millis(1500);
// run.sh takes wifi away 2 s after the client connects: the silent server is quiet across it.
const SILENT_SERVER_QUIET: std::ops::Range<Duration> = Duration::from_secs(1)..Duration::from_secs(3);
// A silent client's keep-alive leaves KEEP_ALIVE after the last packet it received: README.md §Timeouts.
const KEEP_ALIVE_LESS_A_MARGIN: Duration = KEEP_ALIVE.saturating_sub(Duration::from_millis(100));
const SENT_AFTER_THE_MOVE: u32 = 100;
const NO_MOVE_BY: Duration = Duration::from_secs(10);
const READ_EVERYTHING: VarInt = VarInt::from_u32(0);
const READ_A_GAP: VarInt = VarInt::from_u32(1);
const NEVER_MOVED: VarInt = VarInt::from_u32(2);

#[derive(Clone, Copy, PartialEq, Debug)]
enum Case {
    Moves,
    Stays,
    Reconnects,
    SilentKeepAlive,
    Silent,
}

impl Case {
    fn parse(name: &str) -> Result<Case> {
        Ok(match name {
            "moves" => Case::Moves,
            "stays" => Case::Stays,
            "reconnects" => Case::Reconnects,
            "silent-keep-alive" => Case::SilentKeepAlive,
            "silent" => Case::Silent,
            _ => bail!("no case {name}"),
        })
    }

    fn client_bound_to_wifi(self) -> bool {
        matches!(self, Case::Stays | Case::Reconnects)
    }

    fn client_silent(self) -> bool {
        matches!(self, Case::SilentKeepAlive | Case::Silent)
    }

    fn expected(self) -> Facts {
        let (handshakes, new_address, quiet_until_the_keep_alive, client_sent_after_the_move, ended) = match self {
            Case::Moves => (1, true, false, true, Ended::ClientReadEverything),
            Case::Stays => (1, false, false, false, Ended::TimedOut),
            Case::Reconnects => (2, true, false, true, Ended::ClientReadEverything),
            Case::SilentKeepAlive => (1, true, true, false, Ended::ClientReadEverything),
            Case::Silent => (1, false, false, false, Ended::TimedOut),
        };
        Facts {
            handshakes,
            new_address,
            same_port: true,
            quiet_until_the_keep_alive,
            client_sent_after_the_move,
            in_order: true,
            ended,
        }
    }
}

#[derive(PartialEq, Debug)]
enum Ended {
    ClientReadEverything,
    TimedOut,
    Other(String),
}

#[derive(PartialEq, Debug)]
struct Facts {
    handshakes: usize,
    new_address: bool,
    same_port: bool,
    quiet_until_the_keep_alive: bool,
    client_sent_after_the_move: bool,
    in_order: bool,
    ended: Ended,
}

#[derive(Default)]
struct Numbers {
    next: u32,
    skipped_or_restarted: bool,
}

impl Numbers {
    fn take(&mut self, number: u32) {
        self.skipped_or_restarted |= number != self.next;
        self.next = number + 1;
    }
}

struct Seen {
    from: SocketAddr,
    last: SocketAddr,
    moved_after: Option<Duration>,
    last_sent_before_the_move: Duration,
    client: Numbers,
    client_after_the_move: u32,
    end: ConnectionError,
}

fn transport(keep_alive: bool) -> Arc<TransportConfig> {
    let mut transport = TransportConfig::default();
    transport.max_idle_timeout(Some(IDLE_TIMEOUT.try_into().unwrap()));
    if keep_alive {
        transport.keep_alive_interval(Some(KEEP_ALIVE));
    }
    Arc::new(transport)
}

#[tokio::main]
async fn main() -> Result<()> {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let [role, case] = args.as_slice() else { bail!("usage: migration server|client CASE") };
    let case = Case::parse(case)?;
    match role.as_str() {
        "server" => server(case).await,
        "client" => client(case).await,
        _ => bail!("usage: migration server|client CASE"),
    }
}

async fn server(case: Case) -> Result<()> {
    let key = rcgen::generate_simple_self_signed(vec![SERVER.ip().to_string()])?;
    let cert = key.cert.der().clone();
    let private_key = PrivatePkcs8KeyDer::from(key.key_pair.serialize_der());
    let mut config = ServerConfig::with_single_cert(vec![cert.clone()], private_key.into())?;
    config.transport_config(transport(false));
    let endpoint = Endpoint::server(config, SERVER)?;
    std::fs::write("cert.der", &cert)?;

    let mut seen: Vec<Seen> = Vec::new();
    let mut wait = Duration::from_secs(30);
    while let Ok(Some(incoming)) = tokio::time::timeout(wait, endpoint.accept()).await {
        let first = seen.first().map_or(incoming.remote_address(), |s| s.from);
        seen.push(serve(incoming.await?, first, case).await?);
        wait = Duration::from_secs(2);
    }

    let facts = facts(&seen)?;
    let pass = facts == case.expected();
    print!("{:<17} {}", format!("{case:?}"), if pass { "pass" } else { "FAIL" });
    for (i, s) in seen.iter().enumerate() {
        print!(" | connection {}: {} -> {}", i + 1, s.from, s.last);
        if let (Some(after), true) = (s.moved_after, s.last != s.from) {
            print!(" at {:.2} s", after.as_secs_f64());
        }
        print!(", client's 0..{} ({} after the move), {}", s.client.next, s.client_after_the_move, s.end);
    }
    println!();
    if !pass {
        println!("  expected {:?}\n  saw      {facts:?}", case.expected());
        std::process::exit(1);
    }
    Ok(())
}

fn facts(seen: &[Seen]) -> Result<Facts> {
    let last = seen.last().context("no connection")?;
    Ok(Facts {
        handshakes: seen.len(),
        new_address: seen.iter().any(|s| s.last != seen[0].from),
        same_port: seen.iter().all(|s| s.last.port() == s.from.port()),
        quiet_until_the_keep_alive: last
            .moved_after
            .is_some_and(|after| after >= last.last_sent_before_the_move + KEEP_ALIVE_LESS_A_MARGIN),
        client_sent_after_the_move: last.client_after_the_move > 0,
        in_order: seen.iter().all(|s| !s.client.skipped_or_restarted),
        ended: match &last.end {
            ConnectionError::ApplicationClosed(c) if c.error_code == READ_EVERYTHING => Ended::ClientReadEverything,
            ConnectionError::TimedOut => Ended::TimedOut,
            other => Ended::Other(other.to_string()),
        },
    })
}

/// Sends a number each 10 ms until 100 have left after the client's address differs from `first`, or 10 s pass.
async fn serve(connection: Connection, first: SocketAddr, case: Case) -> Result<Seen> {
    let from = connection.remote_address();
    let start = Instant::now();
    let (mut send, recv) = connection.accept_bi().await?;
    let reading = tokio::spawn(read_from_client(recv, connection.clone(), first));
    let mut ticks = tokio::time::interval(EVERY);
    let mut moved_after = None;
    let mut last_sent_before_the_move = Duration::ZERO;
    let mut sent: u32 = 0;
    let mut sent_after_the_move = 0;
    loop {
        ticks.tick().await;
        if connection.remote_address() != first {
            moved_after.get_or_insert(start.elapsed());
        }
        if start.elapsed() > NO_MOVE_BY {
            connection.close(NEVER_MOVED, b"");
            break;
        }
        if case.client_silent() && SILENT_SERVER_QUIET.contains(&start.elapsed()) {
            continue;
        }
        if moved_after.is_some() {
            if sent_after_the_move == SENT_AFTER_THE_MOVE {
                send.finish()?;
                break;
            }
            sent_after_the_move += 1;
        }
        if send.write_all(&sent.to_be_bytes()).await.is_err() {
            break;
        }
        sent += 1;
        if moved_after.is_none() {
            last_sent_before_the_move = start.elapsed();
        }
    }
    let end = connection.closed().await;
    let (client, client_after_the_move) = reading.await?;
    let last = connection.remote_address();
    Ok(Seen { from, last, moved_after, last_sent_before_the_move, client, client_after_the_move, end })
}

async fn read_from_client(mut recv: RecvStream, connection: Connection, first: SocketAddr) -> (Numbers, u32) {
    let mut numbers = Numbers::default();
    let mut after_the_move = 0;
    let mut number = [0; 4];
    while recv.read_exact(&mut number).await.is_ok() {
        numbers.take(u32::from_be_bytes(number));
        if connection.remote_address() != first {
            after_the_move += 1;
        }
    }
    (numbers, after_the_move)
}

async fn client(case: Case) -> Result<()> {
    let mut roots = RootCertStore::empty();
    roots.add(CertificateDer::from(std::fs::read("cert.der")?))?;
    let mut config = ClientConfig::with_root_certificates(Arc::new(roots))?;
    config.transport_config(transport(case == Case::SilentKeepAlive));

    let bind = if case.client_bound_to_wifi() { CLIENT_ON_WIFI } else { Ipv4Addr::UNSPECIFIED };
    exchange(bind, &config, case).await?;
    if case == Case::Reconnects {
        exchange(Ipv4Addr::UNSPECIFIED, &config, case).await?;
    }
    Ok(())
}

/// One connection: sends a number each 10 ms (only 0 when silent), reads the server's to their end.
async fn exchange(bind: Ipv4Addr, config: &ClientConfig, case: Case) -> Result<()> {
    let mut endpoint = Endpoint::client(SocketAddr::new(bind.into(), 0))?;
    endpoint.set_default_client_config(config.clone());
    let connection = endpoint.connect(SERVER, &SERVER.ip().to_string())?.await?;
    println!("connected from {}", endpoint.local_addr()?);
    let (mut send, mut recv) = connection.open_bi().await?;

    let sending = tokio::spawn(async move {
        let mut ticks = tokio::time::interval(EVERY);
        for number in 0u32.. {
            if send.write_all(&number.to_be_bytes()).await.is_err() {
                return;
            }
            if case.client_silent() {
                std::future::pending::<()>().await;
            }
            ticks.tick().await;
        }
    });

    let mut numbers = Numbers::default();
    let mut number = [0; 4];
    let read = loop {
        match recv.read_exact(&mut number).await {
            Ok(()) => numbers.take(u32::from_be_bytes(number)),
            Err(ReadExactError::FinishedEarly(0)) => break Ok(()),
            Err(e) => break Err(e),
        }
    };
    sending.abort();
    if read.is_ok() {
        let code = if numbers.skipped_or_restarted { READ_A_GAP } else { READ_EVERYTHING };
        connection.close(code, b"");
        endpoint.wait_idle().await;
    }
    connection.closed().await;
    Ok(())
}
