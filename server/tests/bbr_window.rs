//! quinn's BBR after Startup, replayed offline on a 1 Gbit/s, 40 ms link:
//! docs/transport/evidence/late-quic-start.md §13.

use std::any::Any;
use std::net::Ipv4Addr;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

use quinn_proto::RttEstimator;
use wtransport::quinn::congestion::{Bbr, BbrConfig, Controller, ControllerFactory};
use wtransport::quinn::{self, TransportConfig};

const RTT: Duration = Duration::from_millis(40);
const PACKET: u64 = 1200;
/// One packet's time on a 1 Gbit/s link: 1200 B × 8 / 10⁹ s.
const SLOT: Duration = Duration::from_nanos(9_600);

/// Keeps a copy of the first `RttEstimator` quinn hands a controller, which is the only way to own one.
#[derive(Clone)]
struct Capture(Arc<Mutex<Option<RttEstimator>>>);

impl Controller for Capture {
    fn on_ack(&mut self, _: Instant, _: Instant, _: u64, _: bool, rtt: &RttEstimator) {
        self.0.lock().unwrap().get_or_insert(*rtt);
    }
    fn on_congestion_event(&mut self, _: Instant, _: Instant, _: bool, _: u64) {}
    fn on_mtu_update(&mut self, _: u16) {}
    fn window(&self) -> u64 {
        240_000
    }
    fn clone_box(&self) -> Box<dyn Controller> {
        Box::new(self.clone())
    }
    fn initial_window(&self) -> u64 {
        240_000
    }
    fn into_any(self: Box<Self>) -> Box<dyn Any> {
        self
    }
}

impl ControllerFactory for Capture {
    fn build(self: Arc<Self>, _: Instant, _: u16) -> Box<dyn Controller> {
        Box::new((*self).clone())
    }
}

/// quinn calls `on_ack` before its first RTT sample, so the first estimator's `min()` is the configured initial RTT.
async fn estimator_with_min(min: Duration) -> RttEstimator {
    let _ = quinn::rustls::crypto::ring::default_provider().install_default();
    let key = rcgen::KeyPair::generate().expect("key");
    let cert = rcgen::CertificateParams::new(vec!["localhost".into()]).expect("params").self_signed(&key).expect("cert");
    let cert_der = quinn::rustls::pki_types::CertificateDer::from(cert.der().to_vec());
    let key_der = quinn::rustls::pki_types::PrivateKeyDer::try_from(key.serialize_der()).expect("key der");
    let server_config = quinn::ServerConfig::with_single_cert(vec![cert_der.clone()], key_der).expect("server config");
    let server = quinn::Endpoint::server(server_config, (Ipv4Addr::LOCALHOST, 0).into()).expect("server");
    let server_addr = server.local_addr().expect("server addr");

    let captured = Arc::new(Mutex::new(None));
    let mut transport = TransportConfig::default();
    transport.initial_rtt(min).congestion_controller_factory(Arc::new(Capture(captured.clone())));
    let mut roots = quinn::rustls::RootCertStore::empty();
    roots.add(cert_der).expect("root");
    let mut client_config = quinn::ClientConfig::with_root_certificates(Arc::new(roots)).expect("client config");
    client_config.transport_config(Arc::new(transport));
    let mut client = quinn::Endpoint::client((Ipv4Addr::LOCALHOST, 0).into()).expect("client");
    client.set_default_client_config(client_config);

    let accept = tokio::spawn(async move { server.accept().await.expect("incoming").await.expect("server handshake") });
    let connection = client.connect(server_addr, "localhost").expect("connect").await.expect("client handshake");
    connection.close(0u32.into(), b"");
    drop(accept.await);
    let first = captured.lock().unwrap().expect("an acknowledgement reached the controller");
    first
}

struct After {
    min_rtt: String,
    at_full_bandwidth: bool,
    window: u64,
}

/// A sender with always more to send on a link that carries one packet a `SLOT` and acknowledges each one `RTT`
/// later, for `span`; BBR's own fields read from its `Debug` at the end.
fn replay(rtt: &RttEstimator, span: Duration) -> After {
    let start = Instant::now();
    let mut bbr = Arc::new(BbrConfig::default()).build(start, PACKET as u16);
    let mut owed = std::collections::VecDeque::new();
    let (mut in_flight, mut number) = (0, 0);
    let mut now = start;
    while now - start < span {
        while let Some(&(due, sent, acked)) = owed.front() {
            if due > now {
                break;
            }
            owed.pop_front();
            in_flight -= PACKET;
            bbr.on_ack(now, sent, PACKET, false, rtt);
            bbr.on_end_acks(now, in_flight, false, Some(acked));
        }
        if in_flight + PACKET <= bbr.window() {
            bbr.on_sent(now, PACKET, number);
            owed.push_back((now + RTT, now, number));
            in_flight += PACKET;
            number += 1;
        }
        now += SLOT;
    }
    let window = bbr.window();
    let debug = format!("{:?}", bbr.into_any().downcast::<Bbr>().unwrap());
    let field = |name: &str| debug.split(&format!(" {name}: ")).nth(1).unwrap().split(',').next().unwrap().to_string();
    After { min_rtt: field("min_rtt"), at_full_bandwidth: field("is_at_full_bandwidth") == "true", window }
}

/// With its ProbeRtt clock started at the connection, BBR never takes a minimum RTT in its first 10 s, so once it
/// declares full bandwidth its window falls to the initial 240 000 B plus its ack aggregation and stays there, where
/// the link's bandwidth × round trip is 5 MB; today's build takes the 40 ms and grows its window past 4 MB.
#[tokio::test(flavor = "multi_thread", worker_threads = 2)]
async fn bbr_s_window_after_startup_is_its_initial_one_when_the_probe_rtt_clock_starts_with_the_connection() {
    let rtt = estimator_with_min(RTT).await;
    assert_eq!(rtt.min(), RTT);
    let after = replay(&rtt, Duration::from_secs(2));
    assert!(after.at_full_bandwidth);
    if cfg!(feature = "lab-probe-rtt-clock-at-start") {
        assert_eq!(after.min_rtt, "0ns");
        assert!((240_000..400_000).contains(&after.window), "window {}", after.window);
    } else {
        assert_eq!(after.min_rtt, "40ms");
        assert!(after.window > 4_000_000, "window {}", after.window);
    }
}
