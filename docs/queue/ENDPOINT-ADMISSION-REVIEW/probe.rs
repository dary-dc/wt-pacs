
    /// REVIEW PROBE (not for commit): Initials that are never followed up hold admission places.
    #[tokio::test(flavor = "multi_thread", worker_threads = 2)]
    async fn review_probe_silent_initials_hold_places() {
        let fx = Fixture::new(1);
        let places = 4usize;
        let limits = AdmissionLimits { max_sessions: places, max_sessions_per_address: 64 };
        let server = tokio::spawn(run_server(ServeConfig { admission: limits, ..fx.config() }));
        against(server, async {
            drop(dial(fx.port, fx.cert_hash, "").await); // the server is up
            tokio::time::sleep(Duration::from_millis(300)).await;
            let target: std::net::SocketAddr = format!("127.0.0.1:{}", fx.port).parse().unwrap();
            let mut keep = Vec::new();
            for k in 0..places {
                let relay = tokio::net::UdpSocket::bind(format!("127.0.0.{}:0", 10 + k)).await.expect("relay");
                let relay_addr = relay.local_addr().unwrap();
                let quic = quinn_client(&pinned(fx.cert_hash), None);
                let connecting = quic.connect(relay_addr, "localhost").expect("connect");
                let mut buf = vec![0u8; 2048];
                let (n, _) = relay.recv_from(&mut buf).await.expect("first datagram");
                relay.send_to(&buf[..n], target).await.expect("forward");
                eprintln!("PROBE silent Initial {} bytes from {relay_addr}", n);
                keep.push((relay, quic, connecting));
            }
            let t0 = std::time::Instant::now();
            let endpoint = client(pinned(fx.cert_hash));
            let url = format!("https://127.0.0.1:{}/", fx.port);
            loop {
                let r = tokio::time::timeout(Duration::from_secs(5), endpoint.connect(url.clone())).await;
                let ok = matches!(r, Ok(Ok(_)));
                eprintln!("PROBE t={:.1}s honest dial: {}", t0.elapsed().as_secs_f64(), match &r { Ok(Ok(_)) => "open".to_string(), Ok(Err(e)) => format!("{e}"), Err(_) => "timeout".into() });
                if ok || t0.elapsed() > Duration::from_secs(70) { break; }
                tokio::time::sleep(Duration::from_secs(2)).await;
            }
            drop(keep);
        })
        .await;
    }
