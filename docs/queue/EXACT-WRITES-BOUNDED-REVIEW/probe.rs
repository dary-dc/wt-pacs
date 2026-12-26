
    /// Probe (review): with more than `ASKS_AHEAD` exact asks unacknowledged, a view ask is still written.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn probe_a_view_ask_is_not_held_behind_exact_asks_unacknowledged() {
        let fx = Fixture::new(8);
        let (port, server) = serving(fx.paired(8)).await;
        let front = Arc::new(tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay"));
        let relay = front.local_addr().expect("relay addr");
        let back = tokio::net::UdpSocket::bind("127.0.0.1:0").await.expect("relay");
        back.connect(("127.0.0.1", port)).await.expect("relay upstream");
        let mut written = crate::transport::link::written::watch(back.local_addr().expect("relay upstream addr"));
        let dark = Arc::new(std::sync::atomic::AtomicBool::new(false));
        let darkened = dark.clone();
        let relaying = tokio::spawn(async move {
            let (mut up, mut down) = (vec![0u8; 65536], vec![0u8; 65536]);
            let mut client = None;
            loop {
                tokio::select! {
                    Ok((n, from)) = front.recv_from(&mut up) => { client = Some(from); back.send(&up[..n]).await.ok(); }
                    Ok(n) = back.recv(&mut down) => {
                        if let (false, Some(to)) = (darkened.load(std::sync::atomic::Ordering::Relaxed), client) {
                            front.send_to(&down[..n], to).await.ok();
                        }
                    }
                }
            }
        });
        let mut config = pinned(fx.cert_hash);
        let mut transport = wtransport::quinn::TransportConfig::default();
        transport.max_concurrent_uni_streams(wtransport::quinn::VarInt::from_u32(10_000));
        config.quic_config_mut().transport_config(Arc::new(transport));
        let connection = client(config).connect(format!("https://{relay}/{PAIRED}")).await.expect("session");
        let (mut control, _recv) = open_control(&connection).await;
        dark.store(true, std::sync::atomic::Ordering::Relaxed);
        let n = std::env::var("PROBE_EXACT").ok().and_then(|v| v.parse().ok()).unwrap_or(ASKS_AHEAD as u32 + 1);
        for i in 0..n {
            write_fod_msg(&mut control, &FodMsg::RequestFrame { frame: 8 + i % 8 }).await.expect("exact ask");
        }
        tokio::time::sleep(Duration::from_millis(300)).await;
        write_fod_msg(&mut control, &FodMsg::RequestFrame { frame: 1 }).await.expect("view ask");
        let seen = async { while written.recv().await.expect("watched") != (1, true) {} };
        let ok = tokio::time::timeout(Duration::from_secs(3), seen).await.is_ok();
        relaying.abort();
        server.abort();
        assert!(ok, "the view ask was not written within 3 s behind {n} exact asks unacknowledged");
    }
